"""
测试棋子移动规则
"""

import sys
import os

# 设置UTF-8编码输出
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from program.board import Board
from program.pieces import *


def test_initial_position():
    """测试初始布局"""
    print("=" * 50)
    print("测试1: 初始布局")
    print("=" * 50)
    
    board = Board()
    board.setup_initial_position()
    
    print(board)
    print()
    
    # 检查一些关键位置
    assert board.get_piece(0, 4).piece_type == 'KING'  # 黑方将
    assert board.get_piece(9, 4).piece_type == 'KING'  # 红方帅
    assert board.get_piece(0, 0).piece_type == 'ROOK'  # 黑方车
    assert board.get_piece(9, 0).piece_type == 'ROOK'  # 红方车
    
    print("[OK] 初始布局正确")
    print()


def test_piece_moves():
    """测试各种棋子的移动"""
    print("=" * 50)
    print("测试2: 棋子移动规则")
    print("=" * 50)
    
    board = Board()
    board.setup_initial_position()
    
    # 测试兵的移动
    print("测试兵的移动...")
    valid_moves = board.get_valid_moves(6, 0)  # 红方兵
    print(f"  红方兵(6,0)的合法移动: {valid_moves}")
    assert (5, 0) in valid_moves
    print("  [OK] 兵可以向前移动")
    
    # 执行移动
    success, _ = board.move_piece(6, 0, 5, 0)
    assert success
    print("  [OK] 兵移动成功")
    print()
    
    # 测试卒的移动
    print("测试卒的移动...")
    valid_moves = board.get_valid_moves(3, 0)  # 黑方卒
    print(f"  黑方卒(3,0)的合法移动: {valid_moves}")
    assert (4, 0) in valid_moves
    print("  [OK] 卒可以向前移动")
    print()


def test_king_movement():
    """测试将/帅的移动"""
    print("=" * 50)
    print("测试3: 将/帅移动")
    print("=" * 50)
    
    board = Board()
    board.setup_initial_position()
    
    # 测试帅的移动
    valid_moves = board.get_valid_moves(9, 4)
    print(f"红方帅(9,4)的合法移动: {valid_moves}")
    # 帅初始位置被士挡住，没有合法移动
    print(f"  合法移动数量: {len(valid_moves)}")
    
    # 清空一个位置测试
    board.grid[9][3] = None  # 移除左边的仕
    valid_moves = board.get_valid_moves(9, 4)
    print(f"移除左仕后，帅的合法移动: {valid_moves}")
    assert (9, 3) in valid_moves
    print("  [OK] 帅可以向左移动")
    print()


def test_horse_movement():
    """测试马的移动"""
    print("=" * 50)
    print("测试4: 马的移动")
    print("=" * 50)
    
    board = Board()
    board.setup_initial_position()
    
    # 测试马的移动
    valid_moves = board.get_valid_moves(9, 1)  # 红方马
    print(f"红方马(9,1)的合法移动: {valid_moves}")
    # 马被兵挡住，应该无法移动
    print(f"  初始合法移动数量: {len(valid_moves)}")
    
    # 移除前面的兵
    board.grid[6][0] = None
    valid_moves = board.get_valid_moves(9, 1)
    print(f"移除前兵后，马的合法移动: {valid_moves}")
    assert (7, 0) in valid_moves or (7, 2) in valid_moves
    print("  [OK] 马可以走日字")
    print()


def test_cannon_movement():
    """测试炮的移动"""
    print("=" * 50)
    print("测试5: 炮的移动")
    print("=" * 50)
    
    board = Board()
    board.setup_initial_position()
    
    # 测试炮的移动
    valid_moves = board.get_valid_moves(7, 1)  # 红方炮
    print(f"红方炮(7,1)的合法移动: {valid_moves}")
    print(f"  合法移动数量: {len(valid_moves)}")
    
    # 炮可以跳过兵吃对面的卒
    # (7,1) -> (3,1) 需要跳过 (6,2)? 不对，(7,1)是炮，前面(6,1)没有棋子
    # 让我们移动炮到能吃子的位置
    board.grid[7][1] = None
    board.place_piece(Cannon('RED'), 4, 1)  # 炮移到中间
    
    valid_moves = board.get_valid_moves(4, 1)
    print(f"炮在(4,1)的合法移动: {valid_moves}")
    # 炮可以吃(2,1)的黑炮（跳过3,1的卒）
    if (2, 1) in valid_moves:
        print("  [OK] 炮可以跳吃")
    print()


def test_undo():
    """测试悔棋"""
    print("=" * 50)
    print("测试6: 悔棋功能")
    print("=" * 50)
    
    board = Board()
    board.setup_initial_position()
    
    # 执行几步移动
    board.move_piece(6, 0, 5, 0)  # 红兵前进
    print("执行移动: 红兵 (6,0) -> (5,0)")
    
    board.move_piece(3, 0, 4, 0)  # 黑卒前进
    print("执行移动: 黑卒 (3,0) -> (4,0)")
    
    print(f"移动历史数量: {len(board.move_history)}")
    
    # 悔棋
    board.undo_move()
    print("悔棋一次")
    print(f"移动历史数量: {len(board.move_history)}")
    
    # 检查棋盘状态
    assert board.get_piece(4, 0) is None
    assert board.get_piece(3, 0) is not None
    print("[OK] 悔棋成功，棋盘状态正确")
    print()


def run_all_tests():
    """运行所有测试"""
    print()
    print(">>> 开始测试中国象棋游戏")
    print()
    
    try:
        test_initial_position()
        test_piece_moves()
        test_king_movement()
        test_horse_movement()
        test_cannon_movement()
        test_undo()
        
        print("=" * 50)
        print(">>> 所有测试通过！")
        print("=" * 50)
        print()
        
    except AssertionError as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"[ERROR] 测试出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    run_all_tests()
