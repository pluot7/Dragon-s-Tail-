"""
新的玩家类 - 支持16种武器和背包系统
"""

import math
import arcade
import random
from typing import List, Optional, Tuple, Dict
from utils import config as C
from utils.enums import (
    WeaponType, BaseUpgradeType, SpecialUpgradeType,
    ItemType, Rarity, WeaponSide
)
from managers.weapon_definitions import get_weapon_definition, ALL_WEAPONS
from managers.texture_manager import texture_manager
from managers.backpack_manager import BackpackManager

class PlayerWeapon:
    """玩家装备的武器实例"""

    def __init__(self, weapon_def):
        self.definition = weapon_def
        self.cooldown = 0.0
        self.ammo_count = 0  # 对于某些武器（如特斯拉线圈）
        self.active = True

        # 加载贴图
        self.texture = None
        self.ammo_texture = None
        self._load_textures()
    @property
    def weapon_type(self):
        return self.definition.weapon_type

    @property
    def name(self):
        return self.definition.name

    @property
    def base_damage(self):
        return self.definition.base_damage

    @property
    def attack_interval(self):
        return self.definition.attack_interval

    @property
    def projectile_speed(self):
        return self.definition.projectile_speed

    @property
    def range(self):
        return self.definition.range

    @property
    def special_effects(self):
        return self.definition.special_effects

    def update(self, dt: float):
        """更新冷却和位置"""
        # 更新位置
        if hasattr(self, 'velocity_x') and hasattr(self, 'velocity_y'):
            self.center_x += self.velocity_x * dt
            self.center_y += self.velocity_y * dt
            
            # 边界检查
            if hasattr(self, 'game_window'):
                if self.center_x < 0:
                    self.center_x = 0
                elif self.center_x > self.game_window.width:
                    self.center_x = self.game_window.width
                if self.center_y < 0:
                    self.center_y = 0
                elif self.center_y > self.game_window.height:
                    self.center_y = self.game_window.height
        
        # 更新冷却
        if self.cooldown > 0:
            self.cooldown = max(0, self.cooldown - dt)

    def update_attributes(self, dt: float):
        """更新玩家属性（生命恢复、无敌时间等）"""
        # 生命恢复
        if hasattr(self, 'hp_regen') and self.hp_regen > 0:
            self.hp = min(self.max_hp, self.hp + self.hp_regen * dt)
        
        # 无敌时间
        if hasattr(self, '_invincible') and self._invincible > 0:
            self._invincible -= dt
        
        # 护盾恢复
        if hasattr(self, 'shield_timer') and self.shield_timer > 0:
            self.shield_timer -= dt
            if self.shield_timer <= 0 and self.shield_hp < self.shield_max:
                self.shield_hp = min(self.shield_max, self.shield_hp + 10 * dt)
        
        # 护盾冷却
        if hasattr(self, 'shield_cooldown') and self.shield_cooldown > 0:
            self.shield_cooldown -= dt
        
        # 激光冷却
        if hasattr(self, 'laser_cd') and self.laser_cd > 0:
            self.laser_cd -= dt
        
        # 更新武器冷却
        if hasattr(self, 'equipped_weapons'):
            for weapon in self.equipped_weapons:
                if weapon:
                    weapon.update(dt)

    def try_shoot(self, dt: float) -> bool:
        """尝试发射普通子弹（旧版攻击系统）"""
        # 如果装备了武器，使用武器系统攻击
        if hasattr(self, 'equipped_weapons') and any(self.equipped_weapons):
            # 有装备武器，不发射普通子弹
            return False
        
        # 没有装备武器，使用普通子弹攻击
        if not hasattr(self, '_fire_cd'):
            self._fire_cd = 0
        
        self._fire_cd = max(0, self._fire_cd - dt)
        if self._fire_cd <= 0:
            self._fire_cd = 0.2  # 默认攻击间隔
            return True
        return False
    
    def create_normal_bullet(self, target_x: float, target_y: float) -> dict:
        """创建普通子弹数据"""
        import math
        
        # 计算角度
        dx = target_x - self.center_x
        dy = target_y - self.center_y
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance == 0:
            angle = 0
        else:
            angle = math.atan2(dy, dx)
        
        # 基础伤害
        base_damage = 1
        if hasattr(self, 'damage'):
            base_damage = self.damage
        
        # 创建子弹数据
        bullet_data = {
            'type': 'projectile',
            'x': self.center_x,
            'y': self.center_y,
            'angle': math.degrees(angle),
            'speed': 300,
            'damage': base_damage,
            'texture': None,  # 普通子弹无贴图
            'color': (255, 255, 0),  # 黄色
            'radius': 5
        }
        
        return bullet_data

    def can_attack(self) -> bool:
        """是否可以攻击"""
        return self.cooldown <= 0 and self.active

    def start_cooldown(self):
        """开始冷却"""
        self.cooldown = self.attack_interval

    def _load_textures(self):
        """加载武器贴图"""
        # 确保贴图管理器已加载
        texture_manager.load_all()

        # 加载武器贴图
        weapon_name = self.definition.name
        self.texture = texture_manager.get_weapon_texture(weapon_name)
        self.ammo_texture = texture_manager.get_ammo_texture(weapon_name)

        if not self.texture:
            print(f"[警告] 武器贴图未找到: {weapon_name}")
        if not self.ammo_texture:
            print(f"[警告] 弹药贴图未找到: {weapon_name}弹药")

