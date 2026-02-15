"""
中国象棋 AI 模块（加强版）
参考：极小极大 + Alpha-Beta 剪枝、棋子价值与位置表、走法排序、灵活性评估
人机模式下 AI 执黑棋
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import BOARD_ROWS, BOARD_COLS

# ==================== 棋子价值（参考：车≈双马/双炮，马炮等值；兵卒过河升值）====================
# 采用较大数值便于与位置分、灵活性分叠加，将帅无价
PIECE_VALUES = {
    'KING': 10000,
    'ROOK': 900,    # 车
    'HORSE': 400,   # 马
    'CANNON': 450,  # 炮
    'ADVISOR': 200, # 士
    'ELEPHANT': 220,# 象
    'PAWN': 100,    # 兵/卒
}

# 兵/卒过河后价值提升（过河兵威胁大）
PAWN_CROSSED_BONUS = 50

# 将军/将死
CHECK_PENALTY = 150
CHECKMATE_VALUE = 50000

# 默认搜索深度（2=响应快，3=稍强；评估已精简，可改为 3 增强 AI）
DEFAULT_DEPTH = 2


# ==================== 位置价值表（10 行 x 9 列，己方底线为第 0 行）====================
# 黑方：row 0=底线，row 4=河界；红方：row 9=底线，row 5=河界
# 表中 row 0=己方底线，row 9=对方底线；col 4=中路

def _make_rook_table():
    """车：中路与推进有利"""
    t = [[0] * 9 for _ in range(10)]
    for r in range(10):
        for c in range(9):
            # 中路 (col 3,4,5) 加分
            t[r][c] += max(0, 2 - abs(c - 4))
            # 越靠近对方底线越有价值（进攻）
            t[r][c] += r
    return t

def _make_horse_table():
    """马：控中路与推进"""
    t = [[0] * 9 for _ in range(10)]
    for r in range(10):
        for c in range(9):
            t[r][c] += max(0, 3 - abs(c - 4))
            t[r][c] += r
    return t

def _make_cannon_table():
    """炮：中路与己方半场架炮"""
    t = [[0] * 9 for _ in range(10)]
    for r in range(10):
        for c in range(9):
            t[r][c] += max(0, 3 - abs(c - 4))
            if r <= 4:  # 己方半场
                t[r][c] += 1
    return t

def _make_pawn_table():
    """兵/卒：推进与过河大幅加分"""
    t = [[0] * 9 for _ in range(10)]
    for r in range(10):
        for c in range(9):
            t[r][c] += r * 2  # 推进
            if r >= 5:  # 过河
                t[r][c] += 4
    return t

def _make_advisor_king_table():
    """士/将：在九宫中心略好，将帅安全即可"""
    t = [[0] * 9 for _ in range(10)]
    for r in range(3):  # 九宫 0,1,2 行
        for c in range(3, 6):
            t[r][c] = 1
    return t

def _make_elephant_table():
    """象：守己方半场"""
    t = [[0] * 9 for _ in range(10)]
    for r in range(5):  # 己方半场
        for c in range(9):
            t[r][c] = 1
    return t

POSITION_TABLES = {
    'ROOK': _make_rook_table(),
    'HORSE': _make_horse_table(),
    'CANNON': _make_cannon_table(),
    'PAWN': _make_pawn_table(),
    'ADVISOR': _make_advisor_king_table(),
    'KING': _make_advisor_king_table(),
    'ELEPHANT': _make_elephant_table(),
}


def get_all_moves(board, color):
    """获取某方所有合法走法。返回 list of ((from_row, from_col), (to_row, to_col))"""
    moves = []
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            piece = board.get_piece(row, col)
            if piece and piece.color == color:
                for (to_row, to_col) in board.get_valid_moves(row, col):
                    moves.append(((row, col), (to_row, to_col)))
    return moves


def _board_key(board):
    """用于置换表的局面键（当前棋盘 + 当前行棋方）"""
    grid = tuple(
        (p.piece_type, p.color) if p else None
        for row in board.grid for p in row
    )
    return (grid, board.current_player)


def _position_score(piece, row, col):
    """单子位置分。黑方用 table[row][col]，红方用 table[9-row][col]（对称）。"""
    table = POSITION_TABLES.get(piece.piece_type)
    if not table:
        return 0
    if piece.color == 'BLACK':
        return table[row][col]
    return table[9 - row][col]


def evaluate_position(board):
    """
    评估当前局面（黑方视角：正值=对黑方有利）
    含：子力价值、位置表、兵过河、将军惩罚。不包含灵活性/将死以降低开销。
    """
    score = 0

    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            piece = board.get_piece(row, col)
            if piece is None:
                continue

            value = PIECE_VALUES.get(piece.piece_type, 0)

            if piece.piece_type == 'PAWN':
                if piece.color == 'BLACK' and row >= 5:
                    value += PAWN_CROSSED_BONUS
                elif piece.color == 'RED' and row <= 4:
                    value += PAWN_CROSSED_BONUS

            pos_bonus = _position_score(piece, row, col)
            if piece.color == 'BLACK':
                score += value + pos_bonus
            else:
                score -= value + pos_bonus

    # 将军惩罚（不在此处调用 is_checkmate，由 minimax 层做终局判断，避免重复 get_valid_moves）
    if board.is_in_check('BLACK'):
        score -= CHECK_PENALTY
    if board.is_in_check('RED'):
        score += CHECK_PENALTY

    return score


def _capture_value(board, to_row, to_col):
    """目标格有对方棋子时返回其价值，用于走法排序"""
    p = board.get_piece(to_row, to_col)
    if p is None:
        return 0
    return PIECE_VALUES.get(p.piece_type, 0)


def _order_moves(board, moves, color):
    """
    走法排序：先走吃子（按被吃子价值从高到低），再走非吃子，提高 Alpha-Beta 剪枝效率
    """
    def key(item):
        (_, _), (to_r, to_c) = item
        cap = _capture_value(board, to_r, to_c)
        return (-cap, 0)  # 吃子优先，大子优先

    return sorted(moves, key=key)


def get_best_move(board, depth=None):
    """
    使用极小极大 + Alpha-Beta 剪枝 + 走法排序 + 置换表，获取当前最佳着法（AI 执黑）。
    """
    if depth is None:
        depth = DEFAULT_DEPTH

    moves = get_all_moves(board, 'BLACK')
    if not moves:
        return None

    moves = _order_moves(board, moves, 'BLACK')
    tt = {}  # 置换表：局面 key -> 评估分（仅缓存叶子节点，避免重复计算）

    best_move = None
    best_score = float('-inf')
    alpha = float('-inf')
    beta = float('inf')

    for (from_pos, to_pos) in moves:
        from_row, from_col = from_pos
        to_row, to_col = to_pos

        success, _ = board.move_piece(from_row, from_col, to_row, to_col)
        if not success:
            continue

        if depth <= 1:
            score = _evaluate_cached(board, tt)
        else:
            score = _minimax_min(board, depth - 1, alpha, beta, tt)

        board.undo_move()

        if score > best_score:
            best_score = score
            best_move = (from_pos, to_pos)
        alpha = max(alpha, best_score)
        if beta <= alpha:
            break

    return best_move


def _evaluate_cached(board, tt):
    """带缓存的评估，相同局面不重复算"""
    key = _board_key(board)
    if key in tt:
        return tt[key]
    score = evaluate_position(board)
    tt[key] = score
    return score


def _minimax_max(board, depth, alpha, beta, tt):
    """黑方回合，最大化得分"""
    if depth <= 0:
        return _evaluate_cached(board, tt)
    if board.is_checkmate('RED'):
        return CHECKMATE_VALUE
    if board.is_checkmate('BLACK'):
        return -CHECKMATE_VALUE

    moves = get_all_moves(board, 'BLACK')
    if not moves:
        return _evaluate_cached(board, tt)

    moves = _order_moves(board, moves, 'BLACK')
    max_score = float('-inf')

    for (from_pos, to_pos) in moves:
        from_row, from_col = from_pos
        to_row, to_col = to_pos

        success, _ = board.move_piece(from_row, from_col, to_row, to_col)
        if not success:
            continue

        score = _minimax_min(board, depth - 1, alpha, beta, tt)
        board.undo_move()

        max_score = max(max_score, score)
        alpha = max(alpha, score)
        if beta <= alpha:
            break

    return max_score


def _minimax_min(board, depth, alpha, beta, tt):
    """红方回合，最小化黑方得分"""
    if depth <= 0:
        return _evaluate_cached(board, tt)
    if board.is_checkmate('BLACK'):
        return CHECKMATE_VALUE
    if board.is_checkmate('RED'):
        return -CHECKMATE_VALUE

    moves = get_all_moves(board, 'RED')
    if not moves:
        return _evaluate_cached(board, tt)

    moves = _order_moves(board, moves, 'RED')
    min_score = float('inf')

    for (from_pos, to_pos) in moves:
        from_row, from_col = from_pos
        to_row, to_col = to_pos

        success, _ = board.move_piece(from_row, from_col, to_row, to_col)
        if not success:
            continue

        score = _minimax_max(board, depth - 1, alpha, beta, tt)
        board.undo_move()

        min_score = min(min_score, score)
        beta = min(beta, score)
        if beta <= alpha:
            break

    return min_score


def get_best_move_fast(board):
    """快速模式：1 层贪心 + 吃子优先，用于对时间要求极高的场景"""
    moves = get_all_moves(board, 'BLACK')
    if not moves:
        return None

    moves = _order_moves(board, moves, 'BLACK')
    best_move = None
    best_score = float('-inf')

    for (from_pos, to_pos) in moves:
        from_row, from_col = from_pos
        to_row, to_col = to_pos

        success, captured = board.move_piece(from_row, from_col, to_row, to_col)
        if not success:
            continue

        score = evaluate_position(board)
        if captured:
            score += PIECE_VALUES.get(captured.piece_type, 0) * 0.6
        board.undo_move()

        if score > best_score:
            best_score = score
            best_move = (from_pos, to_pos)

    return best_move
