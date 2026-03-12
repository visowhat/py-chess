"""
中国象棋游戏配置文件
包含所有游戏常量、颜色、尺寸等配置
"""

# ==================== 窗口配置 ====================

# 窗口尺寸
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
FPS = 60

# 窗口标题
WINDOW_TITLE = "中国象棋 Chinese Chess"

# ==================== 棋盘配置 ====================

# 棋盘尺寸
BOARD_WIDTH = 630      # 棋盘宽度
BOARD_HEIGHT = 700     # 棋盘高度
BOARD_MARGIN = 35      # 棋盘边距

# 格子尺寸
GRID_SIZE = 70         # 每个格子的大小
PIECE_SIZE = 60        # 棋子大小

# 棋盘位置（在窗口中）
BOARD_X = 50           # 棋盘左上角 X 坐标
BOARD_Y = 50           # 棋盘左上角 Y 坐标

# 棋盘格子数
BOARD_ROWS = 10        # 行数
BOARD_COLS = 9         # 列数

# ==================== 颜色配置 ====================

# 背景和棋盘颜色
BACKGROUND_COLOR = (139, 90, 43)       # 木纹棕色背景
BOARD_COLOR = (244, 164, 96)           # 沙褐色棋盘
LINE_COLOR = (0, 0, 0)                 # 黑色线条
RIVER_TEXT_COLOR = (128, 128, 128)     # 楚河汉界文字颜色

# 棋子颜色
RED_PIECE_COLOR = (220, 20, 60)        # 红方棋子（深红色）
BLACK_PIECE_COLOR = (0, 0, 0)          # 黑方棋子（黑色）
RED_PIECE_BG = (255, 248, 220)         # 红方棋子背景（米白色）
BLACK_PIECE_BG = (245, 245, 220)       # 黑方棋子背景（浅黄色）

# 高亮颜色（带透明度）
SELECTED_COLOR = (255, 255, 0)         # 选中棋子高亮（黄色）
VALID_MOVE_COLOR = (0, 255, 0)         # 合法移动位置（绿色）
LAST_MOVE_COLOR = (255, 165, 0)        # 上一步移动（橙色）
CHECK_COLOR = (255, 0, 0)              # 将军警告（红色）

# 透明度
HIGHLIGHT_ALPHA = 100                  # 高亮透明度

# UI 颜色
PANEL_BG_COLOR = (245, 222, 179)       # 信息面板背景（小麦色）
BUTTON_COLOR = (210, 180, 140)         # 按钮颜色（棕褐色）
BUTTON_HOVER_COLOR = (188, 143, 143)   # 按钮悬停颜色
BUTTON_TEXT_COLOR = (0, 0, 0)          # 按钮文字颜色
TEXT_COLOR = (0, 0, 0)                 # 一般文字颜色
TITLE_COLOR = (139, 0, 0)              # 标题颜色（深红色）

# ==================== 字体配置 ====================

# 字体大小
PIECE_FONT_SIZE = 36                   # 棋子字体大小
TITLE_FONT_SIZE = 32                   # 标题字体大小
NORMAL_FONT_SIZE = 20                  # 正常文字大小
SMALL_FONT_SIZE = 16                   # 小字体大小

# 字体名称（优先使用中文字体）
CHINESE_FONTS = [
    "simhei",          # 黑体
    "simsun",          # 宋体
    "microsoftyahei",  # 微软雅黑
    "kaiti",           # 楷体
    "fangsong",        # 仿宋
    "arial",           # 备用英文字体
]

# ==================== 游戏配置 ====================

# 玩家标识
RED_PLAYER = 0         # 红方
BLACK_PLAYER = 1       # 黑方

# 棋子类型（用于内部识别）
PIECE_TYPES = {
    'KING': 'k',       # 将/帅
    'ADVISOR': 'a',    # 士/仕
    'ELEPHANT': 'e',   # 象/相
    'HORSE': 'h',      # 马
    'ROOK': 'r',       # 车
    'CANNON': 'c',     # 炮
    'PAWN': 'p',       # 兵/卒
}

# 棋子中文名称
PIECE_NAMES = {
    # 红方
    'RED_KING': '帅',
    'RED_ADVISOR': '仕',
    'RED_ELEPHANT': '相',
    'RED_HORSE': '马',
    'RED_ROOK': '车',
    'RED_CANNON': '炮',
    'RED_PAWN': '兵',
    # 黑方
    'BLACK_KING': '将',
    'BLACK_ADVISOR': '士',
    'BLACK_ELEPHANT': '象',
    'BLACK_HORSE': '马',
    'BLACK_ROOK': '车',
    'BLACK_CANNON': '炮',
    'BLACK_PAWN': '卒',
}

