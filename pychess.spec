# -*- mode: python ; coding: utf-8 -*-
# 中国象棋 PyInstaller 打包配置
# 在项目根目录执行: pyinstaller pychess.spec

import os

block_cipher = None

# 项目根目录（config.py 所在目录）
project_root = os.path.dirname(os.path.abspath(SPEC))

a = Analysis(
    ['program/main.py'],
    pathex=[project_root],
    binaries=[],
    datas=[],
    hiddenimports=[
        'config',
        'program',
        'program.game',
        'program.board',
        'program.ai',
        'program.piece',
        'program.pieces',
        'program.pieces.king',
        'program.pieces.advisor',
        'program.pieces.elephant',
        'program.pieces.horse',
        'program.pieces.rook',
        'program.pieces.cannon',
        'program.pieces.pawn',
        'pygame',
        'pygame._sdl2',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ChineseChess',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 不显示控制台窗口（GUI 游戏）
)

# 输出目录模式：exe 与依赖在同一文件夹，便于整体复制给他人
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ChineseChess',
)
