"""
车类
- 横向或纵向直线移动
- 移动距离不限
- 路径上不能有其他棋子
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from program.piece import Piece


class Rook(Piece):
    """车"""
    
    def __init__(self, color):
        super().__init__(color, 'ROOK')
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, board):
        """
        检查移动是否合法
        
        规则：
        1. 只能横向或纵向移动
        2. 路径上不能有其他棋子
        """
        # 必须横向或纵向移动
        if from_row != to_row and from_col != to_col:
            return False
        
        # 检查路径是否畅通
        if not board.is_path_clear(from_row, from_col, to_row, to_col):
            return False
        
        return True
