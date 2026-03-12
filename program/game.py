"""
游戏主逻辑类
负责游戏流程控制、UI渲染、用户交互
"""

import pygame
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import *
from program.board import Board
from program.ai import get_best_move
from program.endgame import get_all_puzzles, get_next_puzzle


class ChessGame:
    """中国象棋游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        pygame.init()
        
        # 创建窗口
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        
        # 时钟
        self.clock = pygame.time.Clock()
        
        # 游戏状态：先显示主菜单
        self.running = True
        self.game_state = GAME_STATES['MENU']
        self.game_mode = None  # 'vs_human' 对战模式 | 'vs_ai' 人机模式（玩家红，AI黑）
        
        # 棋盘（进入对局后再创建）
        self.board = None
        
        # 选中的棋子
        self.selected_piece_pos = None
        self.valid_moves = []
        
        # 上一步移动
        self.last_move = []
        
        # 人机模式：红方走完后需要触发 AI 走棋
        self.pending_ai_move = False
        
        # 残局模式相关
        self.endgame_puzzles = get_all_puzzles()
        self.current_puzzle = None
        self.endgame_win = False       # 本局结果：True=通关，False=失败
        self.endgame_buttons = []      # 选题界面卡片按钮列表
        
        # 主菜单按钮
        self.menu_buttons = self._create_menu_buttons()
        
        # 加载字体
        self.load_fonts()
        
        # FPS显示
        self.show_fps = SHOW_FPS
    
    def _create_menu_buttons(self):
        """创建主菜单按钮（对战模式、人机模式、残局练习）"""
        center_x = WINDOW_WIDTH // 2
        start_y = 300
        btn_w, btn_h = 320, 56
        spacing = 80
        buttons = []
        items = [
            ('对战模式', 'vs_human'),
            ('人机模式 (你红 / AI黑)', 'vs_ai'),
            ('残局练习', 'endgame'),
        ]
        for i, (label, mode) in enumerate(items):
            rect = pygame.Rect(0, 0, btn_w, btn_h)
            rect.center = (center_x, start_y + i * spacing)
            buttons.append({'label': label, 'rect': rect, 'mode': mode})
        return buttons
    
    def _blit_clipped(self, surface, dest_rect, clip_rect):
        """在 clip_rect 内绘制 surface，超出部分裁剪"""
        self.screen.set_clip(clip_rect)
        self.screen.blit(surface, dest_rect)
        self.screen.set_clip(None)

    def load_fonts(self):
        """加载字体"""
        try:
            # 尝试加载中文字体
            self.piece_font = pygame.font.SysFont(','.join(CHINESE_FONTS), PIECE_FONT_SIZE, bold=True)
            self.title_font = pygame.font.SysFont(','.join(CHINESE_FONTS), TITLE_FONT_SIZE, bold=True)
            self.normal_font = pygame.font.SysFont(','.join(CHINESE_FONTS), NORMAL_FONT_SIZE)
            self.small_font = pygame.font.SysFont(','.join(CHINESE_FONTS), SMALL_FONT_SIZE)
        except:
            # 备用字体
            self.piece_font = pygame.font.Font(None, PIECE_FONT_SIZE + 6)
            self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE + 6)
            self.normal_font = pygame.font.Font(None, NORMAL_FONT_SIZE + 4)
            self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE + 2)
    
    def start_game(self, mode):
        """选择模式后开始对局"""
        self.game_mode = mode
        self.board = Board()
        self.board.setup_initial_position()
        self.selected_piece_pos = None
        self.valid_moves = []
        self.last_move = []
        self.pending_ai_move = False
        self.current_puzzle = None
        self.endgame_win = False
        self.game_state = GAME_STATES['PLAYING']

    def start_endgame_puzzle(self, puzzle):
        """加载残局题目并开始对局"""
        from program.pieces.king import King
        from program.pieces.advisor import Advisor
        from program.pieces.elephant import Elephant
        from program.pieces.horse import Horse
        from program.pieces.rook import Rook
        from program.pieces.cannon import Cannon
        from program.pieces.pawn import Pawn

        _piece_cls = {
            'KING': King, 'ADVISOR': Advisor, 'ELEPHANT': Elephant,
            'HORSE': Horse, 'ROOK': Rook, 'CANNON': Cannon, 'PAWN': Pawn,
        }

        self.board = Board()
        # 不调用 setup_initial_position，手动摆子
        for (color, piece_type, row, col) in puzzle['pieces']:
            cls = _piece_cls.get(piece_type)
            if cls:
                piece = cls(color)
                self.board.place_piece(piece, row, col)
                if piece_type == 'KING':
                    self.board.king_positions[color] = (row, col)

        # 设置先手方
        first = puzzle.get('first_player', 'RED')
        self.board.current_player = RED_PLAYER if first == 'RED' else BLACK_PLAYER

        self.game_mode = 'vs_ai'
        self.selected_piece_pos = None
        self.valid_moves = []
        self.last_move = []
        self.pending_ai_move = False
        self.current_puzzle = puzzle
        self.endgame_win = False
        self.game_state = GAME_STATES['PLAYING']

    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_b:
                    # B键：残局模式下返回选题界面
                    if self.current_puzzle is not None:
                        self._enter_endgame_select()
                elif self.game_state == GAME_STATES['PLAYING'] and self.board:
                    if event.key == pygame.K_u:
                        self.undo_move()
                    elif event.key == pygame.K_r:
                        self.restart_game()
                elif self.game_state == GAME_STATES['GAME_OVER']:
                    if event.key == pygame.K_r:
                        self.restart_game()
                    elif event.key == pygame.K_n and self.current_puzzle and self.endgame_win:
                        next_p = get_next_puzzle(self.current_puzzle['id'])
                        if next_p:
                            self.start_endgame_puzzle(next_p)
                        else:
                            self._enter_endgame_select()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button != 1:
                    continue
                if self.game_state == GAME_STATES['MENU']:
                    self._handle_menu_click(event.pos)
                elif self.game_state == GAME_STATES['ENDGAME_SELECT']:
                    self._handle_endgame_select_click(event.pos)
                else:
                    self.handle_click(event.pos)
    
    def _handle_menu_click(self, pos):
        """主菜单按钮点击"""
        for btn in self.menu_buttons:
            if btn['rect'].collidepoint(pos):
                if btn['mode'] == 'endgame':
                    self._enter_endgame_select()
                else:
                    self.start_game(btn['mode'])
                return

    def _enter_endgame_select(self):
        """进入残局选题界面，构建题目卡片按钮"""
        self.game_state = GAME_STATES['ENDGAME_SELECT']
        self._build_endgame_buttons()

    def _build_endgame_buttons(self):
        """根据题库列表构建选题卡片按钮"""
        self.endgame_buttons = []
        per_row = ENDGAME_PUZZLES_PER_ROW
        card_w = 340
        card_h = 120
        gap_x = 40
        gap_y = 20
        total_w = per_row * card_w + (per_row - 1) * gap_x
        start_x = (WINDOW_WIDTH - total_w) // 2
        start_y = 160
        for idx, puzzle in enumerate(self.endgame_puzzles):
            row_idx = idx // per_row
            col_idx = idx % per_row
            x = start_x + col_idx * (card_w + gap_x)
            y = start_y + row_idx * (card_h + gap_y)
            rect = pygame.Rect(x, y, card_w, card_h)
            self.endgame_buttons.append({'rect': rect, 'puzzle': puzzle})

    def _handle_endgame_select_click(self, pos):
        """残局选题界面点击处理"""
        # 返回主菜单按钮
        if hasattr(self, '_endgame_back_btn') and self._endgame_back_btn.collidepoint(pos):
            self.game_state = GAME_STATES['MENU']
            return
        for btn in self.endgame_buttons:
            if btn['rect'].collidepoint(pos):
                self.start_endgame_puzzle(btn['puzzle'])
                return
    
    def handle_click(self, pos):
        """处理鼠标点击"""
        if self.game_state == GAME_STATES['MENU'] or self.board is None:
            return
        # 人机模式：轮到黑方（AI）时，不响应棋盘点击
        if self.game_mode == 'vs_ai' and self.board.get_player_color() == 'BLACK':
            return
        
        # 将屏幕坐标转换为棋盘坐标
        board_coords = get_board_coords(pos[0], pos[1])
        
        if not board_coords:
            self.selected_piece_pos = None
            self.valid_moves = []
            return
        
        row, col = board_coords
        
        # 如果已经选中了棋子
        if self.selected_piece_pos:
            from_row, from_col = self.selected_piece_pos
            
            # 如果点击的是合法移动位置
            if (row, col) in self.valid_moves:
                success, captured = self.board.move_piece(from_row, from_col, row, col)
                if success:
                    self.last_move = [(from_row, from_col), (row, col)]
                    self.selected_piece_pos = None
                    self.valid_moves = []
                    self.check_game_over()
                    # 人机模式：红方走完后，标记需要 AI 走棋
                    if self.game_mode == 'vs_ai' and self.game_state == GAME_STATES['PLAYING']:
                        if self.board.get_player_color() == 'BLACK':
                            self.pending_ai_move = True
            else:
                self.try_select_piece(row, col)
        else:
            self.try_select_piece(row, col)
    
    def try_select_piece(self, row, col):
        """尝试选择棋子"""
        piece = self.board.get_piece(row, col)
        
        # 必须是当前玩家的棋子
        if piece and piece.color == self.board.get_player_color():
            self.selected_piece_pos = (row, col)
            self.valid_moves = self.board.get_valid_moves(row, col)
        else:
            self.selected_piece_pos = None
            self.valid_moves = []
    
    def _do_ai_move(self):
        """人机模式：由 AI 执黑走一步"""
        if not self.board or self.board.get_player_color() != 'BLACK':
            self.pending_ai_move = False
            return
        move = get_best_move(self.board, depth=2)  # 深度2避免卡顿，可改为3/4增强AI
        if move:
            (from_row, from_col), (to_row, to_col) = move
            success, _ = self.board.move_piece(from_row, from_col, to_row, to_col)
            if success:
                self.last_move = [(from_row, from_col), (to_row, to_col)]
                self.check_game_over()
        self.pending_ai_move = False
    
    def undo_move(self):
        """悔棋"""
        if not self.board:
            return
        if self.board.undo_move():
            self.selected_piece_pos = None
            self.valid_moves = []
            if len(self.board.move_history) > 0:
                last = self.board.move_history[-1]
                self.last_move = [last['from'], last['to']]
            else:
                self.last_move = []
    
    def restart_game(self):
        """重新开始游戏（保持当前模式）"""
        self.start_game(self.game_mode if self.game_mode else 'vs_human')
    
    def check_game_over(self):
        """检查游戏是否结束：普通模式 + 残局模式"""
        player_color = self.board.get_player_color()
        if self.board.is_checkmate(player_color):
            self.game_state = GAME_STATES['GAME_OVER']
            if self.current_puzzle is not None:
                # 残局：当前轮到谁走棋谁被将死
                # player_color 是被将死的一方
                self.endgame_win = (player_color == 'BLACK')
    
    def draw(self):
        """绘制游戏画面"""
        self.screen.fill(BACKGROUND_COLOR)
        
        if self.game_state == GAME_STATES['MENU']:
            self.draw_menu()
            pygame.display.flip()
            return

        if self.game_state == GAME_STATES['ENDGAME_SELECT']:
            self.draw_endgame_select()
            pygame.display.flip()
            return
        
        if self.board is None:
            pygame.display.flip()
            return
        
        self.draw_board()
        self.draw_highlights()
        self.draw_pieces()
        self.draw_info_panel()
        
        if self.game_state == GAME_STATES['GAME_OVER']:
            self.draw_game_over()
        
        if self.show_fps:
            self.draw_fps()
        
        pygame.display.flip()
    
    def draw_menu(self):
        """绘制主菜单（选择对战模式 / 人机模式）"""
        # 标题
        title = self.title_font.render('中国象棋', True, TITLE_COLOR)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 180))
        self.screen.blit(title, title_rect)
        
        subtitle = self.normal_font.render('Chinese Chess', True, TEXT_COLOR)
        sub_rect = subtitle.get_rect(center=(WINDOW_WIDTH // 2, 240))
        self.screen.blit(subtitle, sub_rect)
        
        pygame.draw.line(
            self.screen, LINE_COLOR,
            (WINDOW_WIDTH // 2 - 120, 270),
            (WINDOW_WIDTH // 2 + 120, 270), 2
        )
        
        # 选择模式
        prompt = self.normal_font.render('请选择游戏模式', True, TEXT_COLOR)
        prompt_rect = prompt.get_rect(center=(WINDOW_WIDTH // 2, 300))
        self.screen.blit(prompt, prompt_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        for btn in self.menu_buttons:
            is_hover = btn['rect'].collidepoint(mouse_pos)
            color = BUTTON_HOVER_COLOR if is_hover else BUTTON_COLOR
            pygame.draw.rect(self.screen, color, btn['rect'], border_radius=8)
            pygame.draw.rect(self.screen, LINE_COLOR, btn['rect'], 2, border_radius=8)
            text = self.normal_font.render(btn['label'], True, TEXT_COLOR)
            # 若文字过宽则用缩小字体重绘，保证不超出按钮
            margin = 24
            if text.get_width() > btn['rect'].width - margin:
                text = self.small_font.render(btn['label'], True, TEXT_COLOR)
            text_rect = text.get_rect(center=btn['rect'].center)
            self._blit_clipped(text, text_rect, btn['rect'])
        
        hint = self.small_font.render('ESC 键退出', True, TEXT_COLOR)
        hint_rect = hint.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 40))
        self.screen.blit(hint, hint_rect)
    
    def draw_board(self):
        """绘制棋盘"""
        # 棋盘背景
        board_rect = pygame.Rect(
            BOARD_X, BOARD_Y,
            BOARD_WIDTH + 2 * BOARD_MARGIN,
            BOARD_HEIGHT + 2 * BOARD_MARGIN
        )
        pygame.draw.rect(self.screen, BOARD_COLOR, board_rect)
        pygame.draw.rect(self.screen, LINE_COLOR, board_rect, 3)
        
        # 绘制网格线
        for row in range(BOARD_ROWS):
            start_x = BOARD_X + BOARD_MARGIN
            end_x = BOARD_X + BOARD_MARGIN + (BOARD_COLS - 1) * GRID_SIZE
            y = BOARD_Y + BOARD_MARGIN + row * GRID_SIZE
            pygame.draw.line(self.screen, LINE_COLOR, (start_x, y), (end_x, y), 2)
        
        for col in range(BOARD_COLS):
            x = BOARD_X + BOARD_MARGIN + col * GRID_SIZE
            # 上半部分
            start_y = BOARD_Y + BOARD_MARGIN
            end_y = BOARD_Y + BOARD_MARGIN + 4 * GRID_SIZE
            pygame.draw.line(self.screen, LINE_COLOR, (x, start_y), (x, end_y), 2)
            # 下半部分
            start_y = BOARD_Y + BOARD_MARGIN + 5 * GRID_SIZE
            end_y = BOARD_Y + BOARD_MARGIN + 9 * GRID_SIZE
            pygame.draw.line(self.screen, LINE_COLOR, (x, start_y), (x, end_y), 2)
        
        # 绘制九宫格斜线
        self.draw_palace_lines(0, 2)
        self.draw_palace_lines(7, 9)
        
        # 绘制楚河汉界
        self.draw_river()
    
    def draw_palace_lines(self, start_row, end_row):
        """绘制九宫格斜线"""
        x1 = BOARD_X + BOARD_MARGIN + 3 * GRID_SIZE
        x2 = BOARD_X + BOARD_MARGIN + 5 * GRID_SIZE
        y1 = BOARD_Y + BOARD_MARGIN + start_row * GRID_SIZE
        y2 = BOARD_Y + BOARD_MARGIN + end_row * GRID_SIZE
        
        pygame.draw.line(self.screen, LINE_COLOR, (x1, y1), (x2, y2), 2)
        pygame.draw.line(self.screen, LINE_COLOR, (x2, y1), (x1, y2), 2)
    
    def draw_river(self):
        """绘制楚河汉界"""
        y = BOARD_Y + BOARD_MARGIN + 4.5 * GRID_SIZE
        
        text = self.title_font.render('楚河', True, RIVER_TEXT_COLOR)
        text_rect = text.get_rect(center=(BOARD_X + BOARD_MARGIN + 2 * GRID_SIZE, y))
        self.screen.blit(text, text_rect)
        
        text = self.title_font.render('汉界', True, RIVER_TEXT_COLOR)
        text_rect = text.get_rect(center=(BOARD_X + BOARD_MARGIN + 6 * GRID_SIZE, y))
        self.screen.blit(text, text_rect)
    
    def draw_pieces(self):
        """绘制所有棋子"""
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                piece = self.board.get_piece(row, col)
                if piece:
                    x, y = get_board_position(row, col)
                    
                    # 绘制棋子背景圆
                    bg_color = RED_PIECE_BG if piece.color == 'RED' else BLACK_PIECE_BG
                    pygame.draw.circle(self.screen, bg_color, (x, y), PIECE_SIZE // 2)
                    pygame.draw.circle(self.screen, LINE_COLOR, (x, y), PIECE_SIZE // 2, 2)
                    
                    # 绘制棋子文字
                    piece_color = RED_PIECE_COLOR if piece.color == 'RED' else BLACK_PIECE_COLOR
                    text = self.piece_font.render(piece.get_chinese_name(), True, piece_color)
                    text_rect = text.get_rect(center=(x, y))
                    self.screen.blit(text, text_rect)
    
    def draw_highlights(self):
        """绘制高亮效果"""
        # 上一步移动高亮
        for pos in self.last_move:
            x, y = get_board_position(pos[0], pos[1])
            s = pygame.Surface((PIECE_SIZE, PIECE_SIZE), pygame.SRCALPHA)
            s.fill((*LAST_MOVE_COLOR, HIGHLIGHT_ALPHA))
            self.screen.blit(s, (x - PIECE_SIZE // 2, y - PIECE_SIZE // 2))
        
        # 选中棋子高亮
        if self.selected_piece_pos:
            x, y = get_board_position(self.selected_piece_pos[0], self.selected_piece_pos[1])
            pygame.draw.circle(self.screen, SELECTED_COLOR, (x, y), PIECE_SIZE // 2 + 3, 3)
        
        # 合法移动位置高亮
        for pos in self.valid_moves:
            x, y = get_board_position(pos[0], pos[1])
            pygame.draw.circle(self.screen, VALID_MOVE_COLOR, (x, y), 10)
            pygame.draw.circle(self.screen, VALID_MOVE_COLOR, (x, y), PIECE_SIZE // 2, 2)
        
        # 将军警告
        player_color = self.board.get_player_color()
        if self.board.is_in_check(player_color):
            king_pos = self.board.king_positions[player_color]
            if king_pos:
                x, y = get_board_position(king_pos[0], king_pos[1])
                pygame.draw.circle(self.screen, CHECK_COLOR, (x, y), PIECE_SIZE // 2 + 5, 3)
    
    def draw_info_panel(self):
        """绘制信息面板"""
        # 面板背景
        panel_rect = pygame.Rect(PANEL_X, PANEL_Y, PANEL_WIDTH, PANEL_HEIGHT)
        pygame.draw.rect(self.screen, PANEL_BG_COLOR, panel_rect)
        pygame.draw.rect(self.screen, LINE_COLOR, panel_rect, 2)
        # 面板内所有文字不超出边框
        inner = pygame.Rect(PANEL_X + 20, PANEL_Y + 20, PANEL_WIDTH - 40, PANEL_HEIGHT - 40)
        self.screen.set_clip(inner)
        
        # 标题
        title = self.title_font.render('游戏信息', True, TITLE_COLOR)
        self.screen.blit(title, (PANEL_X + 75, PANEL_Y + 20))
        
        # 分隔线
        pygame.draw.line(
            self.screen, LINE_COLOR,
            (PANEL_X + 20, PANEL_Y + 60),
            (PANEL_X + PANEL_WIDTH - 20, PANEL_Y + 60), 2
        )
        
        # 当前模式（人机时显示）
        y_offset = PANEL_Y + 80
        if self.game_mode == 'vs_ai':
            mode_text = '人机（你执红）'
            self.draw_text_item('模式', mode_text, y_offset, TEXT_COLOR)
            y_offset += 36
        # 当前回合
        player_text = '红方' if self.board.current_player == RED_PLAYER else '黑方'
        if self.game_mode == 'vs_ai':
            player_text += ' (你)' if self.board.current_player == RED_PLAYER else ' (AI)'
        player_color = RED_PIECE_COLOR if self.board.current_player == RED_PLAYER else BLACK_PIECE_COLOR
        self.draw_text_item('当前回合', player_text, y_offset, player_color)
        
        # 游戏状态
        y_offset += 50
        if self.board.is_in_check(self.board.get_player_color()):
            status_text = '将军！'
            status_color = CHECK_COLOR
        elif self.game_state == GAME_STATES['GAME_OVER']:
            status_text = '游戏结束'
            status_color = TITLE_COLOR
        else:
            status_text = '正常'
            status_color = TEXT_COLOR
        self.draw_text_item('游戏状态', status_text, y_offset, status_color)
        
        # 走棋历史
        y_offset = PANEL_Y + 200
        history_title = self.normal_font.render('走棋历史', True, TITLE_COLOR)
        self.screen.blit(history_title, (PANEL_X + 25, y_offset))
        
        y_offset += 35
        # 显示最近6步
        for i, move in enumerate(self.board.move_history[-6:]):
            move_text = f"{i+1}. {self.board.get_move_notation(move['from'][0], move['from'][1], move['to'][0], move['to'][1])}"
            text = self.small_font.render(move_text, True, TEXT_COLOR)
            self.screen.blit(text, (PANEL_X + 30, y_offset))
            y_offset += 25
        
        # 被吃棋子
        y_offset = PANEL_Y + 480
        captured_title = self.normal_font.render('被吃棋子', True, TITLE_COLOR)
        self.screen.blit(captured_title, (PANEL_X + 25, y_offset))
        
        y_offset += 35
        # 红方被吃
        red_captured = ' '.join([p.get_chinese_name() for p in self.board.captured_pieces['RED']])
        if not red_captured:
            red_captured = '无'
        red_text = self.small_font.render(f'红方: {red_captured}', True, RED_PIECE_COLOR)
        self.screen.blit(red_text, (PANEL_X + 30, y_offset))
        
        y_offset += 25
        # 黑方被吃
        black_captured = ' '.join([p.get_chinese_name() for p in self.board.captured_pieces['BLACK']])
        if not black_captured:
            black_captured = '无'
        black_text = self.small_font.render(f'黑方: {black_captured}', True, BLACK_PIECE_COLOR)
        self.screen.blit(black_text, (PANEL_X + 30, y_offset))
        
        # 操作提示
        y_offset = PANEL_Y + 600
        hints = [
            '鼠标点击选择棋子',
            'U键: 悔棋',
            'R键: 重新开始',
            'ESC键: 退出'
        ]
        if self.game_mode == 'vs_ai':
            hints.insert(0, '人机: 你红 AI黑')
        for hint in hints:
            text = self.small_font.render(hint, True, TEXT_COLOR)
            self.screen.blit(text, (PANEL_X + 30, y_offset))
            y_offset += 22
        self.screen.set_clip(None)

    def draw_text_item(self, label, value, y, value_color):
        """绘制文本项；由 draw_info_panel 的 set_clip 保证不超出面板"""
        label_text = self.normal_font.render(f'{label}:', True, TEXT_COLOR)
        self.screen.blit(label_text, (PANEL_X + 25, y))
        value_max_w = PANEL_WIDTH - 145
        value_text = self.normal_font.render(value, True, value_color)
        if value_text.get_width() > value_max_w:
            value_text = self.small_font.render(value, True, value_color)
        self.screen.blit(value_text, (PANEL_X + 140, y))
    
    def draw_game_over(self):
        """绘制游戏结束界面"""
        # 半透明遮罩
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # 胜利信息框
        box_width = 500
        box_height = 300
        box_x = (WINDOW_WIDTH - box_width) // 2
        box_y = (WINDOW_HEIGHT - box_height) // 2
        
        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        pygame.draw.rect(self.screen, PANEL_BG_COLOR, box_rect, border_radius=10)
        pygame.draw.rect(self.screen, TITLE_COLOR, box_rect, 5, border_radius=10)
        
        # 胜利标题
        winner = '黑方' if self.board.current_player == RED_PLAYER else '红方'
        winner_color = BLACK_PIECE_COLOR if winner == '黑方' else RED_PIECE_COLOR
        
        title = self.title_font.render('游戏结束', True, TITLE_COLOR)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, box_y + 80))
        self.screen.blit(title, title_rect)
        
        winner_text = self.title_font.render(f'{winner}获胜！', True, winner_color)
        winner_rect = winner_text.get_rect(center=(WINDOW_WIDTH // 2, box_y + 140))
        self.screen.blit(winner_text, winner_rect)
        
        # 提示
        if self.current_puzzle is not None:
            if self.endgame_win:
                line1 = '恭喜！残局破解成功！'
                line2 = 'N键: 下一题    B键: 返回选题'
            else:
                line1 = '很遗憾，再接再厉！'
                line2 = 'R键: 重试    B键: 返回选题'
            t1 = self.normal_font.render(line1, True, TEXT_COLOR)
            t1_rect = t1.get_rect(center=(WINDOW_WIDTH // 2, box_y + 195))
            self.screen.blit(t1, t1_rect)
            t2 = self.small_font.render(line2, True, TEXT_COLOR)
            t2_rect = t2.get_rect(center=(WINDOW_WIDTH // 2, box_y + 235))
            self.screen.blit(t2, t2_rect)
        else:
            hint = self.normal_font.render('按 R 键重新开始', True, TEXT_COLOR)
            hint_rect = hint.get_rect(center=(WINDOW_WIDTH // 2, box_y + 200))
            self.screen.blit(hint, hint_rect)
    

    def draw_endgame_select(self):
        """绘制残局选题界面"""
        self.screen.fill(BACKGROUND_COLOR)

        # 标题
        title = self.title_font.render('残局练习', True, TITLE_COLOR)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 60))
        self.screen.blit(title, title_rect)

        sub = self.small_font.render('选择一道残局题目开始练习  |  B键返回主菜单', True, TEXT_COLOR)
        sub_rect = sub.get_rect(center=(WINDOW_WIDTH // 2, 105))
        self.screen.blit(sub, sub_rect)

        pygame.draw.line(self.screen, LINE_COLOR,
                         (80, 125), (WINDOW_WIDTH - 80, 125), 2)

        mouse_pos = pygame.mouse.get_pos()
        diff_labels = {1: '★ 简单', 2: '★★ 中等', 3: '★★★ 困难'}

        for btn in self.endgame_buttons:
            rect = btn['rect']
            puzzle = btn['puzzle']
            diff = puzzle['difficulty']
            diff_color = ENDGAME_DIFFICULTY_COLORS.get(diff, TEXT_COLOR)

            is_hover = rect.collidepoint(mouse_pos)
            bg = BUTTON_HOVER_COLOR if is_hover else BUTTON_COLOR
            pygame.draw.rect(self.screen, bg, rect, border_radius=10)
            pygame.draw.rect(self.screen, diff_color, rect, 3, border_radius=10)

            # 题目序号 + 名称
            name_text = self.normal_font.render(
                f"{puzzle['id']}. {puzzle['name']}", True, TITLE_COLOR)
            self.screen.blit(name_text, (rect.x + 14, rect.y + 12))

            # 难度标签
            diff_label = self.small_font.render(
                diff_labels.get(diff, ''), True, diff_color)
            self.screen.blit(diff_label, (rect.x + 14, rect.y + 44))

            # 先手方标签（右侧）
            turn_label = self.small_font.render('红先', True, (200, 60, 60))
            self.screen.blit(turn_label, (rect.right - 60, rect.y + 44))

            # 描述
            desc_text = self.small_font.render(puzzle['description'], True, TEXT_COLOR)
            self.screen.blit(desc_text, (rect.x + 14, rect.y + 76))

        # 返回主菜单按钮
        back_w, back_h = 240, 44
        back_rect = pygame.Rect(0, 0, back_w, back_h)
        back_rect.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT - 50)
        self._endgame_back_btn = back_rect
        is_hover = back_rect.collidepoint(mouse_pos)
        pygame.draw.rect(self.screen, BUTTON_HOVER_COLOR if is_hover else BUTTON_COLOR,
                         back_rect, border_radius=8)
        pygame.draw.rect(self.screen, LINE_COLOR, back_rect, 2, border_radius=8)
        back_label = self.normal_font.render('返回主菜单', True, TEXT_COLOR)
        self.screen.blit(back_label, back_label.get_rect(center=back_rect.center))
    def draw_fps(self):
        """显示FPS"""
        fps = int(self.clock.get_fps())
        fps_text = self.small_font.render(f'FPS: {fps}', True, TEXT_COLOR)
        self.screen.blit(fps_text, (10, 10))
    
    def run(self):
        """游戏主循环"""
        while self.running:
            self.handle_events()
            
            # 人机模式：红方走完后，由 AI 走一步黑棋
            if self.pending_ai_move:
                self._do_ai_move()
            
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()