class NewPlayer(arcade.Sprite):
    """新的玩家类，支持16种武器"""

    def __init__(self, x: float, y: float, backpack: BackpackManager):
        # 加载玩家贴图
        player_texture_path = C.get_asset_path("assets/enemies/player.png")
        try:
            texture = arcade.load_texture(player_texture_path)
            # 在arcade 3.x中，Sprite的__init__接受texture作为位置参数
            super().__init__(texture)
            print(f"[玩家] 成功加载玩家贴图: {player_texture_path}")
        except Exception as e:
            print(f"[玩家] 加载贴图失败: {e}，使用默认贴图")
            # 如果贴图加载失败，使用默认的蓝色圆圈
            # 在arcade 3.x中，SpriteCircle的__init__接受半径和颜色
            super().__init__(C.PLAYER_SIZE, arcade.color.ELECTRIC_BLUE)
        # 移动属性
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.move_speed = 300.0  # 移动速度
        
        self.center_x = x
        self.center_y = y

        # 基础属性
        self.max_hp = C.PLAYER_MAX_HP
        self.hp = C.PLAYER_MAX_HP
        self.speed = C.PLAYER_SPEED

        # 背包引用
        self.backpack = backpack

        # 装备的武器（最多4个）
        self.equipped_weapons: List[Optional[PlayerWeapon]] = [None] * 4

        # 所有武器同时攻击，无需激活槽
        # self.active_weapon_slot = 0  # 已移除

        # 基础强化加成
        self.base_upgrade_multipliers = {
            BaseUpgradeType.DAMAGE: 1.0,           # 伤害加成
            BaseUpgradeType.ATTACK_SPEED: 1.0,     # 攻击速度
            BaseUpgradeType.RANGE: 1.0,            # 射程（已删除强化，保留键避免KeyError）
            BaseUpgradeType.PROJECTILE_SPEED: 1.0, # 子弹速度（已删除强化，保留键避免KeyError）
            BaseUpgradeType.CRIT_RATE: 0.0,        # 暴击率
            BaseUpgradeType.CRIT_DAMAGE: 1.5,      # 暴击伤害倍率
            BaseUpgradeType.MAX_HEALTH: 0,         # 最大生命
            BaseUpgradeType.ARMOR: 0,              # 护甲
            BaseUpgradeType.MOVE_SPEED: 1.0,       # 移动速度
            BaseUpgradeType.HEALTH_REGEN: 0.0,     # 生命回复
            BaseUpgradeType.EXP_GAIN: 1.0,         # 经验获取
            BaseUpgradeType.KILL_HEAL: 0.0,        # 击杀回复
        }

        # 特殊强化状态
        self.special_upgrade_states = {
            SpecialUpgradeType.PIERCING: False,
            # SpecialUpgradeType.RICOCHET: False,  # [已删除]
            SpecialUpgradeType.HOMING: False,
            SpecialUpgradeType.LIGHTNING_CHAIN: False,
            SpecialUpgradeType.LIFE_STEAL: False,
            # SpecialUpgradeType.REBIRTH: False,   # [已删除]
            # SpecialUpgradeType.KILL_EXPLOSION: False, # [已删除]
            SpecialUpgradeType.BULLET_SHIELD: False,
            SpecialUpgradeType.BOSS_HUNTER: False,
            SpecialUpgradeType.LOW_HP_FURY: False,
            SpecialUpgradeType.EXP_MAGNET: False,
        }

        # 特殊效果计时器
        self.special_timers = {
            'bullet_shield': 0.0,
            'exp_magnet': 0.0,
            'low_hp_fury': False,
        }

        # 经验系统
        self.exp = 0
        self.level = 1
        self.exp_to_next = C.PLAYER_EXP_TO_LEVEL

        # 无敌时间
        self._invincible = 0.0

        # 朝向角度
        self.angle_face = 0.0

        # 旧版属性（兼容性）
        self.hp_regen = 0.0
        self.shield_hp = 0.0
        self.shield_max = 0.0
        self.shield_timer = 0.0
        self.shield_cooldown = 0.0
        self.laser_cd = 0.0
        self._fire_cd = 0.0
        self.damage = 1.0

        # 圣光之锤弹药限制
        self._holy_hammer_active = False  # 是否有活跃的圣光之锤子弹

        # 电磁炮蓄力
        self._railgun_charging = False
        self._railgun_charge_time = 0.0

        # 初始化装备的武器
        self._sync_equipped_weapons()

    def _sync_equipped_weapons(self):
        """同步背包中的装备武器"""
        for i in range(4):
            backpack_item = self.backpack.weapon_slots[i]
            if backpack_item and backpack_item.item_type == ItemType.WEAPON:
                # 创建武器实例
                weapon_def = backpack_item.data
                self.equipped_weapons[i] = PlayerWeapon(weapon_def)
            else:
                self.equipped_weapons[i] = None

        print(f"[玩家] 同步装备武器: {[w.name if w else '空' for w in self.equipped_weapons]}")

    def get_active_weapon(self) -> Optional[PlayerWeapon]:
        """获取第一个装备的武器（兼容性方法）"""
        for weapon in self.equipped_weapons:
            if weapon:
                return weapon
        return None
    def update(self, dt: float):
        """更新玩家状态"""
        # 更新无敌时间
        if self._invincible > 0:
            self._invincible = max(0, self._invincible - dt)

        # 更新武器冷却
        for weapon in self.equipped_weapons:
            if weapon:
                weapon.update(dt)

        # 更新特殊效果计时器
        for key in self.special_timers:
            if self.special_timers[key] > 0:
                self.special_timers[key] = max(0, self.special_timers[key] - dt)

        # 生命回复（死亡状态下不回复）
        if 0 < self.hp < self.max_hp:
            regen = self.base_upgrade_multipliers[BaseUpgradeType.HEALTH_REGEN] * dt
            self.hp = min(self.max_hp, self.hp + regen)

    def try_attack(self, target_x: float, target_y: float) -> List[Dict]:
        """尝试攻击，所有装备武器同时攻击，如果没有武器则发射普通子弹"""
        bullets = []

        # 计算攻击方向
        dx = target_x - self.center_x
        dy = target_y - self.center_y
        distance = math.sqrt(dx*dx + dy*dy)

        if distance == 0:
            angle = 0
        else:
            angle = math.atan2(dy, dx)

        self.angle_face = math.degrees(angle)

        # 检查是否有装备武器
        has_weapon = False
        for weapon in self.equipped_weapons:
            if weapon and weapon.can_attack():
                has_weapon = True
                weapon_bullets = self._create_weapon_attack(weapon, angle, distance, target_x, target_y)
                bullets.extend(weapon_bullets)
                weapon.start_cooldown()

        # 如果没有装备武器，发射普通子弹
        if not has_weapon:
            # 普通子弹属性
            bullet = {
                'type': 'projectile',
                'x': self.center_x,
                'y': self.center_y,
                'angle': angle,
                'speed': 500,  # 普通子弹速度
                'damage': 10,  # 普通子弹伤害
                'range': 800,  # 射程
                'texture': None,  # 无贴图，使用默认绘制
                'size': 8,  # 子弹大小
                'piercing': 0,  # 不穿透
                'homing': False,  # 不追踪
                'crit': False,  # 无暴击
            }
            bullets.append(bullet)

        # 应用特殊效果
        self._apply_special_effects(bullets)

        return bullets
    # 旧方法已移除
