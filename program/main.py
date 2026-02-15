"""
中国象棋游戏主程序入口
Chinese Chess Game - Main Entry Point
"""

import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from program.game import ChessGame


def main():
    """主函数"""
    print("=" * 50)
    print("中国象棋 Chinese Chess")
    print("版本: 0.1.0")
    print("作者: visowhat")
    print("=" * 50)
    print()
    print("游戏说明：")
    print("- 鼠标点击选择和移动棋子")
    print("- U键: 悔棋")
    print("- R键: 重新开始")
    print("- ESC键: 退出游戏")
    print()
    print("正在启动游戏...")
    print("=" * 50)
    
    try:
        # 创建并运行游戏
        game = ChessGame()
        game.run()
    
    except Exception as e:
        print(f"\n游戏运行出错: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")


if __name__ == '__main__':
    main()
