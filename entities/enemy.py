# -*- coding: utf-8 -*-
import math
import time
import random
import arcade
import sys
sys.path.insert(0, r'E:\Project-Collection\Dragons-Tail')
from utils import config as C
from entities import enemy_draw as ED


# ============================================================
# FACTORY FUNCTIONS (for spawner compatibility)
# ============================================================
def create_enemy(x, y, level, enemy_type='normal'):
    et = enemy_type.lower()
    if et in ('normal', 'standard'): return NormalEnemy(x, y, level)
    if et in ('fast', 'chaser'): return FastEnemy(x, y, level)
    if et in ('tank', 'brute'): return TankEnemy(x, y, level)
    if et in ('shooter', 'ranged'): return ShooterEnemy(x, y, level)
    if et in ('swarm', 'small'): return SwarmEnemy(x, y, level)
    if et == 'ranged_pro': return RangedEnemy(x, y, level)
    if et == 'shield': return ShieldEnemy(x, y, level)
    if et == 'healer': return HealerEnemy(x, y, level)
    if et == 'teleport': return TeleportEnemy(x, y, level)
    return NormalEnemy(x, y, level)


def create_boss(level, x, y):
    """Boss生成映射
    Boss 1（第5关）：VoidShooterBoss  - 三种射击模式循环
    Boss 2（第10关）：IronBeastBoss    - 近战重型
    Boss 3（第15关）：DragonSoulBoss   - 扇形激光+追踪激光+回血
    Boss 4（第20关）：ShieldBoss       - 护盾+冲刺
    """
    if level == 5:  return VoidShooterBoss(level, x, y)
    if level == 10: return IronBeastBoss(level, x, y)
    if level == 15: return DragonSoulBoss(level, x, y)
    if level == 20: return ShieldBoss(level, x, y)
    return VoidShooterBoss(level, x, y)


# ============================================================
# 数值成长工具函数
# 使用指数曲线（level^1.5）替代线性增长
# ============================================================

def _e(base: float, level: int, coeff: float) -> float:
    """指数成长：base + level^1.5 * coeff"""
    return base + (level ** 1.5) * coeff

def _e_hp(base: float, level: int, coeff: float) -> int:
    """HP取整"""
    return int(round(_e(base, level, coeff)))

def _shoot_rate_at(level: int, base_rate: float) -> float:
    """射击间隔随关卡缩短"""
    return base_rate * max(0.5, 1.0 - level * 0.025)


# ============================================================
# BASE CLASS
# ============================================================
class EnemyBase(arcade.SpriteCircle):
    def __init__(self, x, y, level, radius, color, hp, damage, speed):
        super().__init__(radius, color)
        self._radius = radius
        self.center_x = x
        self.center_y = y
        self._dead = False
        self.level = level
        self.hp = hp
        self.max_hp = hp
        self.damage = damage
        self.speed = speed
        self._invincible = 0.0

    def take_damage(self, dmg, crit=False):
        if self._invincible > 0:
            return False
        self.hp -= dmg
        self._invincible = 0.05
        if self.hp <= 0:
            self._dead = True
        return self.hp <= 0

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def update_attributes(self, dt, px, py):
        # Boss: 血量越低攻速越快
        if getattr(self, '_boss', False) and not getattr(self, '_dead', False) and self.max_hp > 0:
            ratio = self.hp / self.max_hp
            self._attack_speed_mult = 1.0 + max(0, (0.5 - ratio)) * 1.0

        if self._invincible > 0:
            self._invincible -= dt

    def move_toward(self, tx, ty, speed_mult=1.0):
        dx = tx - self.center_x
        dy = ty - self.center_y
        d = math.sqrt(dx*dx + dy*dy)
        if d < 1:
            return
        self.center_x += (dx / d) * self.speed * speed_mult
        self.center_y += (dy / d) * self.speed * speed_mult

    def draw_health_bar(self):
        ratio = max(0.0, self.hp / max(1, self.max_hp))
        w = int(self._radius * 2.5)
        x = self.center_x
        y = self.center_y + self._radius + 10
        arcade.draw_lrbt_rectangle_filled(x, x + w, y, y + 4, (80, 80, 80))
        arcade.draw_lrbt_rectangle_filled(x, x + int(w * ratio), y, y + 4, (50, 255, 50))


# ============================================================
# NORMAL ENEMIES
# ============================================================
class NormalEnemy(EnemyBase):
    """普通敌人 - 线性成长: hp=25+level*5, dmg=3+level*0.5"""
    def __init__(self, x, y, level):
        hp = 25 + level * 5
        dmg = 3 + level * 0.5
        super().__init__(x, y, level, 29, (200, 60, 60), hp, round(dmg, 1), 1.5)

    def draw(self, player_x=None, player_y=None):
        ED.draw_normal_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class FastEnemy(EnemyBase):
    """高速敌人 - hp=15+level*3, dmg=2+level*0.4"""
    def __init__(self, x, y, level):
        hp = 15 + level * 3
        dmg = 2 + level * 0.4
        super().__init__(x, y, level, 25, (255, 180, 50), hp, round(dmg, 1), 2.5)

    def draw(self, player_x=None, player_y=None):
        ED.draw_fast_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class TankEnemy(EnemyBase):
    """坦克 - hp=60+level*10, dmg=5+level*1.0"""
    def __init__(self, x, y, level):
        hp = 60 + level * 10
        dmg = 5 + level * 1.0
        super().__init__(x, y, level, 37, (100, 100, 200), hp, round(dmg, 1), 1.2)

    def draw(self, player_x=None, player_y=None):
        ED.draw_tank_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()