# def _create_projectile_attack(self, weapon: PlayerWeapon, angle: float, distance: float) -> List[Dict]:
        """创建投射物攻击"""
        bullets = []

        # 基础伤害计算
        base_damage = weapon.base_damage * self.base_upgrade_multipliers[BaseUpgradeType.DAMAGE]

        # 暴击检查
        crit_rate = self.base_upgrade_multipliers[BaseUpgradeType.CRIT_RATE]
        is_crit = random.random() < crit_rate
        if is_crit:
            base_damage *= self.base_upgrade_multipliers[BaseUpgradeType.CRIT_DAMAGE]

        # 射程加成
        range_mult = self.base_upgrade_multipliers[BaseUpgradeType.RANGE]
        actual_range = weapon.range * range_mult

        # 子弹速度加成
        speed_mult = self.base_upgrade_multipliers[BaseUpgradeType.PROJECTILE_SPEED]
        actual_speed = weapon.projectile_speed * speed_mult

        # 根据武器类型创建不同的投射物
        if weapon.weapon_type == WeaponType.TECH_MACHINE_GUN:
            # 速射机枪 - 单发高速子弹
            bullet = {
                'type': 'projectile',
                'x': self.center_x,
                'y': self.center_y,
                'angle': angle,
                'speed': actual_speed,
                'damage': base_damage,
                'range': actual_range,
                'texture': weapon.ammo_texture,
                'size': 8,
                'piercing': 1 if self.special_upgrade_states[SpecialUpgradeType.PIERCING] else 0,
                'homing': self.special_upgrade_states[SpecialUpgradeType.HOMING],
                'crit': is_crit,
            }
            bullets.append(bullet)

        elif weapon.weapon_type == WeaponType.TECH_SHOTGUN:
            # 霰弹炮 - 多发扇形子弹
            pellet_count = weapon.special_effects.get('pellet_count', 5)
            spread_angle = weapon.special_effects.get('spread_angle', 45)

            for i in range(pellet_count):
                pellet_angle = angle + math.radians((i - pellet_count/2) * spread_angle / pellet_count)
                bullet = {
                    'type': 'projectile',
                    'x': self.center_x,
                    'y': self.center_y,
                    'angle': pellet_angle,
                    'speed': actual_speed * 0.8,  # 霰弹稍慢
                    'damage': base_damage * 0.6,  # 单颗霰弹伤害较低
                    'range': actual_range * 0.7,  # 射程较短
                    'texture': weapon.ammo_texture,
                    'size': 6,
                    'piercing': 0,  # 霰弹不穿透
                    'homing': False,
                    'crit': is_crit,
                }
                bullets.append(bullet)

        elif weapon.weapon_type == WeaponType.MAGIC_ARCANE_MISSILE:
            # 奥术飞弹 - 3枚追踪飞弹
            missile_count = weapon.special_effects.get('missile_count', 3)

            for i in range(missile_count):
                missile_angle = angle + math.radians((i - missile_count/2) * 15)
                bullet = {
                    'type': 'projectile',
                    'x': self.center_x,
                    'y': self.center_y,
                    'angle': missile_angle,
                    'speed': actual_speed,
                    'damage': base_damage,
                    'range': actual_range,
                    'texture': weapon.ammo_texture,
                    'size': 10,
                    'piercing': 0,
                    'homing': True,  # 奥术飞弹有追踪
                    'crit': is_crit,
                }
                bullets.append(bullet)

        # 其他武器类型类似处理...

        return bullets

    # 旧方法已移除
# def _create_instant_attack(self, weapon: PlayerWeapon, angle: float, distance: float) -> List[Dict]:
        """创建即时命中攻击"""
        bullets = []

        base_damage = weapon.base_damage * self.base_upgrade_multipliers[BaseUpgradeType.DAMAGE]

        if weapon.weapon_type == WeaponType.TECH_LASER_RIFLE:
            # 激光步枪 - 持续激光束
            duration = weapon.special_effects.get('duration', 0.2)
            piercing = weapon.special_effects.get('piercing', 99)

            bullet = {
                'type': 'laser',
                'x': self.center_x,
                'y': self.center_y,
                'angle': angle,
                'length': min(distance, weapon.range),
                'damage': base_damage,
                'duration': duration,
                'width': 4,
                'color': (0, 255, 255, 200),
                'piercing': piercing,
            }
            bullets.append(bullet)

        elif weapon.weapon_type == WeaponType.MAGIC_LIGHTNING_ROD:
            # 闪电权杖 - 即时命中闪电
            aoe_radius = weapon.special_effects.get('aoe_radius', 30)

            bullet = {
                'type': 'lightning',
                'x': self.center_x + math.cos(angle) * min(distance, weapon.range),
                'y': self.center_y + math.sin(angle) * min(distance, weapon.range),
                'damage': base_damage,
                'radius': aoe_radius,
                'chain_count': 0,  # 如果有闪电链强化
            }
            bullets.append(bullet)

        return bullets

    # 旧方法已移除