# 初始布局（y, x）
INITIAL_POSITIONS = {
    # 黑方（上方，y=0-4）
    'BLACK': {
        'ROOK': [(0, 0), (0, 8)],
        'HORSE': [(0, 1), (0, 7)],
        'ELEPHANT': [(0, 2), (0, 6)],
        'ADVISOR': [(0, 3), (0, 5)],
        'KING': [(0, 4)],
        'CANNON': [(2, 1), (2, 7)],
        'PAWN': [(3, 0), (3, 2), (3, 4), (3, 6), (3, 8)],
    },
    # 红方（下方，y=5-9）
    'RED': {
        'ROOK': [(9, 0), (9, 8)],
        'HORSE': [(9, 1), (9, 7)],
        'ELEPHANT': [(9, 2), (9, 6)],
        'ADVISOR': [(9, 3), (9, 5)],
        'KING': [(9, 4)],
        'CANNON': [(7, 1), (7, 7)],
        'PAWN': [(6, 0), (6, 2), (6, 4), (6, 6), (6, 8)],
    },
}

# ==================== 音效配置 ====================

# 音效文件路径
SOUNDS = {
    'MOVE': 'assets/sounds/move.wav',
    'CAPTURE': 'assets/sounds/capture.wav',
    'CHECK': 'assets/sounds/check.wav',
    'WIN': 'assets/sounds/win.wav',
    'ILLEGAL': 'assets/sounds/illegal.wav',
}

# 音量设置
SOUND_VOLUME = 0.7
MUSIC_VOLUME = 0.3

# ==================== 动画配置 ====================

# 移动动画
ANIMATION_ENABLED = True
ANIMATION_SPEED = 15       # 动画速度（像素/帧）
ANIMATION_DURATION = 200   # 动画持续时间（毫秒）

# ==================== UI 面板配置 ====================

# 信息面板位置和尺寸
PANEL_X = 730              # 面板左上角 X 坐标
PANEL_Y = 50               # 面板左上角 Y 坐标
PANEL_WIDTH = 250          # 面板宽度
PANEL_HEIGHT = 700         # 面板高度

# 按钮尺寸
BUTTON_WIDTH = 200
BUTTON_HEIGHT = 40
BUTTON_MARGIN = 10

# ==================== 游戏状态 ====================

GAME_STATES = {
    'MENU': 0,             # 主菜单
    'PLAYING': 1,          # 游戏中
    'PAUSED': 2,           # 暂停
    'GAME_OVER': 3,        # 游戏结束
    'ENDGAME_SELECT': 4,   # 残局选题界面
}

# ==================== 残局模式配置 ====================

# 难度标签颜色 (R, G, B)
ENDGAME_DIFFICULTY_COLORS = {
    1: (34, 139, 34),    # 简单 - 绿色
    2: (210, 105, 30),   # 中等 - 橙色
    3: (178, 34, 34),    # 困难 - 深红
}

# 选题界面每行排列题目数
ENDGAME_PUZZLES_PER_ROW = 2

# ==================== 调试配置 ====================

DEBUG_MODE = False         # 调试模式
SHOW_FPS = True            # 显示 FPS
SHOW_COORDINATES = False   # 显示坐标
SHOW_LEGAL_MOVES = True    # 显示合法移动提示

# ==================== 辅助函数 ====================

def get_board_position(row, col):
    """
    将棋盘坐标转换为屏幕像素坐标
    
    Args:
        row: 行号 (0-9)
        col: 列号 (0-8)
    
    Returns:
        tuple: (x, y) 屏幕坐标
    """
    x = BOARD_X + BOARD_MARGIN + col * GRID_SIZE
    y = BOARD_Y + BOARD_MARGIN + row * GRID_SIZE
    return (x, y)


def get_board_coords(x, y):
    """
    将屏幕像素坐标转换为棋盘坐标
    
    Args:
        x: 屏幕 X 坐标
        y: 屏幕 Y 坐标
    
    Returns:
        tuple: (row, col) 棋盘坐标，如果不在棋盘范围内则返回 None
    """
    # 检查是否在棋盘范围内
    if (x < BOARD_X + BOARD_MARGIN - PIECE_SIZE // 2 or 
        x > BOARD_X + BOARD_MARGIN + (BOARD_COLS - 1) * GRID_SIZE + PIECE_SIZE // 2 or
        y < BOARD_Y + BOARD_MARGIN - PIECE_SIZE // 2 or 
        y > BOARD_Y + BOARD_MARGIN + (BOARD_ROWS - 1) * GRID_SIZE + PIECE_SIZE // 2):
        return None
    
    # 计算最近的交叉点
    col = round((x - BOARD_X - BOARD_MARGIN) / GRID_SIZE)
    row = round((y - BOARD_Y - BOARD_MARGIN) / GRID_SIZE)
    
    # 确保在范围内
    if 0 <= row < BOARD_ROWS and 0 <= col < BOARD_COLS:
        return (row, col)
    
    return None


def is_in_red_palace(row, col):
    """检查位置是否在红方九宫格内"""
    return 7 <= row <= 9 and 3 <= col <= 5


def is_in_black_palace(row, col):
    """检查位置是否在黑方九宫格内"""
    return 0 <= row <= 2 and 3 <= col <= 5


def is_red_side(row):
    """检查是否在红方区域"""
    return row >= 5


def is_black_side(row):
    """检查是否在黑方区域"""
    return row <= 4
