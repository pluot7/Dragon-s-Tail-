# -*- coding: utf-8 -*-
"""
Dragon's Tail - 怪物/玩家绘制模块
使用贴图替代几何图形绘制
"""
import math
import time
import arcade
from utils import config as C

# ============================================================
# 贴图缓存 - 只加载一次
# ============================================================
_textures = {}

def _get_tex(name):
    """懒加载贴图，缓存避免重复加载"""
    if name not in _textures:
        try:
            _textures[name] = arcade.load_texture(C.get_asset_path(f"assets/enemies/{name}.png"))
        except Exception:
            _textures[name] = None
    return _textures[name]


def _draw_tex(name, x, y, radius, angle=0.0, alpha=255):
    """通用贴图绘制：按 radius 自动缩放贴图到合适大小"""
    tex = _get_tex(name)
    if tex is None:
        # 兜底：画个纯色圆
        arcade.draw_circle_filled(x, y, int(radius), (255, 0, 255))
        return
    scale = (radius * 2) / max(tex.width, tex.height)
    w = tex.width * scale
    h = tex.height * scale
    rect = arcade.rect.XYWH(x, y, w, h)
    arcade.draw_texture_rect(tex, rect, angle=angle, alpha=alpha)


# ============================================================
# 近战敌人
# ============================================================

def draw_normal_enemy(x, y, radius, color):
    """普通怪"""
    _draw_tex("normal", x, y, radius)


def draw_fast_enemy(x, y, radius, color):
    """高速怪"""
    _draw_tex("fast", x, y, radius)


def draw_tank_enemy(x, y, radius, color):
    """坦克怪"""
    _draw_tex("tank", x, y, radius)


def draw_heavy_hitter_enemy(x, y, radius, color):
    """重击怪（预留，当前用 tank 贴图）"""
    _draw_tex("heavy", x, y, radius)


# ============================================================
# 远程敌人
# ============================================================

def draw_shooter_enemy(x, y, radius, color):
    """射手"""
    _draw_tex("shooter", x, y, radius)


def draw_spread_shooter_enemy(x, y, radius, color):
    """散射射手"""
    _draw_tex("spread", x, y, radius)


def draw_rapid_fire_enemy(x, y, radius, color):
    """速射"""
    _draw_tex("rapid", x, y, radius)


def draw_burst_shooter_enemy(x, y, radius, color):
    """连射"""
    _draw_tex("burst", x, y, radius)


def draw_ranged_enemy(x, y, radius, color):
    """追踪射手"""
    _draw_tex("ranged", x, y, radius)


# ============================================================
# 特殊敌人
# ============================================================

def draw_swarm_enemy(x, y, radius, color):
    """虫群"""
    _draw_tex("swarm", x, y, radius)


def draw_shield_enemy(x, y, radius, color, shield_ratio=1.0):
    """护盾怪 - 贴图本体 + 外圈护盾光环（颜色随护盾血量由绿→红）"""
    _draw_tex("shield", x, y, radius)
    if shield_ratio > 0:
        alpha = int(220 * shield_ratio + 30)
        # 颜色从青色(满)→红色(破)渐变
        r = int(80 + (255 - 80) * (1 - shield_ratio))
        g = int(220 * shield_ratio)
        b = int(200 + 55 * (1 - shield_ratio))
        # 外圈粗亮光环
        outer_r = int(radius * 1.7)
        arcade.draw_circle_outline(x, y, outer_r, (r, g, b, alpha), 4)
        # 内层光晕（更亮）
        arcade.draw_circle_filled(x, y, outer_r, (r, g, b, int(60 * shield_ratio)))
        # 最外层微光
        arcade.draw_circle_outline(x, y, outer_r + 6, (r, g, b, int(60 * shield_ratio)), 2)


def draw_healer_enemy(x, y, radius, color):
    """治疗师 - 绿色脉冲光效"""
    _draw_tex("healer", x, y, radius)
    # 持续绿色脉冲光环
    pulse = abs(math.sin(time.time() * 3)) * 0.3 + 0.3
    arcade.draw_circle_outline(x, y, int(radius * 1.8),
                               (50, 255, 100, int(200 * pulse)), 3)
    arcade.draw_circle_filled(x, y, int(radius * 1.8),
                              (50, 255, 100, int(30 * pulse)))