# def _create_special_attack(self, weapon: PlayerWeapon, target_x: float, target_y: float) -> List[Dict]:
        """创建特殊效果攻击"""
        bullets = []

        base_damage = weapon.base_damage * self.base_upgrade_multipliers[BaseUpgradeType.DAMAGE]

        if weapon.weapon_type == WeaponType.TECH_MISSILE_LAUNCHER:
            # 导弹发射器 - 追踪导弹
            explosion_radius = weapon.special_effects.get('explosion_radius', 60)

            bullet = {
                'type': 'missile',
                'x': self.center_x,
                'y': self.center_y,
                'target_x': target_x,
                'target_y': target_y,
                'speed': weapon.projectile_speed,
                'damage': base_damage,
                'explosion_radius': explosion_radius,
                'homing': True,
                'texture': weapon.ammo_texture,
            }
            bullets.append(bullet)

        elif weapon.weapon_type == WeaponType.MAGIC_FROST_NOVA:
            # 冰霜新星 - 圆形范围
            aoe_radius = weapon.special_effects.get('aoe_radius', 150)
            slow_percent = weapon.special_effects.get('slow_percent', 40)
            slow_duration = weapon.special_effects.get('slow_duration', 2.0)

            bullet = {
                'type': 'frost_nova',
                'x': self.center_x,
                'y': self.center_y,
                'radius': aoe_radius,
                'damage': base_damage,
                'slow_percent': slow_percent,
                'slow_duration': slow_duration,
                'color': (100, 200, 255, 150),
            }
            bullets.append(bullet)

        elif weapon.weapon_type == WeaponType.TECH_TESLA_COIL:
            # 特斯拉线圈 - 放置电塔
            tower_duration = weapon.special_effects.get('tower_duration', 3.0)
            arc_rate = weapon.special_effects.get('arc_rate', 1.0)
            chain_count = weapon.special_effects.get('chain_count', 3)

            bullet = {
                'type': 'tesla_tower',
                'x': target_x,
                'y': target_y,
                'duration': tower_duration,
                'arc_rate': arc_rate,
                'chain_count': chain_count,
                'damage': base_damage * 0.5,  # 电弧伤害较低
                'radius': weapon.range,
            }
            bullets.append(bullet)

        return bullets

    def _create_weapon_attack(self, weapon: PlayerWeapon, angle: float, distance: float,
                             target_x: float, target_y: float) -> List[Dict]:
        """创建武器攻击（所有武器类型统一处理）"""
        bullets = []

        # 基础伤害计算
        base_damage = weapon.base_damage * self.base_upgrade_multipliers[BaseUpgradeType.DAMAGE]

        # 暴击检查
        crit_rate = self.base_upgrade_multipliers[BaseUpgradeType.CRIT_RATE]
        is_crit = random.random() < crit_rate
        if is_crit:
            base_damage *= self.base_upgrade_multipliers[BaseUpgradeType.CRIT_DAMAGE]

        # 射程加成
        range_mult = self.base_upgrade_multipliers[BaseUpgradeType.RANGE]
        actual_range = weapon.range * range_mult

        # 子弹速度加成
        speed_mult = self.base_upgrade_multipliers[BaseUpgradeType.PROJECTILE_SPEED]
        actual_speed = weapon.projectile_speed * speed_mult

        # 根据武器类型创建不同的攻击
        weapon_type = weapon.weapon_type

        # --- 速射机枪 ---
        if weapon_type == WeaponType.TECH_MACHINE_GUN:
            bullet = {
                'type': 'projectile',
                'x': self.center_x,
                'y': self.center_y,
                'angle': angle,
                'speed': actual_speed,
                'damage': base_damage,
                'range': actual_range,
                'texture': weapon.ammo_texture,
                'size': 8,
                'piercing': 1 if self.special_upgrade_states[SpecialUpgradeType.PIERCING] else 0,
                'homing': self.special_upgrade_states[SpecialUpgradeType.HOMING],
                'crit': is_crit,
                'weapon_type': 'machine_gun',
            }
            bullets.append(bullet)

        # --- 霰弹炮 ---
        elif weapon_type == WeaponType.TECH_SHOTGUN:
            pellet_count = weapon.special_effects.get('pellet_count', 5)
            spread_angle = weapon.special_effects.get('spread_angle', 45)

            for i in range(pellet_count):
                pellet_angle = angle + math.radians((i - pellet_count/2) * spread_angle / pellet_count)
                bullet = {
                    'type': 'projectile',
                    'x': self.center_x,
                    'y': self.center_y,
                    'angle': pellet_angle,
                    'speed': actual_speed * 0.8,
                    'damage': base_damage * 0.6,
                    'range': actual_range * 0.7,
                    'texture': weapon.ammo_texture,
                    'size': 6,
                    'piercing': 0,
                    'homing': False,
                    'crit': is_crit,
                    'weapon_type': 'shotgun',
                }
                bullets.append(bullet)

        # --- 奥术飞弹 ---
        elif weapon_type == WeaponType.MAGIC_ARCANE_MISSILE:
            missile_count = weapon.special_effects.get('missile_count', 3)

            for i in range(missile_count):
                missile_angle = angle + math.radians((i - missile_count/2) * 15)
                bullet = {
                    'type': 'projectile',
                    'x': self.center_x,
                    'y': self.center_y,
                    'angle': missile_angle,
                    'speed': actual_speed,
                    'damage': base_damage,
                    'range': actual_range,
                    'texture': weapon.ammo_texture,
                    'size': 10,
                    'piercing': 0,
                    'homing': True,
                    'crit': is_crit,
                    'weapon_type': 'arcane_missile',
                }
                bullets.append(bullet)

        # --- 激光步枪 ---
        elif weapon_type == WeaponType.TECH_LASER_RIFLE:
            duration = weapon.special_effects.get('duration', 0.2)
            piercing = weapon.special_effects.get('piercing', 99)

            bullet = {
                'type': 'laser',
                'x': self.center_x,
                'y': self.center_y,
                'angle': angle,
                'length': min(distance, actual_range),
                'damage': base_damage,
                'duration': duration,
                'width': 4,
                'color': (0, 255, 255, 200),
                'piercing': piercing,
                'weapon_type': 'laser_rifle',
            }
            bullets.append(bullet)

        # --- 导弹发射器 ---
        elif weapon_type == WeaponType.TECH_MISSILE_LAUNCHER:
            explosion_radius = weapon.special_effects.get('explosion_radius', 60)

            bullet = {
                'type': 'missile',
                'x': self.center_x,
                'y': self.center_y,
                'target_x': target_x,
                'target_y': target_y,
                'speed': actual_speed,
                'damage': base_damage,
                'explosion_radius': explosion_radius,
                'homing': True,
                'texture': weapon.ammo_texture,
                'weapon_type': 'missile_launcher',
            }
            bullets.append(bullet)

        # --- 冰霜新星 ---
        elif weapon_type == WeaponType.MAGIC_FROST_NOVA:
            aoe_radius = weapon.special_effects.get('aoe_radius', 150)
            slow_percent = weapon.special_effects.get('slow_percent', 40)
            slow_duration = weapon.special_effects.get('slow_duration', 2.0)

            bullet = {
                'type': 'frost_nova',
                'x': self.center_x,
                'y': self.center_y,
                'radius': aoe_radius,
                'damage': base_damage,
                'slow_percent': slow_percent,
                'slow_duration': slow_duration,
                'color': (100, 200, 255, 150),
                'weapon_type': 'frost_nova',
            }
            bullets.append(bullet)

        # 其他武器类型类似处理...
        else:
            # 默认投射物
            bullet = {
                'type': 'projectile',
                'x': self.center_x,
                'y': self.center_y,
                'angle': angle,
                'speed': actual_speed,
                'damage': base_damage,
                'range': actual_range,
                'texture': weapon.ammo_texture,
                'size': 8,
                'piercing': 0,
                'homing': False,
                'crit': is_crit,
                'weapon_type': 'default',
            }
            bullets.append(bullet)

        return bullets

    def _apply_special_effects(self, bullets: List[Dict]):
        """应用特殊强化效果到子弹"""
        for bullet in bullets:
            # 穿透弹
            if self.special_upgrade_states[SpecialUpgradeType.PIERCING]:
                if 'piercing' in bullet:
                    bullet['piercing'] = max(bullet['piercing'], 2)

            # 追踪
            if self.special_upgrade_states[SpecialUpgradeType.HOMING] and bullet['type'] == 'projectile':
                bullet['homing'] = True

            # 闪电链
            if self.special_upgrade_states[SpecialUpgradeType.LIGHTNING_CHAIN] and bullet['type'] in ['projectile', 'lightning']:
                bullet['lightning_chain'] = True
                bullet['chain_count'] = 3

    def take_damage(self, dmg: float, trigger_invincible: bool = True) -> float:
        """受到伤害"""
        # 无敌时免疫
        if self._invincible > 0:
            return 0.0

        # 护甲减免
        armor = self.base_upgrade_multipliers[BaseUpgradeType.ARMOR]
        actual_damage = max(1, dmg - armor)

        # 低生命狂暴触发（生命低于30%时，伤害+30%，移速+15%）
        self._low_hp_fury_active = False
        if self.special_upgrade_states[SpecialUpgradeType.LOW_HP_FURY]:
            if self.hp / self.max_hp <= 0.3:
                self._low_hp_fury_active = True
                if not self.special_timers['low_hp_fury']:
                    self.special_timers['low_hp_fury'] = True
                    print("[玩家] 触发低生命狂暴! 伤害+30%，移速+15%")
            else:
                self.special_timers['low_hp_fury'] = False

        # 应用伤害
        self.hp -= actual_damage

        # 触发无敌时间
        if trigger_invincible:
            self._invincible = 0.5

        # 检查死亡
        if self.hp <= 0:
            self.hp = 0

        return actual_damage

    def heal(self, amount: float):
        """治疗（死亡状态下不接受治疗）"""
        if self.hp <= 0:
            return
        self.hp = min(self.max_hp, self.hp + amount)

    def add_exp(self, amount: int) -> bool:
        """添加经验"""
        exp_mult = self.base_upgrade_multipliers[BaseUpgradeType.EXP_GAIN]
        actual_amount = int(amount * exp_mult)

        self.exp += actual_amount
        if self.exp >= self.exp_to_next:
            self.exp -= self.exp_to_next
            self.level += 1
            self.exp_to_next = int(C.PLAYER_EXP_TO_LEVEL * (1.0 + self.level * 0.25))
            # 升级获得1强化点
            if not hasattr(self, 'skill_points'):
                self.skill_points = 0
            self.skill_points += 1
            return True
        return False

    def on_kill(self):
        """击杀敌人时的效果"""
        # 击杀回复
        heal_amount = self.base_upgrade_multipliers[BaseUpgradeType.KILL_HEAL]
        if heal_amount > 0:
            self.heal(heal_amount)

        # [击杀爆炸已删除]

    def apply_base_upgrade(self, upgrade_type: BaseUpgradeType):
        """应用基础强化"""
        if upgrade_type == BaseUpgradeType.DAMAGE:
            self.base_upgrade_multipliers[BaseUpgradeType.DAMAGE] += 0.1  # +10%
            self.attr_damage = self.base_upgrade_multipliers.get(BaseUpgradeType.DAMAGE, 0) * 10  # 转换倍数为等级
        elif upgrade_type == BaseUpgradeType.ATTACK_SPEED:
            self.base_upgrade_multipliers[BaseUpgradeType.ATTACK_SPEED] *= 0.92  # -8%
            self.attr_attack_speed = self.base_upgrade_multipliers.get(BaseUpgradeType.ATTACK_SPEED, 0) * 10
        # elif upgrade_type == BaseUpgradeType.RANGE:              # [已删除射程强化]
        #     self.base_upgrade_multipliers[BaseUpgradeType.RANGE] += 0.2
        # elif upgrade_type == BaseUpgradeType.PROJECTILE_SPEED:    # [已删除弹道速度强化]
        #     self.base_upgrade_multipliers[BaseUpgradeType.PROJECTILE_SPEED] += 0.15
        elif upgrade_type == BaseUpgradeType.CRIT_RATE:
            self.base_upgrade_multipliers[BaseUpgradeType.CRIT_RATE] += 0.05  # +5%
            self.attr_crit_rate = self.base_upgrade_multipliers.get(BaseUpgradeType.CRIT_RATE, 0) * 10
        elif upgrade_type == BaseUpgradeType.CRIT_DAMAGE:
            self.base_upgrade_multipliers[BaseUpgradeType.CRIT_DAMAGE] += 0.2  # +20%
            self.attr_crit_damage = self.base_upgrade_multipliers.get(BaseUpgradeType.CRIT_DAMAGE, 0) * 10
        elif upgrade_type == BaseUpgradeType.MAX_HEALTH:
            self.max_hp += 15
            self.hp += 15
        elif upgrade_type == BaseUpgradeType.ARMOR:
            self.base_upgrade_multipliers[BaseUpgradeType.ARMOR] += 1
        elif upgrade_type == BaseUpgradeType.MOVE_SPEED:
            self.base_upgrade_multipliers[BaseUpgradeType.MOVE_SPEED] += 0.08  # +8%
            self.attr_move_speed = self.base_upgrade_multipliers.get(BaseUpgradeType.MOVE_SPEED, 0) * 10
        elif upgrade_type == BaseUpgradeType.HEALTH_REGEN:
            self.base_upgrade_multipliers[BaseUpgradeType.HEALTH_REGEN] += 0.5  # +0.5/秒
            self.hp_regen = self.base_upgrade_multipliers.get(BaseUpgradeType.HEALTH_REGEN, 0)
        elif upgrade_type == BaseUpgradeType.EXP_GAIN:
            self.base_upgrade_multipliers[BaseUpgradeType.EXP_GAIN] += 0.1  # +10%
            self.exp_multiplier = 1.0 + self.base_upgrade_multipliers.get(BaseUpgradeType.EXP_GAIN, 0)
        elif upgrade_type == BaseUpgradeType.KILL_HEAL:
            self.base_upgrade_multipliers[BaseUpgradeType.KILL_HEAL] += 2.0  # +2生命
            self.kill_heal = self.base_upgrade_multipliers.get(BaseUpgradeType.KILL_HEAL, 0)

    def apply_special_upgrade(self, upgrade_type: SpecialUpgradeType):
        """应用特殊强化"""
        self.special_upgrade_states[upgrade_type] = True

        if upgrade_type == SpecialUpgradeType.BULLET_SHIELD:
            self.special_timers['bullet_shield'] = 10.0
            print("[REWARD] 弹幕护体已激活！每10秒清除周围子弹")

        elif upgrade_type == SpecialUpgradeType.EXP_MAGNET:
            self.special_timers['exp_magnet'] = 5.0
            self.exp_magnet_timer = 0.0
            print("[REWARD] 经验磁铁已激活！每5秒自动拾取全屏经验球")

        elif upgrade_type == SpecialUpgradeType.BOSS_HUNTER:
            self.boss_damage_multiplier = 1.25
            print("[REWARD] 精英猎手已激活！对Boss伤害+25%")

        elif upgrade_type == SpecialUpgradeType.LIFE_STEAL:
            self.life_steal_rate = 0.02
            print("[REWARD] 吸血已激活！造成伤害的2%转化为生命")

        elif upgrade_type == SpecialUpgradeType.LIGHTNING_CHAIN:
            print("[REWARD] 闪电链已激活！子弹15%概率跳跃3个敌人")

        elif upgrade_type == SpecialUpgradeType.PIERCING:
            print("[REWARD] 穿透弹已激活！子弹可穿透2个敌人")

        # elif upgrade_type == SpecialUpgradeType.KILL_EXPLOSION:  # [已删除]
        #     print("[REWARD] 击杀爆炸已激活！")

        elif upgrade_type == SpecialUpgradeType.LOW_HP_FURY:
            print("[REWARD] 残血狂暴已激活！生命低于30%时伤害+30%，移速+15%")


        # 初始化狂暴状态
        if not hasattr(self, '_low_hp_fury_active'):
            self._low_hp_fury_active = False

    def on_enemy_damaged(self, damage: float, enemy=None, is_boss: bool = False):
        """敌人受到伤害时调用（由 game.py 碰撞检测调用）"""
        # 吸血: 造成伤害的2%转化为生命回复
        if self.special_upgrade_states[SpecialUpgradeType.LIFE_STEAL]:
            heal = damage * 0.02
            if heal > 0:
                self.heal(heal)

    def on_enemy_killed_at(self, x: float, y: float):
        """记录敌人死亡位置（用于击杀爆炸）"""
        self._last_kill_x = x
        self._last_kill_y = y

    def _trigger_kill_explosion(self, x: float, y: float):
        """触发击杀爆炸效果"""
        if hasattr(self, '_game_ref') and self._game_ref:
            nova = {
                'type': 'explosion',
                'x': x,
                'y': y,
                'radius': 60,
                'damage': 0,
                'color': (255, 100, 0),
                'duration': 0.3,
                'is_kill_explosion': True,
            }
            if hasattr(self._game_ref, 'novas'):
                self._game_ref.novas.append(nova)

    def update_special_effects(self, dt: float, game):
        """每帧更新特殊强化效果"""
        # 弹幕护体: 每10秒触发清除子弹脉冲
        if self.special_upgrade_states[SpecialUpgradeType.BULLET_SHIELD]:
            self.special_timers['bullet_shield'] -= dt
            if self.special_timers['bullet_shield'] <= 0:
                self.special_timers['bullet_shield'] = 10.0
                if hasattr(game, 'novas'):
                    nova = {
                        'type': 'pulse',
                        'x': self.center_x,
                        'y': self.center_y,
                        'radius': 0,
                        'max_radius': 150,
                        'duration': 0.5,
                        'is_bullet_shield': True,
                        'color': (0, 200, 255),
                    }
                    game.novas.append(nova)
                print("[玩家] 弹幕护体触发！清除周围子弹")

        # 经验磁铁: 每5秒拾取全屏经验球
        if self.special_upgrade_states[SpecialUpgradeType.EXP_MAGNET]:
            self.special_timers['exp_magnet'] -= dt
            if self.special_timers['exp_magnet'] <= 0:
                self.special_timers['exp_magnet'] = 5.0
                if hasattr(game, '_collect_all_exp_orbs'):
                    game._collect_all_exp_orbs()
                print("[玩家] 经验磁铁触发！拾取全屏经验球")

    def get_damage_multiplier(self) -> float:
        """获取当前伤害倍率（考虑低血狂暴等）"""
        mult = 1.0
        if getattr(self, '_low_hp_fury_active', False):
            mult *= 1.3
        return mult

    def get_speed_multiplier(self) -> float:
        """获取当前移速倍率（考虑低血狂暴等）"""
        base = self.base_upgrade_multipliers[BaseUpgradeType.MOVE_SPEED]
        if getattr(self, '_low_hp_fury_active', False):
            return base * 1.15
        return base

    def draw(self):
        """绘制玩家"""
        # 先绘制贴图（arcade 3.x Sprite没有draw方法，用arcade.draw_sprite）
        arcade.draw_sprite(self)

        # 绘制特殊效果
        self._draw_special_effects()

    def _draw_weapon_indicator(self):
        """绘制武器指示器（显示所有装备武器）"""
        # 固定在屏幕正上方中间，避免与血量UI重叠
        total_width = 4 * 60  # 4个装备格，每个间隔60像素
        slot_x = C.SCREEN_WIDTH // 2 - total_width // 2 + 30  # 居中
        slot_y = C.SCREEN_HEIGHT - 100  # 屏幕顶部

        for i in range(4):
            weapon = self.equipped_weapons[i]

            # 槽背景（所有装备的槽都高亮）
            if weapon:
                color = arcade.color.GOLD
            else:
                color = arcade.color.GRAY

            arcade.draw_lbwh_rectangle_filled(
                slot_x + i * 60, slot_y,
                50, 50, color
            )

            # 武器图标或文字
            if weapon:
                text = weapon.name[:2]
                arcade.draw_text(
                    text, slot_x + i * 60, slot_y,
                    arcade.color.BLACK, 12,
                    anchor_x="center", anchor_y="center"
                )

                # 冷却条
                if weapon.cooldown > 0:
                    cd_percent = weapon.cooldown / weapon.attack_interval
                    bar_width = 40 * (1 - cd_percent)
                    # arcade 3.x: draw_lbwh_rectangle_filled(left, bottom, width, height)
                    arcade.draw_lbwh_rectangle_filled(
                        slot_x + i * 60 - bar_width / 2, slot_y - 25 - 2,
                        bar_width, 4,
                        arcade.color.GREEN
                    )
            else:
                arcade.draw_text(
                    "空", slot_x + i * 60, slot_y,
                    arcade.color.BLACK, 12,
                    anchor_x="center", anchor_y="center"
                )

        # 显示"所有武器同时攻击"
        info_y = slot_y - 40
        arcade.draw_text(
            "所有武器同时攻击",
            slot_x, info_y,
            arcade.color.WHITE, 14
        )

    def _draw_weapon_icons(self):
        """显示武器状态信息（冷却条等）"""
        # 暂时为空，因为玩家已经有形象了
        pass

    def _draw_special_effects(self):
        """绘制特殊效果"""
        # 无敌闪烁
        if self._invincible > 0:
            alpha = int(128 + 127 * math.sin(self._invincible * 20))
            self.color = (self.color[0], self.color[1], self.color[2], alpha)
        else:
            self.color = arcade.color.ELECTRIC_BLUE

        # 子弹护盾效果
        if self.special_timers['bullet_shield'] > 0:
            shield_alpha = int(100 + 100 * math.sin(self.special_timers['bullet_shield'] * 10))
            arcade.draw_circle_outline(
                self.center_x, self.center_y,
                C.PLAYER_SIZE + 10,
                (100, 200, 255, shield_alpha),
                3
            )

