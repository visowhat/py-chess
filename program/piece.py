"""
棋子基类
所有棋子的父类，定义通用属性和方法
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import PIECE_NAMES


class Piece:
    """棋子基类"""
    
    def __init__(self, color, piece_type):
        """
        初始化棋子
        
        Args:
            color: 'RED' 或 'BLACK'
            piece_type: 棋子类型 ('KING', 'ADVISOR', 'ELEPHANT', 'HORSE', 'ROOK', 'CANNON', 'PAWN')
        """
        self.color = color  # 'RED' 或 'BLACK'
        self.piece_type = piece_type
        self.position = None  # (row, col)
    
    def is_valid_move(self, from_row, from_col, to_row, to_col, board):
        """
        检查移动是否合法（由子类实现具体规则）
        
        Args:
            from_row: 起始行
            from_col: 起始列
            to_row: 目标行
            to_col: 目标列
            board: 棋盘对象
        
        Returns:
            bool: 移动是否合法
        """
        raise NotImplementedError("子类必须实现 is_valid_move 方法")
    
    def get_chinese_name(self):
        """获取棋子的中文名称"""
        key = f"{self.color}_{self.piece_type}"
        return PIECE_NAMES.get(key, "?")
    
    def get_possible_moves(self, board):
        """获取该棋子的所有可能移动位置"""
        if not self.position:
            return []
        
        row, col = self.position
        return board.get_valid_moves(row, col)
    
    def __str__(self):
        """字符串表示"""
        return f"{self.color[0]}{self.get_chinese_name()}"
    
    def __repr__(self):
        """调试用的字符串表示"""
        return f"{self.__class__.__name__}({self.color}, {self.position})"