class HeavyHitterEnemy(EnemyBase):
    """重击 - hp=80+level*12, dmg=10+level*1.5"""
    def __init__(self, x, y, level):
        hp = 80 + level * 12
        dmg = 10 + level * 1.5
        super().__init__(x, y, level, 40, (150, 50, 150), hp, round(dmg, 1), 0.6)

    def draw(self, player_x=None, player_y=None):
        ED.draw_heavy_hitter_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class ShooterEnemy(EnemyBase):
    def __init__(self, x, y, level):
        hp = 12 + level * 3
        dmg = 1 + level * 0.3
        super().__init__(x, y, level, 28, (255, 100, 200), hp, round(dmg, 1), 1.2)
        self._shoot_cd = 0.0
        self._shoot_rate = _shoot_rate_at(level, 2.0)

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        self._shoot_cd = max(0, self._shoot_cd - dt)

    def can_shoot(self):
        if self._shoot_cd <= 0:
            self._shoot_cd = self._shoot_rate
            return True
        return False

    def update_shooting(self, dt, px, py):
        if self.can_shoot():
            dx = px - self.center_x
            dy = py - self.center_y
            dist = math.sqrt(dx*dx + dy*dy) or 1
            vx = (dx / dist) * 5.0
            vy = (dy / dist) * 5.0
            return [{'x': self.center_x, 'y': self.center_y,
                     'vx': vx, 'vy': vy,
                     'damage': self.damage, 'radius': 6}]
        return []


    def draw(self, player_x=None, player_y=None):
        ED.draw_shooter_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class SwarmEnemy(EnemyBase):
    """毒虫 - 低血量高速度，攻击后附加3秒中毒dot，每次5只一起出"""
    def __init__(self, x, y, level):
        hp = 10 + level * 3
        dmg = 2 + level * 0.3
        super().__init__(x, y, level, 23, (255, 140, 50), hp, round(dmg, 1), 2.5)
        self._poison_duration = 3.0
        self._poison_damage = round(1 + level * 0.3, 1)

    def draw(self, player_x=None, player_y=None):
        ED.draw_swarm_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class RangedEnemy(EnemyBase):
    def __init__(self, x, y, level):
        hp = 15 + level * 4
        dmg = 4 + level * 0.8
        super().__init__(x, y, level, 27, (255, 80, 80), hp, round(dmg, 1), 0.6)
        self._shoot_cd = 0.0
        self._shoot_rate = _shoot_rate_at(level, 2.5)

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        self._shoot_cd = max(0, self._shoot_cd - dt)

    def can_shoot(self):
        if self._shoot_cd <= 0:
            self._shoot_cd = self._shoot_rate
            return True
        return False

    def update_shooting(self, dt, px, py):
        if self.can_shoot():
            dx = px - self.center_x
            dy = py - self.center_y
            dist = math.sqrt(dx*dx + dy*dy) or 1
            vx = (dx / dist) * 6.0
            vy = (dy / dist) * 6.0
            return [{'x': self.center_x, 'y': self.center_y,
                     'vx': vx, 'vy': vy,
                     'damage': self.damage, 'radius': 8, 'homing': 0.5}]
        return []


    def draw(self, player_x=None, player_y=None):
        ED.draw_ranged_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class ShieldEnemy(EnemyBase):
    """护盾怪 - 300px范围内替友军挡伤害，护盾破后2秒刷新"""
    def __init__(self, x, y, level):
        hp = 30 + level * 5
        dmg = 3 + level * 0.5
        super().__init__(x, y, level, 33, (80, 200, 255), hp, round(dmg, 1), 1.0)
        self._shield_max = 20 + level * 5
        self._shield = self._shield_max
        self._shield_regen_cd = 0.0
        self._shield_regen_delay = 2.0
        self._shield_range = 450

    def take_damage(self, dmg, crit=False):
        if self._shield > 0:
            self._shield = max(0, self._shield - dmg)
            if self._shield <= 0:
                self._shield_regen_cd = self._shield_regen_delay
            return False
        return super().take_damage(dmg, crit)

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        if self._shield <= 0 and self._shield_regen_cd > 0:
            self._shield_regen_cd = max(0, self._shield_regen_cd - dt)
            if self._shield_regen_cd <= 0:
                self._shield = self._shield_max

    def take_damage_to_ally(self, ally_enemy, incoming_dmg):
        """300px范围内替友军挡伤害"""
        if self._shield <= 0 or self._dead or getattr(self, 'remove', False):
            return incoming_dmg
        dx = ally_enemy.center_x - self.center_x
        dy = ally_enemy.center_y - self.center_y
        if dx*dx + dy*dy > self._shield_range * self._shield_range:
            return incoming_dmg
        absorbed = min(self._shield, incoming_dmg)
        self._shield -= absorbed
        if self._shield <= 0:
            self._shield_regen_cd = self._shield_regen_delay
        return incoming_dmg - absorbed

    def draw(self, player_x=None, player_y=None):
        shield_ratio = self._shield / max(1, self._shield_max)
        ED.draw_shield_enemy(self.center_x, self.center_y, self._radius, self._color, shield_ratio)
        if shield_ratio > 0:
            arcade.draw_circle_outline(self.center_x, self.center_y, self._shield_range,
                                       (80, 200, 255, 120), 2)
        self.draw_health_bar()
class HealerEnemy(EnemyBase):
    """治疗怪 - 150px范围每0.5秒给友军回10%血量"""
    def __init__(self, x, y, level):
        hp = 25 + level * 5
        super().__init__(x, y, level, 31, (50, 255, 150), hp, 0, 0.8)  # 无碰撞伤害
        self._heal_cd = 0.0
        self._heal_rate = 0.5
        self._heal_range = 225
        self._heal_pct = 0.1

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        self._heal_cd = max(0, self._heal_cd - dt)

    def do_heal(self, allies):
        """给150px范围内友军回10%最大血量"""
        if self._heal_cd > 0:
            return []
        self._heal_cd = self._heal_rate
        healed = []
        for a in allies:
            if a is self or getattr(a, '_dead', False) or getattr(a, 'remove', False):
                continue
            dx = a.center_x - self.center_x
            dy = a.center_y - self.center_y
            if dx*dx + dy*dy < self._heal_range * self._heal_range:
                max_hp = getattr(a, 'max_hp', a.hp) or a.hp
                heal_amt = max(1, int(max_hp * self._heal_pct))
                a.hp = min(max_hp, a.hp + heal_amt)
                healed.append((a.center_x, a.center_y))
        return healed

    def draw(self, player_x=None, player_y=None):
        ED.draw_healer_enemy(self.center_x, self.center_y, self._radius, self._color)
        arcade.draw_circle_outline(self.center_x, self.center_y, self._heal_range,
                                   (50, 255, 150, 120), 2)
        self.draw_health_bar()
class TeleportEnemy(EnemyBase):
    """瞬移刺客 - 瞬移靠近玩家→蓄力1秒→冲刺150px攻击"""
    STATE_MOVING = 0
    STATE_CHARGING = 1
    STATE_DASHING = 2

    def __init__(self, x, y, level):
        hp = 15 + level * 3
        dmg = 4 + level * 1.0
        super().__init__(x, y, level, 29, (180, 100, 255), hp, round(dmg, 1), 1.5)
        self._tp_cd = 3.0
        self._tp_state = TeleportEnemy.STATE_MOVING
        self._charge_timer = 0.0
        self._charge_duration = 1.0
        self._dash_speed = 600.0
        self._dash_remain = 150.0
        self._dash_dir_x = 0.0
        self._dash_dir_y = 0.0

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        if self._tp_state == TeleportEnemy.STATE_CHARGING:
            self._charge_timer -= dt
            if self._charge_timer <= 0:
                # 蓄力完成，开始冲刺
                self._tp_state = TeleportEnemy.STATE_DASHING
                return
        elif self._tp_state == TeleportEnemy.STATE_DASHING:
            if self._dash_remain > 0:
                step = self._dash_speed * dt
                if step > self._dash_remain:
                    step = self._dash_remain
                self.center_x += self._dash_dir_x * step
                self.center_y += self._dash_dir_y * step
                self._dash_remain -= step
                # 限制在屏幕内
                self.center_x = max(20, min(C.WINDOW_WIDTH - 20, self.center_x))
                self.center_y = max(20, min(C.WINDOW_HEIGHT - 20, self.center_y))
            if self._dash_remain <= 0:
                # 冲刺结束，回到移动状态
                self._tp_state = TeleportEnemy.STATE_MOVING
                self._tp_cd = random.uniform(2.5, 4.0)
                return
        # 移动状态 & 检查是否可以瞬移
        self._tp_cd = max(0, self._tp_cd - dt)
        if self._tp_state == TeleportEnemy.STATE_MOVING and self._tp_cd <= 0:
            # 瞬移到玩家附近（不碰到玩家，保留~50px间距）
            angle = random.uniform(0, 6.28)
            dist = random.uniform(80, 150)
            tx = px + math.cos(angle) * dist
            ty = py + math.sin(angle) * dist
            self.center_x = max(30, min(C.WINDOW_WIDTH - 30, tx))
            self.center_y = max(30, min(C.WINDOW_HEIGHT - 30, ty))
            # 进入蓄力状态
            self._tp_state = TeleportEnemy.STATE_CHARGING
            self._charge_timer = self._charge_duration
            # 计算冲刺方向（朝玩家方向）
            dx = px - self.center_x
            dy = py - self.center_y
            d = math.sqrt(dx*dx + dy*dy)
            if d > 1:
                self._dash_dir_x = dx / d
                self._dash_dir_y = dy / d
            self._dash_remain = 150.0

    def do_dash_damage(self, px, py):
        """冲刺中检测是否撞到玩家"""
        if self._tp_state == TeleportEnemy.STATE_DASHING:
            dx = px - self.center_x
            dy = py - self.center_y
            if dx*dx + dy*dy < 60 * 60:
                return self.damage
        return 0

    def draw(self, player_x=None, player_y=None):
        if self._tp_state == TeleportEnemy.STATE_CHARGING:
            # 蓄力中显示脉冲特效
            pulse = abs(math.sin(time.time() * 8)) * 0.5 + 0.3
            arcade.draw_circle_outline(self.center_x, self.center_y,
                                       int(self._radius * (1.2 + pulse * 0.5)),
                                       (255, 50, 50, int(200 * pulse)), 3)
        ED.draw_teleport_enemy(self.center_x, self.center_y, self._radius, self._color,
                               self._tp_state == TeleportEnemy.STATE_CHARGING)
        self.draw_health_bar()
