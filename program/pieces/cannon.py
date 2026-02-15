"""
炮类
- 移动规则同车（横向或纵向直线移动）
- 吃子时必须跳过一个棋子（炮打隔山）
- 不吃子时不能跳过棋子
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from program.piece import Piece


class Cannon(Piece):
    """炮"""
    
    def __init__(self, color):
        super().__init__(color, 'CANNON')
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, board):
        """
        检查移动是否合法
        
        规则：
        1. 只能横向或纵向移动
        2. 不吃子时，路径必须畅通
        3. 吃子时，必须跳过恰好一个棋子
        """
        # 必须横向或纵向移动
        if from_row != to_row and from_col != to_col:
            return False
        
        target_piece = board.get_piece(to_row, to_col)
        pieces_between = board.count_pieces_between(from_row, from_col, to_row, to_col)
        
        if target_piece is None:
            # 不吃子，路径必须畅通
            return pieces_between == 0
        else:
            # 吃子，必须跳过恰好一个棋子
            return pieces_between == 1
