"""
马类
- 走日字
- 有"蹩马腿"规则：如果要去的方向有棋子阻挡，不能移动
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from program.piece import Piece


class Horse(Piece):
    """马"""
    
    def __init__(self, color):
        super().__init__(color, 'HORSE')
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, board):
        """
        检查移动是否合法
        
        规则：
        1. 走日字（一个方向走1格，另一个方向走2格）
        2. 日字的短边方向不能有棋子阻挡（蹩马腿）
        """
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        # 必须走日字（2+1 或 1+2）
        if not ((row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2)):
            return False
        
        # 检查蹩马腿
        # 确定马腿的位置（短边方向的第一格）
        if row_diff == 2:
            # 纵向走2格，马腿在纵向第一格
            leg_row = from_row + (1 if to_row > from_row else -1)
            leg_col = from_col
        else:
            # 横向走2格，马腿在横向第一格
            leg_row = from_row
            leg_col = from_col + (1 if to_col > from_col else -1)
        
        # 检查马腿位置是否有棋子
        if board.get_piece(leg_row, leg_col) is not None:
            return False  # 马腿被别
        
        return True
