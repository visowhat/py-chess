"""
棋盘管理类
负责棋盘状态管理、棋子放置、移动验证等
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import *


class Board:
    """棋盘类 - 管理棋盘状态和棋子"""
    
    def __init__(self):
        """初始化棋盘"""
        # 创建10x9的棋盘（10行9列）
        self.grid = [[None for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
        
        # 当前回合（RED_PLAYER=0, BLACK_PLAYER=1）
        self.current_player = RED_PLAYER
        
        # 移动历史
        self.move_history = []
        
        # 被吃的棋子
        self.captured_pieces = {
            'RED': [],
            'BLACK': []
        }
        
        # 将/帅的位置（用于快速查找）
        self.king_positions = {
            'RED': None,
            'BLACK': None
        }
    
    def setup_initial_position(self):
        """设置初始棋子布局"""
        from program.pieces.king import King
        from program.pieces.advisor import Advisor
        from program.pieces.elephant import Elephant
        from program.pieces.horse import Horse
        from program.pieces.rook import Rook
        from program.pieces.cannon import Cannon
        from program.pieces.pawn import Pawn
        
        # 清空棋盘
        self.grid = [[None for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
        
        # 黑方（上方，y=0）
        self.place_piece(Rook('BLACK'), 0, 0)
        self.place_piece(Horse('BLACK'), 0, 1)
        self.place_piece(Elephant('BLACK'), 0, 2)
        self.place_piece(Advisor('BLACK'), 0, 3)
        self.place_piece(King('BLACK'), 0, 4)
        self.king_positions['BLACK'] = (0, 4)
        self.place_piece(Advisor('BLACK'), 0, 5)
        self.place_piece(Elephant('BLACK'), 0, 6)
        self.place_piece(Horse('BLACK'), 0, 7)
        self.place_piece(Rook('BLACK'), 0, 8)
        
        self.place_piece(Cannon('BLACK'), 2, 1)
        self.place_piece(Cannon('BLACK'), 2, 7)
        
        for col in [0, 2, 4, 6, 8]:
            self.place_piece(Pawn('BLACK'), 3, col)
        
        # 红方（下方，y=9）
        self.place_piece(Rook('RED'), 9, 0)
        self.place_piece(Horse('RED'), 9, 1)
        self.place_piece(Elephant('RED'), 9, 2)
        self.place_piece(Advisor('RED'), 9, 3)
        self.place_piece(King('RED'), 9, 4)
        self.king_positions['RED'] = (9, 4)
        self.place_piece(Advisor('RED'), 9, 5)
        self.place_piece(Elephant('RED'), 9, 6)
        self.place_piece(Horse('RED'), 9, 7)
        self.place_piece(Rook('RED'), 9, 8)
        
        self.place_piece(Cannon('RED'), 7, 1)
        self.place_piece(Cannon('RED'), 7, 7)
        
        for col in [0, 2, 4, 6, 8]:
            self.place_piece(Pawn('RED'), 6, col)
    
    def place_piece(self, piece, row, col):
        """在指定位置放置棋子"""
        if self.is_valid_position(row, col):
            self.grid[row][col] = piece
            if piece:
                piece.position = (row, col)
    
    def get_piece(self, row, col):
        """获取指定位置的棋子"""
        if self.is_valid_position(row, col):
            return self.grid[row][col]
        return None
    
    def is_valid_position(self, row, col):
        """检查位置是否在棋盘范围内"""
        return 0 <= row < BOARD_ROWS and 0 <= col < BOARD_COLS
    
    def is_empty(self, row, col):
        """检查位置是否为空"""
        return self.is_valid_position(row, col) and self.grid[row][col] is None
    
    def get_player_color(self):
        """获取当前玩家颜色"""
        return 'RED' if self.current_player == RED_PLAYER else 'BLACK'
    
    def switch_player(self):
        """切换玩家"""
        self.current_player = 1 - self.current_player
    
    def move_piece(self, from_row, from_col, to_row, to_col):
        """
        移动棋子
        返回: (成功, 被吃的棋子)
        """
        piece = self.get_piece(from_row, from_col)
        if not piece:
            return False, None
        
        # 检查是否是当前玩家的棋子
        player_color = self.get_player_color()
        if piece.color != player_color:
            return False, None
        
        # 检查移动是否合法
        if not self.is_valid_move(from_row, from_col, to_row, to_col):
            return False, None
        
        # 获取目标位置的棋子（如果有）
        captured_piece = self.get_piece(to_row, to_col)
        
        # 执行移动
        self.grid[to_row][to_col] = piece
        self.grid[from_row][from_col] = None
        piece.position = (to_row, to_col)
        
        # 更新将/帅位置
        if piece.piece_type == 'KING':
            self.king_positions[piece.color] = (to_row, to_col)
        
        # 记录移动历史
        move_record = {
            'from': (from_row, from_col),
            'to': (to_row, to_col),
            'piece': piece,
            'captured': captured_piece
        }
        self.move_history.append(move_record)
        
        # 记录被吃的棋子
        if captured_piece:
            enemy_color = 'BLACK' if player_color == 'RED' else 'RED'
            self.captured_pieces[enemy_color].append(captured_piece)
        
        # 切换玩家
        self.switch_player()
        
        return True, captured_piece
    
    def undo_move(self):
        """悔棋 - 撤销上一步移动"""
        if not self.move_history:
            return False
        
        move = self.move_history.pop()
        from_row, from_col = move['from']
        to_row, to_col = move['to']
        piece = move['piece']
        captured = move['captured']
        
        # 恢复棋子位置
        self.grid[from_row][from_col] = piece
        self.grid[to_row][to_col] = captured
        piece.position = (from_row, from_col)
        
        # 恢复将/帅位置
        if piece.piece_type == 'KING':
            self.king_positions[piece.color] = (from_row, from_col)
        
        # 恢复被吃的棋子
        if captured:
            enemy_color = 'BLACK' if piece.color == 'RED' else 'RED'
            if captured in self.captured_pieces[enemy_color]:
                self.captured_pieces[enemy_color].remove(captured)
        
        # 切换回玩家
        self.switch_player()
        
        return True
    
    def is_valid_move(self, from_row, from_col, to_row, to_col):
        """检查移动是否合法"""
        piece = self.get_piece(from_row, from_col)
        if not piece:
            return False
        
        # 不能移动到棋盘外
        if not self.is_valid_position(to_row, to_col):
            return False
        
        # 不能移动到原位置
        if from_row == to_row and from_col == to_col:
            return False
        
        # 不能吃自己的棋子
        target_piece = self.get_piece(to_row, to_col)
        if target_piece and target_piece.color == piece.color:
            return False
        
        # 检查棋子的移动规则
        if not piece.is_valid_move(from_row, from_col, to_row, to_col, self):
            return False
        
        # 检查移动后是否会将军自己
        if self.would_be_in_check(from_row, from_col, to_row, to_col, piece.color):
            return False
        
        return True
    
    def get_valid_moves(self, row, col):
        """获取指定位置棋子的所有合法移动"""
        piece = self.get_piece(row, col)
        if not piece:
            return []
        
        valid_moves = []
        for to_row in range(BOARD_ROWS):
            for to_col in range(BOARD_COLS):
                if self.is_valid_move(row, col, to_row, to_col):
                    valid_moves.append((to_row, to_col))
        
        return valid_moves
    
    def is_in_check(self, color):
        """检查指定颜色是否被将军"""
        king_pos = self.king_positions.get(color)
        if not king_pos:
            return False
        
        king_row, king_col = king_pos
        
        # 检查所有对方棋子是否能攻击到己方的将/帅
        enemy_color = 'BLACK' if color == 'RED' else 'RED'
        
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                piece = self.get_piece(row, col)
                if piece and piece.color == enemy_color:
                    # 暂时移除将军检查，避免无限递归
                    if piece.is_valid_move(row, col, king_row, king_col, self):
                        # 还需要检查路径是否真的可以攻击
                        if self._can_attack(piece, row, col, king_row, king_col):
                            return True
        
        return False
    
    def _can_attack(self, piece, from_row, from_col, to_row, to_col):
        """检查棋子是否真的能攻击目标位置（不考虑将军自己）"""
        # 对于大多数棋子，is_valid_move已经足够
        # 这里主要是为了避免在检查将军时的递归
        return True
    
    def would_be_in_check(self, from_row, from_col, to_row, to_col, color):
        """检查移动后是否会导致己方被将军"""
        # 模拟移动
        piece = self.get_piece(from_row, from_col)
        target = self.get_piece(to_row, to_col)
        
        self.grid[to_row][to_col] = piece
        self.grid[from_row][from_col] = None
        
        # 更新将/帅位置
        old_king_pos = None
        if piece.piece_type == 'KING':
            old_king_pos = self.king_positions[color]
            self.king_positions[color] = (to_row, to_col)
        
        # 检查是否被将军
        in_check = self.is_in_check(color)
        
        # 恢复棋盘
        self.grid[from_row][from_col] = piece
        self.grid[to_row][to_col] = target
        
        if old_king_pos:
            self.king_positions[color] = old_king_pos
        
        return in_check
    
    def is_checkmate(self, color):
        """检查是否被将死"""
        if not self.is_in_check(color):
            return False
        
        # 检查是否有任何合法移动可以解除将军
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                piece = self.get_piece(row, col)
                if piece and piece.color == color:
                    valid_moves = self.get_valid_moves(row, col)
                    if valid_moves:
                        return False
        
        return True
    
    def is_path_clear(self, from_row, from_col, to_row, to_col):
        """检查路径上是否有障碍物（用于车、炮等棋子）"""
        if from_row == to_row:  # 横向移动
            step = 1 if to_col > from_col else -1
            for col in range(from_col + step, to_col, step):
                if not self.is_empty(from_row, col):
                    return False
            return True
        
        elif from_col == to_col:  # 纵向移动
            step = 1 if to_row > from_row else -1
            for row in range(from_row + step, to_row, step):
                if not self.is_empty(row, from_col):
                    return False
            return True
        
        return True
    
    def count_pieces_between(self, from_row, from_col, to_row, to_col):
        """计算两点之间的棋子数量（用于炮）"""
        count = 0
        
        if from_row == to_row:  # 横向
            step = 1 if to_col > from_col else -1
            for col in range(from_col + step, to_col, step):
                if not self.is_empty(from_row, col):
                    count += 1
        
        elif from_col == to_col:  # 纵向
            step = 1 if to_row > from_row else -1
            for row in range(from_row + step, to_row, step):
                if not self.is_empty(row, from_col):
                    count += 1
        
        return count
    
    def get_move_notation(self, from_row, from_col, to_row, to_col):
        """获取移动的记谱"""
        piece = self.get_piece(to_row, to_col)
        if not piece:
            return ""
        
        piece_name = piece.get_chinese_name()
        return f"{piece_name} ({from_row},{from_col})→({to_row},{to_col})"
    
    def __str__(self):
        """棋盘的字符串表示（用于调试）"""
        result = []
        result.append("  0 1 2 3 4 5 6 7 8")
        for row in range(BOARD_ROWS):
            line = f"{row} "
            for col in range(BOARD_COLS):
                piece = self.get_piece(row, col)
                if piece:
                    line += piece.get_chinese_name() + " "
                else:
                    line += "· "
            result.append(line)
        return "\n".join(result)
