"""
兵/卒类
- 过河前：只能向前移动一格
- 过河后：可以向前、向左、向右移动一格（不能后退）
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from program.piece import Piece


class Pawn(Piece):
    """兵/卒"""
    
    def __init__(self, color):
        super().__init__(color, 'PAWN')
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, board):
        """
        检查移动是否合法
        
        规则：
        1. 只能移动一格
        2. 过河前只能向前
        3. 过河后可以向前、向左、向右（不能后退）
        """
        row_diff = to_row - from_row
        col_diff = abs(to_col - from_col)
        
        # 只能移动一格
        if abs(row_diff) + col_diff != 1:
            return False
        
        # 红方兵向上走（行减小），黑方卒向下走（行增大）
        if self.color == 'RED':
            forward = -1  # 红方向上
            river_line = 4  # 红方过河线（进入0-4区域）
            has_crossed = from_row <= river_line
        else:  # BLACK
            forward = 1  # 黑方向下
            river_line = 5  # 黑方过河线（进入5-9区域）
            has_crossed = from_row >= river_line
        
        # 不能后退
        if row_diff == -forward:
            return False
        
        # 过河前只能向前
        if not has_crossed:
            if col_diff != 0:  # 横向移动
                return False
            if row_diff != forward:  # 不是向前
                return False
        else:
            # 过河后可以向前或横向，但不能后退
            if row_diff == forward:
                # 向前移动
                return col_diff == 0
            elif col_diff == 1:
                # 横向移动
                return row_diff == 0
            else:
                return False
        
        return True
