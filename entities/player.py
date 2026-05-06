# ============================================================
# 玩家实体
# ============================================================
import math
import arcade
from utils import config as C
from utils.enums import BaseUpgradeType, SpecialUpgradeType, WeaponType
from entities import enemy_draw as ED


class Player(arcade.SpriteCircle):
    def __init__(self, x: float, y: float):
        super().__init__(C.PLAYER_SIZE, arcade.color.ELECTRIC_BLUE)
        self.center_x = x
        self.center_y = y

        # 战斗属性
        self.max_hp        = C.PLAYER_MAX_HP
        self.hp            = C.PLAYER_MAX_HP
        self.damage        = C.PLAYER_BASE_DAMAGE
        self.damage_mult   = 1.0          # 伤害倍率（upgrade.py 使用）
        self.range_mult    = 1.0          # 攻击范围倍率（upgrade.py 使用）
        self.speed         = C.PLAYER_SPEED
        self.fire_rate     = C.PLAYER_FIRE_RATE
        self.bullet_speed  = C.PLAYER_BULLET_SPEED
        self.crit_chance   = 0.0
        self.crit_rate     = 0.0          # 暴击率别名（upgrade.py 使用）
        self.hp_regen      = 0.0
        self.life_steal    = 0.0
        self.armor         = 0            # 护甲

        # --- 武器系统 ---
        self.weapon_types     = [WeaponType.NORMAL]  # 拥有的武器
        self.bullet_count     = 1                    # 每次普通子弹数
        self.orb_capacity     = 0                    # 弹容量（upgrade.py 使用）
        self.spread_angle     = 0.0                  # 散射总角度(度)
        self.pierce           = 0                     # 穿透敌人数
        self.piercing_level   = 0                     # 穿透等级（upgrade.py 使用）
        self.homing           = 0.0                   # 追踪强度
        self.homing_level     = 0                     # 追踪等级（upgrade.py 使用）
        self.magnet_level     = 0                     # 磁吸等级（upgrade.py 使用）
        self.shield_hp        = 0.0                   # 当前护盾
        self.shield_max       = 0.0                   # 护盾上限
        self.shield_timer     = 0.0                   # 护盾激活计时
        self.shield_cooldown  = 0.0                   # 护盾破裂冷却
        self.laser_damage     = 0.0                   # 激光伤害
        self.laser_range      = 0.0                   # 激光射程（upgrade.py 使用）
        self.laser_cd         = 0.0                   # 激光冷却
        self.laser_level      = 0                     # 激光等级（upgrade.py 使用）
        self.knife_damage     = 0.0                   # 飞刀伤害
        self.knife_level      = 0                     # 飞刀等级（upgrade.py 使用）
        self.knife_cd         = 0.0                   # 飞刀冷却
        self.spread_damage    = 0.0                   # 散射武器伤害
        self.spread_level     = 0                     # 散射武器等级（upgrade.py 使用）
        self.spread_cd        = 0.0                   # 散射武器冷却
        self.nova_damage      = 0.0                   # 星爆伤害
        self.nova_range       = 0.0                   # 星爆范围（upgrade.py 使用）
        self.nova_cd          = 0.0                   # 星爆冷却
        self.nova_rate        = 0.0                   # 星爆频率
        self.nova_level       = 0                     # 星爆等级（upgrade.py 使用）
        self._w_cd = {                                 # 各武器独立冷却
            WeaponType.NORMAL: 0.0,
            WeaponType.SPREAD: 0.0,
            WeaponType.LASER:  0.0,
            WeaponType.KNIFE:  0.0,
            WeaponType.NOVA:   0.0,
        }

        # 经验 / 升级
        self.exp         = 0
        self.level       = 1
        self.exp_to_next = C.PLAYER_EXP_TO_LEVEL

        # 射击冷却
        self._fire_cd = 0.0

        # 朝向角度
        self.angle_face = 0.0

        # 无敌闪烁
        self._invincible = 0.0

    def apply_upgrade(self, utype: UpgradeType, value: float):
        if utype == UpgradeType.MAX_HP:
            self.max_hp += value
            self.hp    += value
        elif utype == UpgradeType.MOVE_SPEED:
            self.speed += value
        elif utype == UpgradeType.FIRE_RATE:
            self.fire_rate = max(0.05, self.fire_rate + value)
        elif utype == UpgradeType.DAMAGE:
            self.damage += value
        elif utype == UpgradeType.BULLET_SPEED:
            self.bullet_speed += value
        elif utype == UpgradeType.CRIT_CHANCE:
            self.crit_chance = min(1.0, self.crit_chance + value)
        elif utype == UpgradeType.HP_REGEN:
            self.hp_regen += value
        elif utype == UpgradeType.LIFE_STEAL:
            self.life_steal += value
        elif utype == UpgradeType.BULLET_COUNT:
            self.bullet_count += int(value)
        elif utype == UpgradeType.SPREAD_ANGLE:
            self.spread_angle += value
        elif utype == UpgradeType.PIERCE:
            self.pierce += int(value)
        elif utype == UpgradeType.HOMING:
            self.homing += value
        elif utype == UpgradeType.SHIELD:
            self.shield_max += value
            self.shield_hp  = self.shield_max
        elif utype == UpgradeType.LASER_DAMAGE:
            self.laser_damage += value
        elif utype == UpgradeType.KNIFE_DAMAGE:
            self.knife_damage += value
        elif utype == UpgradeType.SPREAD_DAMAGE:
            self.spread_damage += value
        elif utype == UpgradeType.NOVA_DAMAGE:
            self.nova_damage += value

    def add_exp(self, amount: int) -> bool:
        self.exp += amount
        if self.exp >= self.exp_to_next:
            self.exp -= self.exp_to_next
            self.level += 1
            self.exp_to_next = int(C.PLAYER_EXP_TO_LEVEL * (1.0 + self.level * 0.4))
            return True
        return False

    def take_damage(self, dmg: float, trigger_invincible: bool = True):
        """受伤方法
        
        Args:
            dmg: 伤害值
            trigger_invincible: 是否触发无敌时间（碰撞伤害触发，远程伤害不触发）
        
        Returns:
            float: 实际受到的伤害值（无敌时返回0）
        """
        # 无敌时免疫伤害，不显示伤害数字
        if self._invincible > 0:
            return 0.0
        # 护盾优先吸收伤害
        if self.shield_hp > 0:
            absorbed = min(self.shield_hp, dmg)
            self.shield_hp -= absorbed
            dmg -= absorbed
            if self.shield_hp <= 0 and self.shield_max > 0:
                self.shield_cooldown = 5.0
        if dmg <= 0:
            return 0.0
        actual_dmg = max(0, self.hp - dmg) if self.hp >= dmg else self.hp
        self.hp = max(0, self.hp - dmg)
        # 只有碰撞伤害才触发0.75秒无敌时间
        if trigger_invincible:
            self._invincible = 0.75
        return actual_dmg

    def heal(self, amount: float):
        self.hp = min(self.max_hp, self.hp + amount)

    def is_dead(self) -> bool:
        return self.hp <= 0

    def try_shoot(self, dt: float) -> bool:
        self._fire_cd = max(0, self._fire_cd - dt)
        if self._fire_cd <= 0:
            self._fire_cd = self.fire_rate
            return True
        return False

    def update_attributes(self, dt: float):
        if self.hp_regen > 0:
            self.hp = min(self.max_hp, self.hp + self.hp_regen * dt)
        if self._invincible > 0:
            self._invincible -= dt

    def draw_health_bar(self):
        bw = 60
        bh = 6
        bx = self.center_x - bw // 2
        by = self.center_y + C.PLAYER_SIZE + 6
        arcade.draw_lrbt_rectangle_filled(bx, bx + bw, by, by + bh, (40, 10, 10))
        ratio = self.hp / max(1, self.max_hp)
        arcade.draw_lrbt_rectangle_filled(bx, bx + bw * ratio, by, by + bh, (255, 60, 60))

    def draw(self):
        """绘制玩家，无敌时显示虚化效果"""
        rad = math.radians(self.angle_face)
        shield_active = self.shield_timer > 0
        
        # 无敌时虚化显示（透明度降低）
        invincible_alpha = 0.4 if self._invincible > 0 else 1.0
        
        ED.draw_player(self.center_x, self.center_y, C.PLAYER_SIZE, rad, shield_active, invincible_alpha)
        self.draw_health_bar()
