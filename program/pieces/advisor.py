"""
士/仕类
- 只能在九宫格内移动
- 只能沿斜线移动，每次一格
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from program.piece import Piece
from config import is_in_red_palace, is_in_black_palace


class Advisor(Piece):
    """士/仕"""
    
    def __init__(self, color):
        super().__init__(color, 'ADVISOR')
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, board):
        """
        检查移动是否合法
        
        规则：
        1. 只能在九宫格内移动
        2. 只能沿斜线移动，每次一格
        """
        # 检查目标位置是否在九宫格内
        if self.color == 'RED':
            if not is_in_red_palace(to_row, to_col):
                return False
        else:  # BLACK
            if not is_in_black_palace(to_row, to_col):
                return False
        
        # 必须沿斜线移动（行和列都变化1）
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        if row_diff != 1 or col_diff != 1:
            return False
        
        return True
