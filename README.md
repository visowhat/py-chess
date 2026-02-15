# 中国象棋 Chinese Chess (Xiangqi)

[![Python Version](https://img.shields.io/badge/python-3.14-blue.svg)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/pygame--ce-2.5.6-green.svg)](https://pyga.me/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)

一款使用 Python 和 Pygame 开发的中国象棋游戏，支持双人对战、走棋提示、悔棋等功能。

![中国象棋](https://img.shields.io/badge/游戏类型-策略棋类-red)

## ✨ 特性

- 🎮 完整的中国象棋规则实现
- 🎨 精美的中式风格界面
- 🖱️ 友好的鼠标操作体验
- 💡 合法走法提示
- ↩️ 悔棋功能
- 🔊 音效系统
- 📝 走棋历史记录
- 🎯 将军提示

## 🚀 快速开始

### 环境要求

- Python 3.12 或更高版本
- pygame-ce 2.5.6+

### 安装

1. **克隆项目**

```bash
git clone https://github.com/visowhat/py-chess.git
cd py-chess
```

2. **安装依赖**

```bash
pip install -r requirements.txt
```

或者直接安装 pygame-ce：

```bash
pip install pygame-ce
```

3. **运行游戏**

```bash
python main.py
```

## 🎮 游戏玩法

### 基本操作

- **选择棋子**: 点击己方棋子
- **移动棋子**: 点击高亮的目标位置
- **取消选择**: 再次点击已选棋子或点击空白区域
- **悔棋**: 点击"悔棋"按钮
- **重新开始**: 点击"重新开始"按钮

### 游戏规则

中国象棋是一种两人对弈的策略棋类游戏，规则如下：

- **红方先手**，双方轮流走棋
- **吃掉对方的将/帅**即获胜
- 每种棋子有特定的移动规则
- 详细规则请参考 [PROJECT_REQUIREMENTS.md](PROJECT_REQUIREMENTS.md)

## 📁 项目结构

```
py-chess/
├── main.py                 # 主程序入口
├── config.py              # 配置文件
├── game.py                # 游戏主逻辑
├── board.py               # 棋盘类
├── piece.py               # 棋子基类
├── pieces/                # 各种棋子类
│   ├── king.py           # 将/帅
│   ├── advisor.py        # 士/仕
│   ├── elephant.py       # 象/相
│   ├── horse.py          # 马
│   ├── rook.py           # 车
│   ├── cannon.py         # 炮
│   └── pawn.py           # 兵/卒
├── ui/                    # 界面相关
├── assets/                # 资源文件
│   ├── images/           # 图片资源
│   └── sounds/           # 音效文件
├── tests/                 # 测试文件
├── requirements.txt       # 依赖列表
├── README.md             # 项目说明（本文件）
└── PROJECT_REQUIREMENTS.md # 详细需求文档
```

## 🛠️ 开发计划

- [x] 项目初始化
- [x] 需求文档编写
- [ ] 棋盘和界面实现
- [ ] 棋子系统实现
- [ ] 游戏逻辑实现
- [ ] 交互功能实现
- [ ] 音效系统实现
- [ ] 测试和优化
- [ ] 发布 v1.0.0

详细开发计划请查看 [PROJECT_REQUIREMENTS.md](PROJECT_REQUIREMENTS.md)

## 📖 文档

- [项目需求文档](PROJECT_REQUIREMENTS.md) - 详细的功能需求和开发计划
- [贡献指南](CONTRIBUTING.md) - 如何参与项目开发（待添加）

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 👤 作者

**visowhat**

- GitHub: [@visowhat](https://github.com/visowhat)

## 🙏 致谢

- [Pygame Community](https://www.pygame.org/) - 优秀的游戏开发库
- 中国象棋爱好者社区

## 📝 更新日志

### v0.1.0 (2026-02-15)
- 项目初始化
- 完成需求文档

---

⭐ 如果这个项目对你有帮助，请给它一个 Star！
