# ============================================================
# 游戏配置常量
# ============================================================

import sys
import os

# PyInstaller打包后的资源路径处理
# 在打包环境下，assets目录在 _internal/assets/
# 在开发环境下，assets目录在项目根目录/
def get_asset_path(relative_path: str) -> str:
    """获取资源文件的绝对路径，同时支持开发环境和PyInstaller打包环境"""
    if getattr(sys, 'frozen', False):
        # PyInstaller 打包后
        base = sys._MEIPASS  # _internal 目录
    else:
        # 开发环境，从项目根目录找
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative_path)


# 窗口尺寸（从800x600放大到1200x900，放大1.5倍）
WINDOW_WIDTH  = 1200
WINDOW_HEIGHT = 900
SCREEN_WIDTH  = WINDOW_WIDTH   # 兼容别名
SCREEN_HEIGHT = WINDOW_HEIGHT  # 兼容别名
WINDOW_TITLE  = "Dragon's Tail"

# 玩家属性（按比例放大1.5倍）
PLAYER_EXP_TO_LEVEL = 20  # 初始升级经验（下调以加快升级）
PLAYER_SPEED        = 5.0  # 移动速度（保持不变）
PLAYER_SIZE         = 58   # 39 * 1.5 ≈ 58
PLAYER_MAX_HP       = 150  # 生命值（保持不变）
PLAYER_FIRE_RATE    = 0.25 # 射速（保持不变）
PLAYER_BASE_DAMAGE  = 10   # 基础伤害（保持不变）
PLAYER_BULLET_SPEED = 18.0 # 12.0 * 1.5 = 18.0（子弹速度按比例放大）
PLAYER_INV_DURATION = 0.5  # 无敌时间（保持不变）

# 敌人属性（按比例放大1.5倍）
ENEMY_RADIUS = 52   # 35 * 1.5 ≈ 52
BOSS_RADIUS  = 82   # 55 * 1.5 ≈ 82
BOSS_EXP_GOLD = 100 # 经验值（保持不变）

# 难度曲线
ENEMIES_PER_LEVEL = 5    # 每关敌人数（保持不变）
ENEMY_SPAWN_RATE  = 1.5  # 生成率（保持不变）
SPAWN_INTERVAL    = 1.5  # 生成间隔（保持不变）
SURVIVAL_TIME     = 30.0 # 生存时间（保持不变）

# 武器冷却
LASER_CD   = 0.25
PIERCE_CD  = 3.0
SHIELD_DURATION = 5.0
SHIELD_COOLDOWN  = 15.0
HOMING_CD  = 5.0
MAGNET_RANGE = 120.0  # 80.0 * 1.5 = 120.0
MAGNET_CD   = 20.0

# 武器射程（基于新窗口尺寸重新计算）
LASER_RANGE = int(min(WINDOW_WIDTH, WINDOW_HEIGHT) * 0.7)  # 900 * 0.7 = 630px
DIAGONAL = int((WINDOW_WIDTH ** 2 + WINDOW_HEIGHT ** 2) ** 0.5)  # 屏幕对角线，1500px
NOVA_RANGE  = int(LASER_RANGE / 3)  # 中距离，激光射程的1/3 = 210px
MID_RANGE   = NOVA_RANGE  # 中距离别名，供敌人技能使用

# 经验值曲线
LEVEL_EXP     = [20, 50, 90, 140, 200, 270, 350, 440, 540, 650,
                 770, 900, 1040, 1190, 1350, 1520, 1700, 1890, 2090, 2300]
ORB_EXP_VALUE = 5
ORB_RADIUS    = 9    # 增加尺寸，更容易看到
ORB_SPEED     = 6.0  # 4.0 * 1.5 = 6.0

# 强化
UPGRADE_COOLDOWN = 2.0

# 弹幕
BULLET_HIT_INV = 0.2
BULLET_RADIUS = 7    # 5 * 1.5 ≈ 7

# 颜色
COLOR_BG           = (10, 10, 30)
COLOR_GRID         = (20, 20, 50)
COLOR_HP_BAR_BG    = (60, 60, 60)
COLOR_HP_BAR_FG    = (50, 255, 50)
COLOR_EXP_BAR_BG   = (40, 40, 40)
COLOR_EXP_BAR_FG   = (255, 200, 0)
COLOR_ENEMY_SHOOTER = (255, 100, 200)