# 测试代码（已注释）
# if __name__ == "__main__":
#     print("新玩家类测试...")
# 
#     # 模拟背包
#     class MockBackpack:
#         def __init__(self):
#             self.weapon_slots = [None] * 4
# 
#     backpack = MockBackpack()
#     player = NewPlayer(400, 300, backpack)
# 
#     print(f"玩家创建: HP={player.hp}/{player.max_hp}, 速度={player.speed}")
#     print(f"装备武器: {[w.name if w else '空' for w in player.equipped_weapons]}")
# 
#     # 测试武器切换
#     player.switch_weapon(0)
#     print(f"当前武器: {player.get_active_weapon()}")
# 
#     # 测试攻击
#     bullets = player.try_attack(500, 300)
#     print(f"生成子弹: {len(bullets)}个")
# 
#     print("测试完成")

    # ============================================================
    # 武器系统
    # ============================================================
    
    def _sync_equipped_weapons(self):
        """从背包的 weapon_slots 同步到 equipped_weapons"""
        if not hasattr(self, 'backpack') or not self.backpack:
            return
        if not hasattr(self, 'equipped_weapons'):
            self.equipped_weapons = [None] * 4
        
        # 遍历 weapon_slots，将 BackpackItem 转换为 PlayerWeaponInstance
        weapon_slots = getattr(self.backpack, 'weapon_slots', [])
        for i in range(min(len(weapon_slots), len(self.equipped_weapons))):
            slot_item = weapon_slots[i]
            existing = self.equipped_weapons[i]
            
            if slot_item is None:
                # 武器槽空了 -> 清空 equipped_weapons
                if existing is not None:
                    self.equipped_weapons[i] = None
                continue
            
            if slot_item.item_type != ItemType.WEAPON:
                continue
            
            # 获取武器类型
            weapon_type = slot_item.data.weapon_type
            
            if existing is not None and existing.weapon_type == weapon_type:
                # 已经同步过了，跳过
                continue
            
            # 创建 PlayerWeaponInstance（延迟导入避免循环引用）
            from entities.new_player import PlayerWeaponInstance as _PWI
            new_weapon = _PWI(weapon_type)
            self.equipped_weapons[i] = new_weapon
            print(f"[SYNC] 武器槽 {i}: {slot_item.name} 同步到 equipped_weapons")
    
    def add_weapon(self, weapon_type: 'WeaponType'):
        """添加武器到装备列表"""
        # 初始化装备列表（4槽位设计）
        if not hasattr(self, 'equipped_weapons') or self.equipped_weapons is None:
            self.equipped_weapons = [None, None, None, None]
        
        # 检查是否已拥有
        for w in self.equipped_weapons:
            if w is None:
                continue
            if w.weapon_type == weapon_type:
                return  # 已有该武器
        
        # 找到第一个空槽位
        for i in range(len(self.equipped_weapons)):
            if self.equipped_weapons[i] is None:
                weapon = PlayerWeaponInstance(weapon_type)
                self.equipped_weapons[i] = weapon
                weapon.equipped = True
                return
        
        # 装备栏满了，放入背包
        if not hasattr(self, 'backpack_weapons'):
            self.backpack_weapons = []
        weapon = PlayerWeaponInstance(weapon_type)
        self.backpack_weapons.append(weapon)
        weapon.equipped = False

    def equip_weapon(self, weapon_index: int):
        """从背包装备武器到武器栏"""
        if not hasattr(self, 'backpack_weapons') or not self.backpack_weapons:
            return
        if weapon_index >= len(self.backpack_weapons):
            return
        if len(self.equipped_weapons) >= 4:
            return  # 武器栏已满
        
        weapon = self.backpack_weapons.pop(weapon_index)
        weapon.equipped = True
        self.equipped_weapons.append(weapon)
    
    def unequip_weapon(self, weapon_index: int):
        """卸下武器到背包"""
        if weapon_index >= len(self.equipped_weapons):
            return
        
        weapon = self.equipped_weapons.pop(weapon_index)
        weapon.equipped = False
        
        if not hasattr(self, 'backpack_weapons'):
            self.backpack_weapons = []
        self.backpack_weapons.append(weapon)
    
    def get_weapon_count(self) -> int:
        """获取已装备武器数量"""
        return len(getattr(self, 'equipped_weapons', []))
    
    def has_weapon(self, weapon_type: 'WeaponType') -> bool:
        """检查是否拥有某武器"""
        if hasattr(self, 'equipped_weapons'):
            for w in self.equipped_weapons:
                if w.weapon_type == weapon_type:
                    return True
        if hasattr(self, 'backpack_weapons'):
            for w in self.backpack_weapons:
                if w.weapon_type == weapon_type:
                    return True
        return False
    
    # ============================================================
    # 强化系统
    # ============================================================
    
    def add_upgrade(self, upgrade_type: 'BaseUpgradeType', level: int = 1):
        """添加基础强化"""
        if not hasattr(self, 'upgrade_levels'):
            self.upgrade_levels = {}
        
        current = self.upgrade_levels.get(upgrade_type, 0)
        self.upgrade_levels[upgrade_type] = current + level
        
        # 应用效果
        self._apply_base_upgrade(upgrade_type, current + level)
    
    def add_special_upgrade(self, upgrade_type: 'SpecialUpgradeType'):
        """添加特殊强化"""
        if not hasattr(self, 'special_upgrades'):
            self.special_upgrades = set()
        
        self.special_upgrades.add(upgrade_type)
        
        # 应用效果
        self._apply_special_upgrade(upgrade_type)
    
    def get_attribute(self, attr_name: str, default: float = 0) -> float:
        """获取属性值"""
        return getattr(self, f'attr_{attr_name}', default)
    
    def _apply_base_upgrade(self, upgrade_type: 'BaseUpgradeType', level: int):
        """应用基础强化效果"""
        from upgrade_system_new import get_upgrade_option_generator
        from utils.enums import BaseUpgradeType as BUT
        
        # 获取升级选项
        generator = get_upgrade_option_generator()
        option = generator.get_option_by_type(ItemType.BASE_UPGRADE, upgrade_type)
        
        # 如果没有找到选项，使用默认值
        if not option:
            print(f"[WARN] 未找到基础强化定义: {upgrade_type}")
            # 使用基于等级的默认值
            value = level * 0.1  # 默认每级增加10%效果
        else:
            # 根据等级计算值（简单线性增长）
            value = level * 0.1  # 每级增加10%效果
        
        if upgrade_type == BUT.DAMAGE:
            self.attr_damage = value
        elif upgrade_type == BUT.ATTACK_SPEED:
            self.attr_attack_speed = value
        elif upgrade_type == BUT.RANGE:
            self.attr_range = value
        elif upgrade_type == BUT.PROJECTILE_SPEED:
            self.attr_projectile_speed = value
        elif upgrade_type == BUT.CRIT_RATE:
            self.attr_crit_rate = value
        elif upgrade_type == BUT.CRIT_DAMAGE:
            self.attr_crit_damage = value
        elif upgrade_type == BUT.MAX_HEALTH:
            old_max = getattr(self, 'max_hp', 100)
            self.max_hp = int(100 + value)
            self.hp = min(self.hp, self.max_hp)  # 恢复后不超过最大值
        elif upgrade_type == BUT.ARMOR:
            self.armor = int(value)
        elif upgrade_type == BUT.MOVE_SPEED:
            self.attr_move_speed = value
        elif upgrade_type == BUT.HEALTH_REGEN:
            self.hp_regen = value
        elif upgrade_type == BUT.EXP_GAIN:
            self.exp_multiplier = 1.0 + value
        elif upgrade_type == BUT.KILL_HEAL:
            self.kill_heal = value
    
    def _apply_special_upgrade(self, upgrade_type: 'SpecialUpgradeType'):
        """应用特殊强化效果"""
        from utils.enums import SpecialUpgradeType as SUT
        
        if upgrade_type == SUT.PIERCING:
            self.piercing_count = 2
        elif upgrade_type == SUT.RICOCHET:
            self.ricochet_count = 2
        elif upgrade_type == SUT.HOMING:
            self.homing_enabled = True
        elif upgrade_type == SUT.LIFE_STEAL:
            self.life_steal_rate = 0.02
        elif upgrade_type == SUT.REBIRTH:
            self.rebirth_available = True
        elif upgrade_type == SUT.KILL_EXPLOSION:
            self.kill_explosion_enabled = True
        elif upgrade_type == SUT.BULLET_SHIELD:
            self.bullet_shield_enabled = True
            self.bullet_shield_timer = 0
        elif upgrade_type == SUT.BOSS_HUNTER:
            self.boss_damage_bonus = 0.25
        elif upgrade_type == SUT.LOW_HP_FURY:
            self.low_hp_fury_enabled = True
        elif upgrade_type == SUT.EXP_MAGNET:
            self.exp_magnet_enabled = True
        elif upgrade_type == SUT.LIGHTNING_CHAIN:
            self.lightning_chain_enabled = True
            self.lightning_chain_prob = 0.15
            self.lightning_chain_count = 3

    # ============================================================
    # 武器攻击
    # ============================================================
    
    def fire_weapons(self, mouse_x: float, mouse_y: float, game) -> dict:
        """执行所有武器攻击，返回攻击结果"""
        import math
        
        # 冷却检查：无武器时的普通攻击冷却
        if not hasattr(self, 'normal_attack_cooldown'):
            self.normal_attack_cooldown = 0.0
        
        # 递减所有冷却
        self.normal_attack_cooldown = max(0, self.normal_attack_cooldown - (1/60))
        for weapon in (getattr(self, 'equipped_weapons', None) or []):
            if weapon:
                weapon.update(1/60)
        
        result = {
            'bullets': [],
            'lasers': [],
            'effects': [],
            'towers': [],
            'clouds': [],
        }
        
        # 先同步：从 weapon_slots 同步到 equipped_weapons
        self._sync_equipped_weapons()
        
        # 再检查是否有实际武器
        has_weapon = False
        if hasattr(self, 'equipped_weapons') and self.equipped_weapons:
            for weapon in self.equipped_weapons:
                if weapon is not None:
                    has_weapon = True
                    break
        
        # 调试：打印 equipped_weapons 状态
        if hasattr(self, 'equipped_weapons'):
            equipped_names = [w.name if w else '空' for w in self.equipped_weapons]
        else:
            equipped_names = 'N/A'
        print(f"[FIRE] has_weapon={has_weapon}, equipped={equipped_names}")
        
        # 完整调试

        if not has_weapon:
            # 检查普通攻击冷却
            if getattr(self, 'normal_attack_cooldown', 0) > 0:
                return result  # 冷却中，不发射
            print("[FIRE] 没有武器，发射普通子弹")
        else:
            for w in self.equipped_weapons:
                if w:
                    print(f"[FIRE] 武器: {w.name}, cooldown={w.cooldown:.3f}, interval={w.attack_interval:.3f}")
        
        if has_weapon:
            # 有武器，使用武器攻击
            from managers.weapon_implementations import execute_weapon_attack
            from utils.enums import WeaponType
            
            for weapon in self.equipped_weapons:
                if weapon is not None and (weapon.cooldown <= 0 or (weapon.weapon_type == WeaponType.TECH_RAILGUN and getattr(self, '_railgun_charging', False))):
                    # 圣光之锤弹药限制：必须等上一个锤子返回
                    if weapon.weapon_type == WeaponType.MAGIC_HOLY_HAMMER:
                        if self._holy_hammer_active:
                            continue  # 跳过，不发射
                    
                    attack_result = execute_weapon_attack(weapon.weapon_type, self, mouse_x, mouse_y, game)
                    
                    # 标记圣光之锤已发射
                    if weapon.weapon_type == WeaponType.MAGIC_HOLY_HAMMER:
                        self._holy_hammer_active = True
                    
                    if attack_result.bullets:
                        result['bullets'].extend(attack_result.bullets)
                    if attack_result.lasers:
                        result['lasers'].extend(attack_result.lasers)
                    if attack_result.effects:
                        result['effects'].extend(attack_result.effects)
                    if attack_result.towers:
                        result['towers'].extend(attack_result.towers)
                    if attack_result.clouds:
                        result['clouds'].extend(attack_result.clouds)
                    
                    # 设置冷却
                    weapon.cooldown = weapon.attack_interval
        else:
            # 没有武器，发射普通子弹（立即发射）
            angle = math.degrees(math.atan2(mouse_y - self.center_y, mouse_x - self.center_x))
            
            # 计算伤害（受火力强化加成）
            damage = 5.0 * (1 + self.get_attribute('damage', 0) * 0.1)
            
            bullet = {
                'type': 'bullet',
                'x': self.center_x,
                'y': self.center_y,
                'vx': math.cos(math.radians(angle)) * 400,
                'vy': math.sin(math.radians(angle)) * 400,
                'damage': damage,
                'range': 500,
                'distance_traveled': 0,
                'piercing': 0,
                'homing': False,
                'homing_strength': 0.0,
                'color': (255, 255, 100),
                'size': 4.0,
            }
            result['bullets'].append(bullet)
            print("[NORMAL BULLET] 发射普通子弹")
            
            # 设置冷却（每秒3发 = 0.33秒间隔）
            self.normal_attack_cooldown = 0.33
        
        return result