def draw_teleport_enemy(x, y, radius, color, teleport_ready=False):
    """传送刺客 - 蓄力时紫红脉冲，冲刺时拖尾效果"""
    _draw_tex("teleport", x, y, radius)
    if teleport_ready:
        # 蓄力脉冲：高强度闪烁
        pulse = abs(math.sin(time.time() * 8)) * 0.5 + 0.3
        arcade.draw_circle_outline(x, y, int(radius * 2.0),
                                   (220, 80, 255, int(255 * pulse)), 4)
        arcade.draw_circle_filled(x, y, int(radius * 2.0),
                                  (220, 80, 255, int(50 * pulse)))


def draw_nova_enemy(x, y, radius, color):
    """星爆怪 - 紫色脉冲光环"""
    _draw_tex("nova", x, y, radius)
    pulse = abs(math.sin(time.time() * 3)) * 0.5 + 0.3
    arcade.draw_circle_outline(x, y, int(radius * 1.6),
                               (180, 60, 255, int(220 * pulse)), 3)
    arcade.draw_circle_outline(x, y, int(radius * 2.2),
                               (180, 60, 255, int(120 * pulse)), 2)


def draw_aura_beacon_enemy(x, y, radius, color, warning=False, active=False):
    """激光信标"""
    _draw_tex("aura", x, y, radius)
    if warning:
        # 红色预警闪烁 - 大范围醒目
        pulse = abs(math.sin(time.time() * 10)) * 0.5 + 0.4
        arcade.draw_circle_filled(x, y, int(radius * 3.0),
                                  (255, 0, 0, int(100 * pulse)))
        arcade.draw_circle_outline(x, y, int(radius * 3.0),
                                   (255, 50, 0, int(255 * pulse)), 5)
        arcade.draw_circle_outline(x, y, int(radius * 2.0),
                                   (255, 100, 0, int(200 * pulse)), 3)
    if active:
        # 激光激活时 - 红色核心爆发
        glow = int(200 + abs(math.sin(time.time() * 6)) * 55)
        arcade.draw_circle_filled(x, y, int(radius * 2.0), (255, 30, 30, glow))
        arcade.draw_circle_outline(x, y, int(radius * 2.5),
                                   (255, 100, 50, int(150 + abs(math.sin(time.time() * 6)) * 50)), 4)


def draw_bomber_enemy(x, y, radius, color):
    """自爆怪"""
    _draw_tex("bomber", x, y, radius)


# ============================================================
# Boss
# ============================================================

def draw_boss(x, y, radius, color, boss_type='berserker'):
    """Boss绘制 - 根据 boss_type 选择贴图"""
    boss_map = {
        'void_shooter': 'boss_void',
        'iron_beast':   'boss_iron',
        'dragon_soul':  'boss_dragon',
        'shield':       'boss_shield',
    }
    tex_name = boss_map.get(boss_type, 'boss_void')
    _draw_tex(tex_name, x, y, radius)


def draw_minion_boss(x, y, radius, color):
    """分身Boss"""
    _draw_tex("minion", x, y, radius)
    # 能量环（保留代码绘制，贴图不含动态效果）
    arcade.draw_circle_outline(x, y, int(radius * 1.3), (100, 150, 255), 2)


# ============================================================
# 玩家
# ============================================================

def draw_player(x, y, radius, facing_angle=0, shield_active=False, alpha=1.0):
    """玩家绘制 - 支持朝向、护盾、透明度"""
    _draw_tex("player", x, y, radius,
              angle=math.degrees(facing_angle),
              alpha=int(255 * alpha))
    # 护盾效果（保留代码绘制）
    if shield_active:
        a = int(255 * alpha)
        arcade.draw_circle_outline(x, y, int(radius * 1.5),
                                   (0, 255, 255, a), 3)
