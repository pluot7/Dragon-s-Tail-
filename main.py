#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dragon's Tail - 主入口
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("[MAIN] 启动游戏...")

# 导入游戏
from game import GameWindow

# 创建游戏窗口
window = GameWindow()

# BGM 由 AudioManager 统一管理，在 _start_game 中播放
# 不在这里播放，避免重复叠加

# 运行游戏
print("[MAIN] 启动游戏主循环...")
import arcade
arcade.run()