class SpreadShooterEnemy(EnemyBase):
    """散射射击敌怪：一次发射5发子弹呈扇形"""
    def __init__(self, x, y, level):
        hp = 20 + level * 5
        dmg = 2 + level * 0.4
        super().__init__(x, y, level, 29, (255, 80, 180), hp, round(dmg, 1), 1.0)
        self._shoot_cd = 0.0
        self._shoot_rate = _shoot_rate_at(level, 2.2)

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        self._shoot_cd = max(0, self._shoot_cd - dt)

    def can_shoot(self):
        if self._shoot_cd <= 0:
            self._shoot_cd = self._shoot_rate
            return True
        return False

    def update_shooting(self, dt, px, py):
        if self.can_shoot():
            dx = px - self.center_x
            dy = py - self.center_y
            base_angle = math.atan2(dy, dx)
            results = []
            for i in range(5):
                angle = base_angle + (i - 2) * 0.25
                vx = math.cos(angle) * 4.5
                vy = math.sin(angle) * 4.5
                results.append({'x': self.center_x, 'y': self.center_y,
                               'vx': vx, 'vy': vy,
                               'damage': self.damage * 0.6, 'radius': 5})
            return results
        return []


    def draw(self, player_x=None, player_y=None):
        ED.draw_spread_shooter_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class RapidFireEnemy(EnemyBase):
    """速射敌怪：高射速，低单发伤害"""
    def __init__(self, x, y, level):
        hp = 12 + level * 3
        dmg = 1 + level * 0.3
        super().__init__(x, y, level, 26, (255, 200, 0), hp, round(dmg, 1), 1.3)
        self._shoot_cd = 0.0
        self._shoot_rate = _shoot_rate_at(level, 0.4)

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        self._shoot_cd = max(0, self._shoot_cd - dt)

    def can_shoot(self):
        if self._shoot_cd <= 0:
            self._shoot_cd = self._shoot_rate
            return True
        return False

    def update_shooting(self, dt, px, py):
        if self.can_shoot():
            dx = px - self.center_x
            dy = py - self.center_y
            dist = math.sqrt(dx*dx + dy*dy) or 1
            vx = (dx / dist) * 7.0
            vy = (dy / dist) * 7.0
            return [{'x': self.center_x, 'y': self.center_y,
                     'vx': vx, 'vy': vy,
                     'damage': self.damage * 0.5, 'radius': 4}]
        return []


    def draw(self, player_x=None, player_y=None):
        ED.draw_rapid_fire_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class BurstShooterEnemy(EnemyBase):
    """连发射击敌怪：一次3发短间距连射"""
    def __init__(self, x, y, level):
        hp = 25 + level * 5
        dmg = 3 + level * 0.8
        super().__init__(x, y, level, 28, (200, 100, 255), hp, round(dmg, 1), 0.9)
        self._shoot_cd = 0.0
        self._shoot_rate = _shoot_rate_at(level, 2.0)
        self._burst_count = 0

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        self._shoot_cd = max(0, self._shoot_cd - dt)

    def can_shoot(self):
        if self._shoot_cd <= 0:
            self._shoot_cd = self._shoot_rate
            return True
        return False

    def update_shooting(self, dt, px, py):
        results = []
        if self.can_shoot():
            dx = px - self.center_x
            dy = py - self.center_y
            dist = math.sqrt(dx*dx + dy*dy) or 1
            for i in range(3):
                angle = math.atan2(dy, dx)
                vx = math.cos(angle) * 6.0
                vy = math.sin(angle) * 6.0
                results.append({'x': self.center_x + math.cos(angle) * i * 8,
                               'y': self.center_y + math.sin(angle) * i * 8,
                               'vx': vx, 'vy': vy,
                               'damage': self.damage * 0.7, 'radius': 6})
            return results
        return []


    def draw(self, player_x=None, player_y=None):
        ED.draw_burst_shooter_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class NovaEnemy(EnemyBase):
    """自爆脉冲怪 - 每1.5秒一次200px范围脉冲"""
    def __init__(self, x, y, level):
        hp = 30 + level * 6
        dmg = 3 + level * 1.0
        super().__init__(x, y, level, 31, (180, 80, 255), hp, round(dmg, 1), 0.6)
        self._pulse_cd = 0.0
        self._pulse_rate = 1.5
        self._pulse_radius = 200

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        self._pulse_cd = max(0, self._pulse_cd - dt)

    def do_pulse_damage(self, px, py):
        """返回对玩家的伤害，0表示不在范围内"""
        if self._pulse_cd <= 0:
            self._pulse_cd = self._pulse_rate
            dx = px - self.center_x
            dy = py - self.center_y
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < 200:
                return self.damage
        return 0

    def draw(self, player_x=None, player_y=None):
        # 显示爆炸范围
        pulse = 1.0
        if self._pulse_cd > 0:
            pulse = self._pulse_cd / self._pulse_rate
            arcade.draw_circle_outline(self.center_x, self.center_y, 200,
                                       (180, 80, 255, int(60 * (1 - pulse))), 2)
        ED.draw_nova_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()