class PlayerWeaponInstance:
    """玩家武器实例"""
    
    def __init__(self, weapon_type: 'WeaponType'):
        from managers.weapon_definitions import get_weapon_definition
        
        self.weapon_type = weapon_type
        self.definition = get_weapon_definition(weapon_type)
        self.cooldown = 0.0
        self.level = 1
        self.equipped = False
    
    @property
    def name(self):
        return self.definition.name
    
    @property
    def base_damage(self):
        return self.definition.base_damage
    
    @property
    def attack_interval(self):
        return self.definition.attack_interval
    
    @property
    def projectile_speed(self):
        return self.definition.projectile_speed
    
    @property
    def range(self):
        return self.definition.range
    
    def update(self, dt: float):
        """更新冷却和位置"""
        # 更新位置
        if hasattr(self, 'velocity_x') and hasattr(self, 'velocity_y'):
            self.center_x += self.velocity_x * dt
            self.center_y += self.velocity_y * dt
            
            # 边界检查
            if hasattr(self, 'game_window'):
                if self.center_x < 0:
                    self.center_x = 0
                elif self.center_x > self.game_window.width:
                    self.center_x = self.game_window.width
                if self.center_y < 0:
                    self.center_y = 0
                elif self.center_y > self.game_window.height:
                    self.center_y = self.game_window.height
        
        # 更新冷却
        if self.cooldown > 0:
            self.cooldown = max(0, self.cooldown - dt)