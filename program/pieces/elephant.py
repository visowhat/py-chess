"""
象/相类
- 不能过河
- 沿田字格斜线移动（走田）
- 田字中心有棋子时被"塞象眼"，不能移动
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from program.piece import Piece
from config import is_red_side, is_black_side


class Elephant(Piece):
    """象/相"""
    
    def __init__(self, color):
        super().__init__(color, 'ELEPHANT')
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, board):
        """
        检查移动是否合法
        
        规则：
        1. 不能过河
        2. 沿田字格斜线移动（行列各移动2格）
        3. 田字中心有棋子时被"塞象眼"
        """
        # 检查是否过河
        if self.color == 'RED':
            if not is_red_side(to_row):
                return False
        else:  # BLACK
            if not is_black_side(to_row):
                return False
        
        # 必须走田字（行列各移动2格）
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        if row_diff != 2 or col_diff != 2:
            return False
        
        # 检查象眼是否被塞
        eye_row = (from_row + to_row) // 2
        eye_col = (from_col + to_col) // 2
        
        if board.get_piece(eye_row, eye_col) is not None:
            return False  # 象眼被塞
        
        return True