class AuraBeaconEnemy(EnemyBase):
    """激光信标怪 - 蓄力1秒(红闪预警)→发射持续1秒的激光，期间不移动"""
    STATE_IDLE = 0
    STATE_CHARGING = 1
    STATE_LASER = 2

    def __init__(self, x, y, level):
        hp = 25 + level * 5
        dmg = 4 + level * 1.0
        super().__init__(x, y, level, 30, (100, 180, 255), hp, round(dmg, 1), 0.6)
        self._laser_state = AuraBeaconEnemy.STATE_IDLE
        self._charge_timer = 0.0
        self._charge_duration = 1.0
        self._laser_timer = 0.0
        self._laser_duration = 1.0
        self._laser_cd = 3.0

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        if self._laser_state == AuraBeaconEnemy.STATE_CHARGING:
            self._charge_timer -= dt
            if self._charge_timer <= 0:
                self._laser_state = AuraBeaconEnemy.STATE_LASER
                self._laser_timer = self._laser_duration
        elif self._laser_state == AuraBeaconEnemy.STATE_LASER:
            self._laser_timer -= dt
            if self._laser_timer <= 0:
                self._laser_state = AuraBeaconEnemy.STATE_IDLE
        else:
            self._laser_cd = max(0, self._laser_cd - dt)
            if self._laser_cd <= 0:
                self._laser_state = AuraBeaconEnemy.STATE_CHARGING
                self._charge_timer = self._charge_duration

    def do_laser_damage(self, px, py):
        """激光状态下对玩家造成伤害"""
        if self._laser_state == AuraBeaconEnemy.STATE_LASER:
            # 激光是范围伤害，检查玩家是否在附近
            dx = px - self.center_x
            dy = py - self.center_y
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < 200:
                return self.damage
        return 0

    def draw(self, player_x=None, player_y=None):
        if self._laser_state == AuraBeaconEnemy.STATE_CHARGING:
            # 红色预警闪烁
            pulse = abs(math.sin(time.time() * 10)) * 0.5 + 0.3
            arcade.draw_circle_filled(self.center_x, self.center_y, 200,
                                      (255, 0, 0, int(80 * pulse)))
            arcade.draw_circle_outline(self.center_x, self.center_y, 200,
                                       (255, 0, 0, int(200 * pulse)), 3)
        elif self._laser_state == AuraBeaconEnemy.STATE_LASER:
            # 激光射线（如果提供玩家位置则画线）
            pass  # 视觉由 ED.draw_aura_beacon_enemy 的 active 参数处理
        ED.draw_aura_beacon_enemy(self.center_x, self.center_y, self._radius, self._color,
                                  self._laser_state == AuraBeaconEnemy.STATE_CHARGING,
                                  self._laser_state == AuraBeaconEnemy.STATE_LASER)
        self.draw_health_bar()
class BomberEnemy(EnemyBase):
    """自爆敌怪 - 追踪玩家，接近后自爆造成范围伤害"""
    def __init__(self, x, y, level):
        super().__init__(x, y, level, 28, (255, 60, 60), 25 + level * 8, 0, 2.5)
        self._exploded = False
        self._explosion_timer = 0.0
        self._explosion_radius = 0
        self._speed = 2.5 + level * 0.1
        self._boom_damage = 15 + level * 4
        self._player_near = False

    def take_damage(self, dmg, crit=False):
        if self._exploded:
            return False
        return super().take_damage(dmg, crit)

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        if self._exploded:
            self._explosion_timer += dt

    def do_explosion_check(self, px, py, speed_mult=1.0):
        """追踪并检测爆炸"""
        if self._exploded:
            return 0
        dx = px - self.center_x
        dy = py - self.center_y
        dist = math.sqrt(dx*dx + dy*dy)
        if dist < 1: dist = 1
        self.center_x += (dx / dist) * self._speed * speed_mult
        self.center_y += (dy / dist) * self._speed * speed_mult
        new_dist = math.sqrt((px-self.center_x)**2 + (py-self.center_y)**2)
        if new_dist < 30:
            self._exploded = True
            self._explosion_timer = 0.0
            self._explosion_radius = 1
            return self._boom_damage
        return 0

    def is_exploded_done(self):
        return self._exploded and self._explosion_timer > 0.4


    def draw(self, player_x=None, player_y=None):
        ED.draw_bomber_enemy(self.center_x, self.center_y, self._radius, self._color)
        self.draw_health_bar()


# ============================================================
# BOSS BASE CLASS
# ============================================================
class BossBase(EnemyBase):
    """Boss基类，比普通怪物更大更强"""
    def __init__(self, x, y, level, radius, color, hp, damage, speed):
        super().__init__(x, y, level, radius, color, hp, damage, speed)
        self._boss = True

    def update_boss(self, dt, px, py):
        """Boss特殊攻击逻辑，子类重写"""
        return []


# ============================================================
# BOSS TYPES
# ============================================================
class Boss(BossBase):
    """Boss空类别名，用于isinstance检查"""
    pass


class VoidShooterBoss(BossBase):
    """
    Boss 1（第5关出现）
    三种射击模式循环：
    1. 并排5法（横向5颗子弹 × 3轮，间隔0.5秒）
    2. 360度环形（8颗子弹 × 3轮，间隔0.5秒）
    3. 60度扇形（6颗子弹 × 3轮，间隔0.5秒）
    每轮攻击模式结束后有1.5秒间隔，再切换下一模式
    """

    def __init__(self, level, x, y):
        hp = _e_hp(400, level, 25)
        dmg = _e(8, level, 2)
        super().__init__(x, y, level, 47, (100, 50, 200), hp, round(dmg, 1), 1.5)
        # 模式状态机：0=模式1(并排), 1=模式2(环形), 2=模式3(扇形)
        self._attack_mode = 0
        self._round_timer = 0.0     # 每轮射击间隔计时（0.5秒）
        self._round_count = 0       # 当前模式已发射轮数（每模式共3轮）
        self._interval_timer = 0.0   # 模式间间隔计时（1.5秒）
        self._in_interval = False   # 是否处于模式间隔期
        self._can_shoot = False      # 本帧是否可以发射

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)

        if self._in_interval:
            # 模式间隔期：1.5秒后切换下一模式
            self._interval_timer += dt
            if self._interval_timer >= 1.5 / max(0.5, self._attack_speed_mult):
                self._interval_timer = 0.0
                self._in_interval = False
                self._round_count = 0
                self._round_timer = 0.0
                self._can_shoot = True  # 刚切换，立即可发射
        else:
            # 攻击中
            self._round_timer += dt
            if self._round_timer >= 0.5:
                self._round_timer = 0.0
                self._round_count += 1
                self._can_shoot = True
                if self._round_count >= 3:
                    # 本模式3轮打完，进入间隔期，切换下一模式
                    self._in_interval = True
                    self._interval_timer = 0.0
                    self._can_shoot = False
                    self._attack_mode = (self._attack_mode + 1) % 3

    def update_shooting(self, dt, px, py):
        results = []
        if not self._can_shoot:
            return results
        self._can_shoot = False  # 每帧只发射一次

        if self._attack_mode == 0:
            results = self._mode_spread_row(px, py)
        elif self._attack_mode == 1:
            results = self._mode_ring()
        else:
            results = self._mode_fan(px, py)
        return results

    def _mode_spread_row(self, px, py):
        """模式1：并排5法，朝玩家方向水平排列5颗子弹"""
        base_angle = math.atan2(py - self.center_y, px - self.center_x)
        bullets = []
        for i in range(5):
            offset = (i - 2) * 0.25  # 间距0.25弧度
            angle = base_angle + offset
            speed = 4.0 + self.level * 0.1
            bullets.append({
                'x': self.center_x,
                'y': self.center_y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'damage': self.damage * 0.4,
                'radius': 8
            })
        return bullets

    def _mode_ring(self):
        """模式2：360度环形，8方向均匀发射"""
        bullets = []
        for i in range(8):
            angle = i * (math.pi / 4)
            speed = 3.5 + self.level * 0.1
            bullets.append({
                'x': self.center_x,
                'y': self.center_y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'damage': self.damage * 0.4,
                'radius': 8
            })
        return bullets

    def _mode_fan(self, px, py):
        """模式3：朝玩家方向60度扇形发射6颗"""
        base_angle = math.atan2(py - self.center_y, px - self.center_x)
        spread = math.pi / 3  # 60度
        bullets = []
        for i in range(6):
            angle = base_angle - spread / 2 + (spread / 5) * i
            speed = 4.5 + self.level * 0.1
            bullets.append({
                'x': self.center_x,
                'y': self.center_y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'damage': self.damage * 0.4,
                'radius': 8
            })
        return bullets

    def draw(self, player_x=None, player_y=None):
        ED.draw_boss(self.center_x, self.center_y, self._radius, self._color, 'void_shooter')
        self.draw_health_bar()


