"""
将/帅类
- 只能在九宫格内移动
- 每次只能横向或纵向移动一格
- 特殊规则：将帅不能照面（同一列且中间无棋子）
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from program.piece import Piece
from config import is_in_red_palace, is_in_black_palace


class King(Piece):
    """将/帅"""
    
    def __init__(self, color):
        super().__init__(color, 'KING')
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, board):
        """
        检查移动是否合法
        
        规则：
        1. 只能在九宫格内移动
        2. 每次只能横向或纵向移动一格
        3. 将帅不能照面
        """
        # 检查目标位置是否在九宫格内
        if self.color == 'RED':
            if not is_in_red_palace(to_row, to_col):
                return False
        else:  # BLACK
            if not is_in_black_palace(to_row, to_col):
                return False
        
        # 只能移动一格
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        # 只能横向或纵向移动一格
        if not ((row_diff == 1 and col_diff == 0) or (row_diff == 0 and col_diff == 1)):
            return False
        
        # 检查将帅照面
        if not self._check_kings_facing(to_row, to_col, board):
            return False
        
        return True
    
    def _check_kings_facing(self, to_row, to_col, board):
        """
        检查移动后将帅是否会照面
        将帅不能在同一列且中间无棋子
        """
        # 获取对方将/帅的位置
        enemy_color = 'BLACK' if self.color == 'RED' else 'RED'
        enemy_king_pos = board.king_positions.get(enemy_color)
        
        if not enemy_king_pos:
            return True
        
        enemy_row, enemy_col = enemy_king_pos
        
        # 如果不在同一列，不会照面
        if to_col != enemy_col:
            return True
        
        # 在同一列，检查中间是否有棋子
        min_row = min(to_row, enemy_row)
        max_row = max(to_row, enemy_row)
        
        for row in range(min_row + 1, max_row):
            if board.get_piece(row, to_col) is not None:
                return True  # 中间有棋子，不会照面
        
        # 中间没有棋子，会照面，移动不合法
        return False
