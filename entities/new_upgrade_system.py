# -*- coding: utf-8 -*-
"""
Dragon's Tail - 全新升级系统（武器+强化）
支持16种武器（8科技+8魔法）和23种强化（12基础+11特殊）
包含背包系统（30格）和武器槽（4个）
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
import random
import math
from typing import List, Dict, Optional, Tuple, Set
import arcade

from utils import config as C

# ===== 枚举定义 =====

class WeaponCategory(Enum):
    """武器分类"""
    TECH = "科技"  # 科技侧武器
    MAGIC = "魔法" # 魔法侧武器

class WeaponType(Enum):
    """武器类型枚举"""
    # 科技侧武器
    TECH_MACHINE_GUN = "速射机枪"      # 1. 速射机枪
    TECH_SHOTGUN = "霰弹炮"           # 2. 霰弹炮
    TECH_LASER_RIFLE = "激光步枪"      # 3. 激光步枪
    TECH_MISSILE_LAUNCHER = "导弹发射器" # 4. 导弹发射器
    TECH_RAILGUN = "电磁炮"           # 5. 电磁炮
    TECH_FLAMETHROWER = "火焰喷射器"   # 6. 火焰喷射器
    TECH_GAUSS_RIFLE = "高斯步枪"      # 7. 高斯步枪
    TECH_TESLA_COIL = "特斯拉线圈"     # 8. 特斯拉线圈
    
    # 魔法侧武器
    MAGIC_ARCANE_MISSILE = "奥术飞弹"  # 1. 奥术飞弹
    MAGIC_FIREBALL_STAFF = "火球法杖"  # 2. 火球法杖
    MAGIC_FROST_NOVA = "冰霜新星"      # 3. 冰霜新星
    MAGIC_LIGHTNING_ROD = "闪电权杖"   # 4. 闪电权杖
    MAGIC_HOLY_HAMMER = "圣光之锤"     # 5. 圣光之锤
    MAGIC_POISON_STAFF = "毒雾法杖"    # 6. 毒雾法杖
    MAGIC_TIME_SPHERE = "时空法球"     # 7. 时空法球
    MAGIC_VAMPIRE_SCYTHE = "吸血镰刀"  # 8. 吸血镰刀

class UpgradeType(Enum):
    """强化类型枚举"""
    # 基础强化（可堆叠）
    FIREPOWER = "火力"           # 子弹伤害 +10%
    FIRERATE = "射速"           # 攻击间隔 -8%
    RANGE = "射程"             # 子弹飞行距离 +20%
    PROJECTILE_SPEED = "弹道速度" # 子弹速度 +15%
    CRIT_RATE = "暴击率"        # 暴击率 +5%
    CRIT_DAMAGE = "暴击伤害"     # 暴击伤害 +20%
    MAX_HEALTH = "生命上限"      # 最大生命 +15
    ARMOR = "护甲"             # 受到伤害 -1（最低1）
    MOVE_SPEED = "移动速度"      # 移速 +8%
    EXP_GAIN = "经验获取"        # 经验 +10%
    HEALTH_REGEN = "生命恢复"    # 每秒回复0.5生命
    KILL_HEAL = "击杀回血"       # 击杀敌人回复2生命
    
    # 特殊效果强化（唯一）
    PIERCING = "穿透弹"         # 子弹可穿透2个敌人
    RICOCHET = "弹射"          # 子弹碰到墙壁可反弹2次
    HOMING = "追踪弹"          # 子弹获得微弱追踪能力
    LIFE_STEAL = "吸血"        # 造成伤害的2%转化为生命回复
    KILL_EXPLOSION = "击杀爆炸" # 击杀敌人时触发小范围爆炸
    CHAIN_LIGHTNING = "闪电链"  # 子弹有15%概率触发闪电链
    BULLET_SHIELD = "弹幕护体"  # 每10秒自动释放一圈清除子弹的脉冲
    BERSERK = "残血狂暴"        # 生命低于30%时，伤害+30%，移速+15%
    REVIVE = "重生"            # 死亡后复活一次，回复50%生命
    BOSS_HUNTER = "精英猎手"    # Boss伤害+25%
    EXP_MAGNET = "经验磁铁"     # 自动拾取全屏经验球，每5秒触发一次

class Rarity(Enum):
    """稀有度"""
    COMMON = "普通"      # 白色
    UNCOMMON = "稀有"    # 绿色
    RARE = "史诗"       # 蓝色
    EPIC = "传说"       # 紫色
    LEGENDARY = "神话"  # 橙色

# ===== 数据结构 =====

@dataclass
class Weapon:
    """武器数据"""
    weapon_type: WeaponType
    name: str
    description: str
    category: WeaponCategory
    texture_path: str  # 武器贴图路径
    ammo_texture_path: str  # 弹药贴图路径
    
    # 攻击属性
    damage: float  # 基础伤害
    fire_rate: float  # 攻击间隔（秒）
    projectile_speed: float  # 弹道速度
    range: float  # 射程
    
    # 特殊属性
    special_effect: str  # 特殊效果描述
    rarity: Rarity
    
    # 当前等级
    level: int = 1
    max_level: int = 5  # 武器最高可升级到5级
    
    # 升级效果（每级提升）
    damage_per_level: float = 0.0
    fire_rate_per_level: float = 0.0
    projectile_speed_per_level: float = 0.0
    range_per_level: float = 0.0
    
    def upgrade(self):
        """升级武器"""
        if self.level < self.max_level:
            self.level += 1
            self.damage += self.damage_per_level
            self.fire_rate = max(0.05, self.fire_rate - self.fire_rate_per_level)
            self.projectile_speed += self.projectile_speed_per_level
            self.range += self.range_per_level
    
    def get_current_stats(self) -> Dict[str, float]:
        """获取当前武器属性"""
        return {
            "damage": self.damage,
            "fire_rate": self.fire_rate,
            "projectile_speed": self.projectile_speed,
            "range": self.range,
            "level": self.level
        }

@dataclass
class Upgrade:
    """强化数据"""
    upgrade_type: UpgradeType
    name: str
    description: str
    rarity: Rarity
    
    # 基础强化属性
    value: float  # 强化数值
    max_level: int  # 最大堆叠等级
    current_level: int = 1  # 当前等级
    
    # 特殊强化属性
    is_unique: bool = False  # 是否为唯一强化
    
    def apply(self, player):
        """应用强化到玩家"""
        # 基础强化
        if self.upgrade_type == UpgradeType.FIREPOWER:
            player.damage_mult *= (1 + self.value)
        elif self.upgrade_type == UpgradeType.FIRERATE:
            player.fire_rate_mult *= (1 - self.value)
        elif self.upgrade_type == UpgradeType.RANGE:
            player.range_mult *= (1 + self.value)
        elif self.upgrade_type == UpgradeType.PROJECTILE_SPEED:
            player.projectile_speed_mult *= (1 + self.value)
        elif self.upgrade_type == UpgradeType.CRIT_RATE:
            player.crit_chance += self.value
        elif self.upgrade_type == UpgradeType.CRIT_DAMAGE:
            player.crit_damage_mult *= (1 + self.value)
        elif self.upgrade_type == UpgradeType.MAX_HEALTH:
            player.max_hp += int(self.value)
            player.hp = min(player.hp + int(self.value), player.max_hp)
        elif self.upgrade_type == UpgradeType.ARMOR:
            player.armor += int(self.value)
        elif self.upgrade_type == UpgradeType.MOVE_SPEED:
            player.speed_mult *= (1 + self.value)
        elif self.upgrade_type == UpgradeType.EXP_GAIN:
            player.exp_gain_mult *= (1 + self.value)
        elif self.upgrade_type == UpgradeType.HEALTH_REGEN:
            player.health_regen += self.value
        elif self.upgrade_type == UpgradeType.KILL_HEAL:
            player.kill_heal += self.value
        
        # 特殊强化
        elif self.upgrade_type == UpgradeType.PIERCING:
            player.piercing += 2
        elif self.upgrade_type == UpgradeType.RICOCHET:
            player.ricochet_count = 2
        elif self.upgrade_type == UpgradeType.HOMING:
            player.homing_strength = 0.3
        elif self.upgrade_type == UpgradeType.LIFE_STEAL:
            player.life_steal = 0.02
        elif self.upgrade_type == UpgradeType.KILL_EXPLOSION:
            player.kill_explosion = True
        elif self.upgrade_type == UpgradeType.CHAIN_LIGHTNING:
            player.chain_lightning_chance = 0.15
            player.chain_lightning_jumps = 3
        elif self.upgrade_type == UpgradeType.BULLET_SHIELD:
            player.bullet_shield_interval = 10.0
        elif self.upgrade_type == UpgradeType.BERSERK:
            player.berserk_threshold = 0.3
            player.berserk_damage_mult = 1.3
            player.berserk_speed_mult = 1.15
        elif self.upgrade_type == UpgradeType.REVIVE:
            player.has_revive = True
        elif self.upgrade_type == UpgradeType.BOSS_HUNTER:
            player.boss_damage_mult = 1.25
        elif self.upgrade_type == UpgradeType.EXP_MAGNET:
            player.exp_magnet_interval = 5.0
    
    def upgrade_level(self):
        """升级强化等级"""
        if not self.is_unique and self.current_level < self.max_level:
            self.current_level += 1
            return True
        return False

@dataclass
class PlayerInventory:
    """玩家背包系统"""
    max_slots: int = 30  # 最大背包格数
    weapon_slots: int = 4  # 武器槽数量
    
    # 背包内容
    weapons: List[Weapon] = field(default_factory=list)  # 所有获得的武器
    equipped_weapons: List[Weapon] = field(default_factory=list)  # 装备的武器（最多4个）
    
    # 强化内容
    base_upgrades: Dict[UpgradeType, Upgrade] = field(default_factory=dict)  # 基础强化
    special_upgrades: Set[UpgradeType] = field(default_factory=set)  # 特殊强化
    
    def add_weapon(self, weapon: Weapon) -> bool:
        """添加武器到背包"""
        if len(self.weapons) >= self.max_slots:
            return False
        self.weapons.append(weapon)
        return True
    
    def equip_weapon(self, weapon_index: int, slot_index: int) -> bool:
        """装备武器到指定槽位"""
        if weapon_index < 0 or weapon_index >= len(self.weapons):
            return False
        if slot_index < 0 or slot_index >= self.weapon_slots:
            return False
        
        # 如果槽位已有武器，先卸下
        if slot_index < len(self.equipped_weapons):
            self.equipped_weapons[slot_index] = self.weapons[weapon_index]
        else:
            # 扩展装备列表
            while len(self.equipped_weapons) <= slot_index:
                self.equipped_weapons.append(None)
            self.equipped_weapons[slot_index] = self.weapons[weapon_index]
        
        return True
    
    def unequip_weapon(self, slot_index: int) -> bool:
        """卸下指定槽位的武器"""
        if slot_index < 0 or slot_index >= len(self.equipped_weapons):
            return False
        self.equipped_weapons[slot_index] = None
        return True
    
    def add_upgrade(self, upgrade: Upgrade) -> bool:
        """添加强化"""
        if upgrade.is_unique:
            # 特殊强化：唯一性检查
            if upgrade.upgrade_type in self.special_upgrades:
                return False
            self.special_upgrades.add(upgrade.upgrade_type)
        else:
            # 基础强化：升级或添加
            if upgrade.upgrade_type in self.base_upgrades:
                return self.base_upgrades[upgrade.upgrade_type].upgrade_level()
            else:
                self.base_upgrades[upgrade.upgrade_type] = upgrade
        
        return True
    
    def get_upgrade_level(self, upgrade_type: UpgradeType) -> int:
        """获取强化等级"""
        if upgrade_type in self.base_upgrades:
            return self.base_upgrades[upgrade_type].current_level
        return 0
    
    def has_special_upgrade(self, upgrade_type: UpgradeType) -> bool:
        """检查是否有特殊强化"""
        return upgrade_type in self.special_upgrades