class IronBeastBoss(BossBase):
    """
    Boss 2（第10关出现）
    开局自带中等护盾。
    模式1：星爆（扩散光环），连续3轮，间隔0.5秒，然后1.5秒间隔。
    模式2：速度极快+每0.5秒生成一个分身，持续1.5秒（最多3个），然后1.5秒间隔回模式1。
    """

    def __init__(self, level, x, y):
        hp = _e_hp(600, level, 50)
        dmg = _e(15, level, 2.0)
        super().__init__(x, y, level, 60, (100, 100, 120), hp, round(dmg, 1), 0.8)
        # 护盾
        self._shield = _e_hp(200, level, 30)
        self._shield_max = self._shield
        self._shield_cd = 0.0
        # 攻击模式状态机
        self._attack_mode = 0        # 0=星爆, 1=瞬移+分身
        self._round_timer = 0.0
        self._round_count = 0
        self._interval_timer = 0.0
        self._in_interval = False
        self._can_shoot = False
        # 模式2专用：瞬移相关
        self._teleport_count = 0  # 已瞬移次数
        self._teleport_timer = 0.0  # 瞬移冷却
        self._teleport_positions = []  # 记录瞬移位置
        # 分身列表
        self._minions = []  # 存储分身实例
        # 基础速度
        self._base_speed = 0.8

    def take_damage(self, dmg, crit=False):
        """护盾优先吸收伤害"""
        if self._shield > 0:
            absorbed = min(self._shield, dmg)
            self._shield -= absorbed
            dmg -= absorbed
            if self._shield <= 0:
                self._shield_cd = 8.0
            if dmg <= 0:
                return False
        return super().take_damage(dmg, crit)

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)

        # 护盾冷却恢复
        if self._shield_cd > 0:
            self._shield_cd -= dt
            if self._shield_cd <= 0 and self._shield <= 0:
                self._shield = self._shield_max

        if self._in_interval:
            # 模式间隔：2秒后开始下一轮瞬移
            self._interval_timer += dt
            if self._interval_timer >= 2.0 / max(0.5, self._attack_speed_mult):
                self._interval_timer = 0.0
                self._in_interval = False
                self._round_count = 0
                self._round_timer = 0.0
                # 开始新一轮瞬移
                self._attack_mode = 1
                self._teleport_count = 0
                self._teleport_timer = 0.0
                self._teleport_positions = []
        else:
            # 模式0：星爆
            if self._attack_mode == 0:
                # 星爆模式逻辑在update_shooting中处理
                pass
            # 模式1：瞬移+分身
            elif self._attack_mode == 1:
                if self._teleport_count >= 3:
                    # 完成3次瞬移，进入间隔
                    self._in_interval = True
                    self._interval_timer = 0.0
                    self._attack_mode = 0  # 切换到星爆模式

    def update_boss(self, dt, px, py):
        """处理分身更新"""
        results = []
        # 更新分身
        for minion in self._minions:
            minion.update_attributes(dt, px, py)
            results.extend(minion.update_boss(dt, px, py))
        return results

    def update_shooting(self, dt, px, py):
        """IronBeastBoss星爆攻击"""
        results = []
        if self._attack_mode == 0:
            # 星爆模式：连续3轮星爆，间隔0.5秒
            self._round_timer += dt
            if self._round_timer >= 0.5:
                self._round_timer = 0.0
                self._round_count += 1
                if self._round_count <= 3:
                    # 8方向星爆
                    for i in range(8):
                        angle = i * math.pi / 4
                        results.append({
                            'nova': True,
                            'x': self.center_x,
                            'y': self.center_y,
                            'radius': 0.0,
                            'max_radius': 300.0,
                            'damage': self.damage * 0.4,
                            'hit_enemies': set(),
                            'timer': 0.3,
                        })
                else:
                    # 完成3轮星爆，进入间隔
                    self._in_interval = True
                    self._interval_timer = 0.0
                    self._round_count = 0
                    self._attack_mode = 1  # 切换到瞬移模式
        return results

    def update_minion_spawn(self, dt, px, py):
        """模式2：朝玩家方向突进3次，每次250像素，间隔0.6秒，每次留下分身"""
        if self._attack_mode != 1:
            return None
        if self._teleport_count >= 3:
            return None
        self._teleport_timer += dt
        if self._teleport_timer >= 1.25:
            self._teleport_timer = 0.0
            self._teleport_count += 1

            # 朝玩家方向突进250像素
            dx = px - self.center_x
            dy = py - self.center_y
            dist = math.sqrt(dx*dx + dy*dy)
            if dist > 0:
                new_x = self.center_x + dx/dist * 150
                new_y = self.center_y + dy/dist * 150
            else:
                new_x = self.center_x + 150
                new_y = self.center_y

            from utils import config as C
            new_x = max(50, min(C.WINDOW_WIDTH - 50, new_x))
            new_y = max(50, min(C.WINDOW_HEIGHT - 50, new_y))

            self.center_x = new_x
            self.center_y = new_y

            # 留下分身（继承40%属性）
            minion = MinionBoss(self.level, new_x, new_y, int(self.damage))
            self._minions.append(minion)
            return minion
        return None


    def draw(self, player_x=None, player_y=None):
        ED.draw_boss(self.center_x, self.center_y, self._radius, self._color, 'iron_beast')
        # 护盾光环
        if self._shield > 0:
            ratio = self._shield / max(1, self._shield_max)
            ED.draw_shield_enemy(self.center_x, self.center_y, int(self._radius * 1.4), (0, 180, 255), ratio)
        self.draw_health_bar()


class MinionBoss(BossBase):
    """
    IronBeastBoss的分身：不移动，2秒后爆炸，造成范围伤害，伤害=Boss的50%
    """

    def __init__(self, level, x, y, boss_damage):
        super().__init__(x, y, level, 40, (100, 150, 255), 50, 50, 0.0)  # 血量50，不移动，蓝色外观，移除无敌时间
        self._boss_damage = boss_damage
        self._explosion_timer = 3.0  # 3秒后爆炸
        self._exploded = False
        self._round_count = 0
        self._round_timer = 0.0
        self._can_shoot = False
        self._dead = False
        self._post_explosion_timer = 0.0  # 爆炸后等待移除的计时器
        self._invincible_timer = 0.0  # 无敌时间，防止连续重置

    def take_damage(self, dmg, crit=False):
        if self._exploded:
            return False
        # 如果处于无敌状态，不处理伤害
        if self._invincible_timer > 0:
            return False
        # 分身被攻击时重置爆炸计时器（给玩家更多时间），但防止无限重置
        if self._explosion_timer > 1.0:  # 只在爆炸前1秒内重置
            self._explosion_timer = 3.0
            self._can_shoot = False
            # 设置短暂无敌时间（0.5秒），防止连续重置
            self._invincible_timer = 0.5
        return super().take_damage(dmg, crit)  # 分身可以吃伤害

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)
        # 更新无敌时间
        if self._invincible_timer > 0:
            self._invincible_timer -= dt
        # 分身3秒后爆炸（只在未爆炸时更新计时器）
        if not self._exploded:
            self._explosion_timer -= dt
            if self._explosion_timer <= 0:
                self._can_shoot = True  # 触发爆炸

    def should_explode(self):
        """返回True表示这个分身应该消失"""
        return self._exploded or self._dead

    def update_boss(self, dt, px, py):
        """分身3秒后爆炸，造成范围伤害"""
        results = []
        if self._can_shoot:
            self._can_shoot = False
            # 3秒后爆炸，造成范围伤害
            dmg = self._boss_damage * 0.4  # 爆炸伤害为Boss的30%
            results.append({
                'nova': True,
                'x': self.center_x,
                'y': self.center_y,
                'radius': 0.0,
                'max_radius': 300.0,  # 爆炸范围
                'damage': dmg,
                'hit_enemies': set(),
                'timer': 0.3,
            })
            self._exploded = True
            self._post_explosion_timer = 0.0  # 重置爆炸后计时器
            # 不立即设置 _dead = True，让 nova 完全播放后再移除
        return results

    def update_shooting(self, dt, px, py):
        """分身不再发射任何攻击，只等待爆炸"""
        return []  # 返回空列表，不发射任何攻击

    def draw(self, player_x=None, player_y=None):
        ED.draw_boss(self.center_x, self.center_y, self._radius, self._color, 'iron_beast')
        self.draw_health_bar()

    def check_player_collision(self, player):
        """分身碰撞检测"""
        if self._exploded:
            return False
        return super().check_player_collision(player)





class ShieldBoss(BossBase):
    """
    Boss 4（第20关出现）
    拥有三种循环切换的攻击方式：
    1. 定点爆破：5次精准定位爆炸，每次1s预警，1s间隔
    2. 快速突进：锁定玩家位置，1s路径预警，然后突进
    3. 召唤小怪：召唤5只普通射击小怪
    """
    def __init__(self, level, x, y):
        hp = _e_hp(300, level, 40)
        dmg = _e(10, level, 1.5)
        super().__init__(x, y, level, 55, (0, 150, 255), hp, round(dmg, 1), 1.2)
        self._shield = _e_hp(150, level, 25)
        self._shield_max = self._shield
        self._shield_cd = 0.0

        # 攻击模式状态机
        self._attack_mode = 0  # 0=定点爆破, 1=快速突进, 2=召唤小怪
        self._mode_timer = 0.0
        self._mode_interval = 1.5  # 模式切换间隔
        self._attack_active = False
        self._attack_timer = 0.0

        # 定点爆破参数
        self._bomb_count = 0  # 已爆炸次数
        self._bomb_max = 5  # 总共5次
        self._bomb_interval = 1.0  # 每次间隔1s
        self._bomb_warning_timer = 0.0
        self._bomb_warning_duration = 1.0  # 预警1s
        self._bomb_target_x = 0.0  # 爆破目标位置
        self._bomb_target_y = 0.0
        self._bomb_ready = False  # 爆破是否准备好触发

        # 快速突进参数
        self._dash_target_x = 0.0
        self._dash_target_y = 0.0
        self._dash_locked = False  # 是否已锁定目标
        self._dash_warning_timer = 0.0
        self._dash_warning_duration = 1.0  # 预警1s
        self._dash_active = False  # 是否正在突进
        self._dash_speed = 800.0  # 突进速度
        self._dash_lock_angle = 0.0  # 锁定时的角度

        # 召唤小怪参数
        self._summon_done = False  # 本轮是否已召唤

        # 特效闪烁
        self._blink_timer = 0.0

        # 小怪列表（自己管理）
        self._minions = []

    def take_damage(self, dmg, crit=False):
        if self._shield > 0:
            absorbed = min(self._shield, dmg)
            self._shield -= absorbed
            dmg -= absorbed
            if self._shield <= 0:
                self._shield_cd = 8.0
            if dmg <= 0:
                return False
        return super().take_damage(dmg, crit)

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)

        # 护盾冷却恢复
        if self._shield_cd > 0:
            self._shield_cd = max(0, self._shield_cd - dt)
            if self._shield_cd <= 0:
                self._shield = self._shield_max

        # 闪烁计时
        self._blink_timer += dt

        # 更新小怪
        for m in self._minions[:]:
            m.update_attributes(dt, px, py)

        # 模式切换计时
        if not self._attack_active:
            self._mode_timer += dt
            if self._mode_timer >= self._mode_interval:
                self._mode_timer = 0.0
                self._attack_active = True
                self._attack_timer = 0.0
                self._attack_mode = (self._attack_mode + 1) % 3

                if self._attack_mode == 0:  # 定点爆破
                    self._bomb_count = 0
                    self._bomb_ready = False
                elif self._attack_mode == 1:  # 快速突进
                    self._dash_locked = False
                    self._dash_active = False
                elif self._attack_mode == 2:  # 召唤小怪
                    self._summon_done = False
        else:
            self._attack_timer += dt

            # 定点爆破模式
            if self._attack_mode == 0:
                self._bomb_interval += dt  # 累积时间

                # 检查是否需要触发新的爆破
                if self._bomb_count < self._bomb_max and self._bomb_interval >= 1.0:
                    self._bomb_interval = 0.0
                    self._bomb_count += 1
                    self._bomb_ready = True
                    self._bomb_warning_timer = 0.0
                    # 触发时立即锁定当前玩家位置，此炸弹不再跟随玩家移动
                    self._bomb_target_x = px
                    self._bomb_target_y = py
                    # 注意：每个炸弹在触发时都会锁定当时的玩家位置

                # 更新预警计时
                if self._bomb_ready:
                    self._bomb_warning_timer += dt

                # 检查是否结束
                if self._bomb_count >= self._bomb_max:
                    self._attack_active = False

            # 快速突进模式
            elif self._attack_mode == 1:
                if not self._dash_locked:
                    # 锁定玩家位置（预警开始时就锁定，确保预警和攻击方向一致）
                    self._dash_target_x = px
                    self._dash_target_y = py
                    self._dash_locked = True
                    self._dash_warning_timer = 0.0
                    self._dash_lock_angle = math.atan2(py - self.center_y, px - self.center_x)
                elif not self._dash_active:
                    # 预警阶段 - 使用已锁定的位置
                    self._dash_warning_timer += dt
                    if self._dash_warning_timer >= self._dash_warning_duration:
                        # 开始突进 - 使用已锁定的位置
                        self._dash_active = True
                elif self._dash_active:
                    # 突进移动
                    dx = self._dash_target_x - self.center_x
                    dy = self._dash_target_y - self.center_y
                    dist = math.sqrt(dx*dx + dy*dy)
                    if dist > 10:
                        move = min(self._dash_speed * dt, dist)
                        self.center_x += (dx / dist) * move
                        self.center_y += (dy / dist) * move
                    else:
                        # 突进结束
                        self._attack_active = False

            # 召唤小怪模式
            elif self._attack_mode == 2:
                if not self._summon_done:
                    self._summon_done = True
                    # 召唤5只小怪
                    for i in range(5):
                        angle = i * (360 / 5)
                        dist = 150
                        mx = self.center_x + math.cos(math.radians(angle)) * dist
                        my = self.center_y + math.sin(math.radians(angle)) * dist
                        # 限制在屏幕内
                        mx = max(50, min(C.WINDOW_WIDTH - 50, mx))
                        my = max(50, min(C.WINDOW_HEIGHT - 50, my))
                        minion = ShooterEnemy(mx, my, self.level)
                        self._minions.append(minion)
                    self._attack_active = False

                # 检查小怪是否都被消灭
                if len(self._minions) == 0 and self._summon_done:
                    self._attack_active = False
                    self._summon_done = False

    def get_nova_info(self, px, py):
        """返回爆破信息"""
        results = []

        if self._attack_mode == 0 and self._bomb_ready:
            if self._bomb_warning_timer >= self._bomb_warning_duration:
                # 触发爆炸
                results.append({
                    'nova': True,
                    'x': self._bomb_target_x,
                    'y': self._bomb_target_y,
                    'radius': 0.0,
                    'max_radius': 150.0,
                    'damage': self.damage * 0.75,  # 高伤害
                    'hit_enemies': set(),
                    'timer': 0.4,
                })
                self._bomb_ready = False
        # 重要：炸弹位置在触发时已锁定，此处不再更新，确保炸弹停留在锁定位置
        # self._bomb_target_x = px  # 注释掉，避免炸弹跟随玩家
        # self._bomb_target_y = py  # 注释掉，避免炸弹跟随玩家

        return results

    def get_warning_info(self):
        """返回预警信息（供game.py渲染）"""
        warnings = []

        # 定点爆破预警
        if self._attack_mode == 0 and self._bomb_ready and self._bomb_warning_timer < self._bomb_warning_duration:
            warnings.append({
                'type': 'bomb',
                'x': self._bomb_target_x,
                'y': self._bomb_target_y,
                'radius': 120.0,
                'progress': self._bomb_warning_timer / self._bomb_warning_duration,
            })

        # 突进预警
        if self._attack_mode == 1 and self._dash_locked and not self._dash_active:
            warnings.append({
                'type': 'dash',
                'x': self._dash_target_x,
                'y': self._dash_target_y,
                'progress': self._dash_warning_timer / self._dash_warning_duration,
            })
            # 绘制突进路径
            warnings.append({
                'type': 'dash_path',
                'x1': self.center_x,
                'y1': self.center_y,
                'x2': self._dash_target_x,
                'y2': self._dash_target_y,
            })

        return warnings

    def get_minions(self):
        """返回当前的小怪列表（已过滤死亡小怪）"""
        self._minions = [m for m in self._minions if not getattr(m, '_dead', False)]
        return self._minions

    def update_boss(self, dt, px, py):
        """处理Boss攻击逻辑（返回子弹等）"""
        results = []

        # 小怪射击
        for m in self._minions[:]:
            for bd in m.update_shooting(dt, px, py):
                if bd:
                    results.append(bd)

        return results

    def draw(self, player_x=None, player_y=None):
        """ShieldBoss绘制方法"""
        ED.draw_boss(self.center_x, self.center_y, self._radius, self._color, 'shield')
        # 绘制护盾
        if self._shield > 0:
            ratio = self._shield / max(1, self._shield_max)
            ED.draw_shield_enemy(self.center_x, self.center_y, int(self._radius * 1.4), (0, 180, 255), ratio)
        self.draw_health_bar()

    


class DragonSoulBoss(BossBase):
    """
    Boss - 15关出现，三种循环攻击：
    1. 扇形激光：12道30度扇区，1,3,5,7,9,11号扇区发射，Boss顺时针旋转
    2. 追踪激光：60度扇形，朝玩家方向
    3. 回血：1.5秒内恢复20%血量，绿色环绕特效
    """
    def __init__(self, level, x, y):
        hp = _e_hp(800, level, 60)
        dmg = _e(12, level, 2.0)
        super().__init__(x, y, level, 65, (255, 100, 0), hp, round(dmg, 1), 1.0)
        # 攻击模式状态机
        self._attack_mode = 0  # 0=扇形激光, 1=追踪激光, 2=回血
        self._mode_timer = 0.0
        self._mode_interval = 1.5  # 模式切换间隔
        self._attack_active = False
        self._attack_timer = 0.0
        self._rotation_angle = 0.0  # Boss旋转角度
        self._rotation_speed = 30.0  # 旋转速度(度/秒)

        # 扇形激光参数
        self._fan_sectors = 12
        self._attack_sectors = [1, 3, 5, 7, 9, 11]
        self._fan_warning_timer = 0.0
        self._fan_warning_duration = 1.0
        self._fan_attack_duration = 2.0
        self._laser_damage_cd = 0.0  # 激光命中冷却

        # 追踪激光参数
        self._laser_warning_timer = 0.0
        self._laser_warning_duration = 1.0
        self._laser_attack_duration = 1.5
        self._fan_angle = 60
        self._locked_laser_angle = 0.0  # 追踪激光锁定的发射方向
        self._laser_locked_this_cycle = False  # 追踪激光是否已锁定
        # 回血参数
        self._heal_amount = 0.2
        self._heal_active = False
        self._heal_timer = 0.0
        self._heal_duration = 1.5
        self._heal_warning_timer = 0.0
        self._heal_warning_duration = 0.8

        # 预警闪烁效果
        self._blink_timer = 0.0

    def update_attributes(self, dt, px, py):
        super().update_attributes(dt, px, py)

        # Boss旋转
        self._rotation_angle += self._rotation_speed * dt
        if self._rotation_angle >= 360:
            self._rotation_angle -= 360

        # 激光伤害冷却
        if self._laser_damage_cd > 0:
            self._laser_damage_cd -= dt

        # 预警闪烁计时（每0.1秒切换一次可见性）
        self._blink_timer += dt

        # 模式切换计时
        if not self._attack_active:
            self._mode_timer += dt
            if self._mode_timer >= self._mode_interval:
                self._mode_timer = 0.0
                self._attack_active = True
                self._attack_timer = 0.0
                self._attack_mode = (self._attack_mode + 1) % 3

                if self._attack_mode == 0:  # 扇形激光
                    self._fan_warning_timer = 0.0
                elif self._attack_mode == 1:  # 追踪激光
                    self._laser_warning_timer = 0.0
                    self._laser_locked_this_cycle = False  # 重置锁定标志
                elif self._attack_mode == 2:  # 回血
                    self._heal_warning_timer = 0.0  # 先进入预警阶段
                    self._heal_active = False
        else:
            self._attack_timer += dt

            if self._attack_mode == 0:  # 扇形激光
                if self._fan_warning_timer < self._fan_warning_duration:
                    self._fan_warning_timer += dt
                elif self._attack_timer >= self._fan_warning_duration + self._fan_attack_duration:
                    self._attack_active = False

            elif self._attack_mode == 1:  # 追踪激光
                if self._laser_warning_timer < self._laser_warning_duration:
                    self._laser_warning_timer += dt
                elif self._attack_timer >= self._laser_warning_duration + self._laser_attack_duration:
                    self._attack_active = False
                    self._laser_warning_timer = 0.0
                    self._laser_locked_this_cycle = False

            elif self._attack_mode == 2:  # 回血
                if self._heal_warning_timer < self._heal_warning_duration:
                    self._heal_warning_timer += dt
                elif not self._heal_active and self._heal_warning_timer >= self._heal_warning_duration:
                    # 预警结束，进入回血
                    self._heal_active = True
                    self._heal_timer = 0.0
                elif self._heal_active and self._heal_timer < self._heal_duration:
                    self._heal_timer += dt
                    heal_per_second = self.max_hp * self._heal_amount / self._heal_duration
                    self.heal(heal_per_second * dt)
                elif self._heal_timer >= self._heal_duration:
                    self._heal_active = False
                    self._heal_timer = 0.0
                    self._attack_active = False

    def get_laser_info(self, px, py):
        """返回当前激光信息供game.py渲染和伤害检测"""
        results = []

        if self._attack_mode == 0 and self._attack_active:
            if self._fan_warning_timer >= self._fan_warning_duration:
                for sector in self._attack_sectors:
                    angle_rad = math.radians(self._rotation_angle + (sector - 1) * 30)
                    end_x = self.center_x + math.cos(angle_rad) * C.DIAGONAL
                    end_y = self.center_y + math.sin(angle_rad) * C.DIAGONAL
                    results.append({
                        'x1': self.center_x, 'y1': self.center_y,
                        'x2': end_x, 'y2': end_y,
                        'damage': self.damage * 0.3,
                        'width': 20,
                        'color': (255, 50, 50)
                    })

        elif self._attack_mode == 1 and self._attack_active:
            # 预警一开始就立即锁定角度，后续预警和攻击都用这个角度
            if not self._laser_locked_this_cycle:
                self._locked_laser_angle = math.degrees(math.atan2(py - self.center_y, px - self.center_x))
                self._laser_locked_this_cycle = True
            # 预警结束后才造成伤害
            if self._laser_warning_timer >= self._laser_warning_duration:
                base_angle = self._locked_laser_angle
                start_angle = base_angle - self._fan_angle / 2
                end_angle = base_angle + self._fan_angle / 2
                num_rays = 5
                for i in range(num_rays):
                    angle = start_angle + (end_angle - start_angle) * i / (num_rays - 1)
                    angle_rad = math.radians(angle)
                    end_x = self.center_x + math.cos(angle_rad) * C.DIAGONAL
                    end_y = self.center_y + math.sin(angle_rad) * C.DIAGONAL
                    results.append({
                        'x1': self.center_x, 'y1': self.center_y,
                        'x2': end_x, 'y2': end_y,
                        'damage': self.damage * 0.4,
                        'width': 15,
                        'color': (255, 100, 100)
                    })

        return results

    def can_deal_laser_damage(self):
        """激光是否能造成伤害（受冷却限制）"""
        if self._laser_damage_cd <= 0:
            self._laser_damage_cd = 0.2
            return True
        return False


    def draw(self, player_x=None, player_y=None):
        ED.draw_boss(self.center_x, self.center_y, self._radius, self._color, 'dragon_soul')

        if self._attack_mode == 0:  # 扇形激光
            if self._fan_warning_timer < self._fan_warning_duration:
                # 预警阶段：红色快速闪烁
                if self._blink_timer % 0.8 < 0.4:
                    for sector in self._attack_sectors:
                        start_angle = math.radians(self._rotation_angle + (sector - 1) * 30 - 15)
                        end_angle = math.radians(self._rotation_angle + (sector - 1) * 30 + 15)

                        num_triangles = 8
                        for i in range(num_triangles):
                            a1 = start_angle + (end_angle - start_angle) * i / num_triangles
                            a2 = start_angle + (end_angle - start_angle) * (i + 1) / num_triangles

                            x1 = self.center_x + math.cos(a1) * C.DIAGONAL
                            y1 = self.center_y + math.sin(a1) * C.DIAGONAL
                            x2 = self.center_x + math.cos(a2) * C.DIAGONAL
                            y2 = self.center_y + math.sin(a2) * C.DIAGONAL

                            arcade.draw_triangle_filled(
                                self.center_x, self.center_y,
                                x1, y1, x2, y2,
                                (255, 50, 50, 40)
                            )
            else:
                # 攻击阶段：红色常亮扇形激光（细线，到屏幕外）
                for sector in self._attack_sectors:
                    angle_rad = math.radians(self._rotation_angle + (sector - 1) * 30)
                    end_x = self.center_x + math.cos(angle_rad) * C.DIAGONAL
                    end_y = self.center_y + math.sin(angle_rad) * C.DIAGONAL
                    arcade.draw_line(self.center_x, self.center_y, end_x, end_y, (255, 50, 50), 20)

        elif self._attack_mode == 1:  # 追踪激光
            if self._laser_warning_timer < self._laser_warning_duration and self._attack_active:
                # 预警阶段：红色闪烁扇形（使用已锁定的角度，方向固定）
                if self._blink_timer % 0.8 < 0.4:
                    base_angle = self._locked_laser_angle
                    start_angle = math.radians(base_angle - self._fan_angle / 2)
                    end_angle = math.radians(base_angle + self._fan_angle / 2)

                    num_triangles = 8
                    for i in range(num_triangles):
                        a1 = start_angle + (end_angle - start_angle) * i / num_triangles
                        a2 = start_angle + (end_angle - start_angle) * (i + 1) / num_triangles

                        x1 = self.center_x + math.cos(a1) * C.DIAGONAL
                        y1 = self.center_y + math.sin(a1) * C.DIAGONAL
                        x2 = self.center_x + math.cos(a2) * C.DIAGONAL
                        y2 = self.center_y + math.sin(a2) * C.DIAGONAL

                        arcade.draw_triangle_filled(
                            self.center_x, self.center_y,
                            x1, y1, x2, y2,
                            (255, 100, 100, 40)
                        )
            elif self._attack_active:
                # 攻击阶段：使用锁定角度（仅在攻击激活时显示）
                base_angle = self._locked_laser_angle
                start_angle = base_angle - self._fan_angle / 2
                end_angle = base_angle + self._fan_angle / 2
                num_rays = 5
                for i in range(num_rays):
                    angle = start_angle + (end_angle - start_angle) * i / (num_rays - 1)
                    angle_rad = math.radians(angle)
                    ex = self.center_x + math.cos(angle_rad) * C.DIAGONAL
                    ey = self.center_y + math.sin(angle_rad) * C.DIAGONAL
                    arcade.draw_line(self.center_x, self.center_y, ex, ey, (255, 100, 100), 15)

        elif self._attack_mode == 2:  # 回血
            if self._heal_warning_timer < self._heal_warning_duration:
                # 预警阶段：周身红色闪烁
                if self._blink_timer % 0.5 < 0.25:
                    arcade.draw_circle_outline(
                        self.center_x, self.center_y, self._radius + 20,
                        (255, 50, 50, 180), 4
                    )
                    arcade.draw_circle_outline(
                        self.center_x, self.center_y, self._radius + 32,
                        (255, 50, 50, 100), 3
                    )
            elif self._heal_active:
                # 回血阶段：绿色常亮光环
                arcade.draw_circle_outline(
                    self.center_x, self.center_y, self._radius + 20,
                    (50, 255, 50, 150), 5
                )
                arcade.draw_circle_outline(
                    self.center_x, self.center_y, self._radius + 30,
                    (50, 255, 50, 100), 3
                )

        self.draw_health_bar()

    

# ============================================================
# ALIASES
# ============================================================
Enemy = EnemyBase
Boss = BossBase


# ============================================================

