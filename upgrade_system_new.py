# -*- coding: utf-8 -*-
"""
新的升级系统 - 兼容新旧枚举
支持武器、基础强化、特殊强化三种类型
"""

from __future__ import annotations
from dataclasses import dataclass, field
import random
from typing import Optional, Union, List, Dict, Any

from utils.enums import (
    Rarity, WeaponType, BaseUpgradeType, SpecialUpgradeType, 
    ItemType, UpgradeType  # 兼容旧版
)

# ============================================================
# 升级选项类
# ============================================================
@dataclass
class UpgradeOption:
    """升级选项，可以是武器、基础强化或特殊强化"""
    item_type: ItemType
    rarity: Rarity
    name: str
    description: str
    icon_path: Optional[str] = None
    
    # 武器相关字段
    weapon_type: Optional[WeaponType] = None
    
    # 强化相关字段
    upgrade_type: Optional[Union[BaseUpgradeType, SpecialUpgradeType]] = None
    level: int = 1  # 基础强化的等级
    
    # 兼容旧版字段
    old_type: Optional[UpgradeType] = None  # 旧版升级类型
    
    def __post_init__(self):
        """初始化后处理，确保字段一致性"""
        if self.item_type == ItemType.WEAPON and self.weapon_type is None:
            raise ValueError("武器类型必须指定 weapon_type")
        elif self.item_type in (ItemType.BASE_UPGRADE, ItemType.SPECIAL_UPGRADE):
            if self.upgrade_type is None:
                raise ValueError("强化类型必须指定 upgrade_type")
            # 基础强化必须是 BaseUpgradeType，特殊强化必须是 SpecialUpgradeType
            if self.item_type == ItemType.BASE_UPGRADE and not isinstance(self.upgrade_type, BaseUpgradeType):
                raise ValueError(f"基础强化类型必须为 BaseUpgradeType，实际为 {type(self.upgrade_type)}")
            if self.item_type == ItemType.SPECIAL_UPGRADE and not isinstance(self.upgrade_type, SpecialUpgradeType):
                raise ValueError(f"特殊强化类型必须为 SpecialUpgradeType，实际为 {type(self.upgrade_type)}")
    
    def get_display_name(self) -> str:
        """获取显示名称"""
        from utils.enums import get_weapon_display_name, get_upgrade_display_name
        
        if self.item_type == ItemType.WEAPON and self.weapon_type:
            return get_weapon_display_name(self.weapon_type)
        elif self.item_type in (ItemType.BASE_UPGRADE, ItemType.SPECIAL_UPGRADE) and self.upgrade_type:
            return get_upgrade_display_name(self.upgrade_type)
        return self.name


# ============================================================
# 升级选项生成器
# ============================================================
class UpgradeOptionGenerator:
    """升级选项生成器"""
    
    def __init__(self):
        self.weapon_pool = self._create_weapon_pool()
        self.base_upgrade_pool = self._create_base_upgrade_pool()
        self.special_upgrade_pool = self._create_special_upgrade_pool()
        
        # 已选择的选项记录
        self.selected_weapons = set()  # 已选择的武器
        self.selected_special_upgrades = set()  # 已选择的特殊强化
    
    def _create_weapon_pool(self) -> List[UpgradeOption]:
        """创建武器池"""
        weapons = []
        
        # 科技侧武器（8种）
        tech_weapons = [
            (WeaponType.TECH_MACHINE_GUN, Rarity.COMMON, "速射机枪", "每秒发射8发穿甲弹，直线高速飞行，单发伤害低"),
            (WeaponType.TECH_SHOTGUN, Rarity.UNCOMMON, "霰弹炮", "每次发射5颗霰弹，呈45度扇形扩散，近战爆发高"),
            (WeaponType.TECH_LASER_RIFLE, Rarity.UNCOMMON, "激光步枪", "发射激光束（持续0.2秒），穿透所有敌人，高精度"),
            (WeaponType.TECH_MISSILE_LAUNCHER, Rarity.RARE, "导弹发射器", "发射追踪导弹，具有微弱追踪能力，命中后小范围爆炸"),
            (WeaponType.TECH_RAILGUN, Rarity.RARE, "电磁炮", "蓄力1秒后发射电磁弹，速度极快，高伤害，附带闪电链"),
            (WeaponType.TECH_FLAMETHROWER, Rarity.EPIC, "火焰喷射器", "喷射火焰流（持续0.5秒），扇形范围，持续伤害，射程短"),
            (WeaponType.TECH_GAUSS_RIFLE, Rarity.EPIC, "高斯步枪", "发射高速弹丸，单发高伤害，具有穿透1个敌人的效果"),
            (WeaponType.TECH_TESLA_COIL, Rarity.LEGENDARY, "特斯拉线圈", "在鼠标位置生成电塔（持续3秒），电塔每秒对周围敌人发射电弧"),
        ]
        
        # 魔法侧武器（8种）
        magic_weapons = [
            (WeaponType.MAGIC_ARCANE_MISSILE, Rarity.COMMON, "奥术飞弹", "发射3枚奥术飞弹，直线排列，每枚有微弱追踪"),
            (WeaponType.MAGIC_FIREBALL_STAFF, Rarity.UNCOMMON, "火球法杖", "发射火球，命中后爆炸，留下燃烧地面2秒"),
            (WeaponType.MAGIC_FROST_NOVA, Rarity.UNCOMMON, "冰霜新星", "释放冰霜环（圆形扩散），造成伤害并减速40%"),
            (WeaponType.MAGIC_LIGHTNING_ROD, Rarity.RARE, "闪电权杖", "召唤闪电击中目标位置，高伤害，即时命中"),
            (WeaponType.MAGIC_HOLY_HAMMER, Rarity.RARE, "圣光之锤", "投掷光锤，弧形飞行并返回，穿透敌人造成两次伤害"),
            (WeaponType.MAGIC_POISON_MIST, Rarity.EPIC, "毒雾法杖", "释放毒雾（持续5秒），范围内敌人持续中毒伤害"),
            (WeaponType.MAGIC_TIME_SPHERE, Rarity.EPIC, "时空法球", "发射时空法球，缓慢移动，周围敌人减速50%，命中后爆炸"),
            (WeaponType.MAGIC_VAMPIRE_SCYTHE, Rarity.LEGENDARY, "吸血镰刀", "发射飞镰，弧形穿透敌人，造成伤害并回复20%伤害的生命值"),
        ]
        
        # 创建武器选项
        for weapon_type, rarity, name, desc in tech_weapons + magic_weapons:
            weapons.append(UpgradeOption(
                item_type=ItemType.WEAPON,
                rarity=rarity,
                name=name,
                description=desc,
                weapon_type=weapon_type
            ))
        
        return weapons
    
    def _create_base_upgrade_pool(self) -> List[UpgradeOption]:
        """创建基础强化池"""
        upgrades = []
        
        # 12种基础强化（可堆叠）
        base_upgrades = [
            (BaseUpgradeType.DAMAGE, Rarity.COMMON, "火力", "子弹伤害 +10%（最高5级）"),
            (BaseUpgradeType.ATTACK_SPEED, Rarity.COMMON, "射速", "攻击间隔 -8%（最高5级）"),
            # (BaseUpgradeType.RANGE, Rarity.UNCOMMON, "射程", "子弹飞行距离 +20%（最高3级）"),    # [已删除]
            # (BaseUpgradeType.PROJECTILE_SPEED, Rarity.UNCOMMON, "弹道速度", "子弹速度 +15%（最高3级）"),  # [已删除]
            (BaseUpgradeType.CRIT_RATE, Rarity.RARE, "暴击率", "暴击率 +5%（最高5级）"),
            (BaseUpgradeType.CRIT_DAMAGE, Rarity.RARE, "暴击伤害", "暴击伤害 +20%（最高3级）"),
            (BaseUpgradeType.MAX_HEALTH, Rarity.UNCOMMON, "生命上限", "最大生命 +15（最高5级）"),
            (BaseUpgradeType.ARMOR, Rarity.RARE, "护甲", "受到伤害 -1（最低1）（最高3级）"),
            (BaseUpgradeType.MOVE_SPEED, Rarity.UNCOMMON, "移动速度", "移速 +8%（最高4级）"),
            (BaseUpgradeType.HEALTH_REGEN, Rarity.UNCOMMON, "生命恢复", "每秒回复0.5生命（最高4级）"),
            (BaseUpgradeType.EXP_GAIN, Rarity.UNCOMMON, "经验获取", "经验 +10%（最高3级）"),
            (BaseUpgradeType.KILL_HEAL, Rarity.RARE, "击杀回血", "击杀敌人回复2生命（最高3级）"),
        ]
        
        for upgrade_type, rarity, name, desc in base_upgrades:
            upgrades.append(UpgradeOption(
                item_type=ItemType.BASE_UPGRADE,
                rarity=rarity,
                name=name,
                description=desc,
                upgrade_type=upgrade_type
            ))
        
        return upgrades
    
    def _create_special_upgrade_pool(self) -> List[UpgradeOption]:
        """创建特殊强化池"""
        upgrades = []
        
        # 9种特殊强化（已删除弹射、重生）（唯一，不叠加）
        special_upgrades = [
            (SpecialUpgradeType.PIERCING,       Rarity.RARE,      "穿透弹",  "子弹可穿透2个敌人"),
            # (SpecialUpgradeType.RICOCHET, Rarity.RARE, "弹射", "子弹碰到墙壁可反弹2次"),  # [已删除]
            (SpecialUpgradeType.HOMING,         Rarity.RARE,      "追踪弹",  "子弹获得微弱追踪能力（转向速度慢）"),
            (SpecialUpgradeType.LIFE_STEAL,     Rarity.EPIC,      "吸血",    "造成伤害的2%转化为生命回复"),
            # (SpecialUpgradeType.KILL_EXPLOSION,Rarity.LEGENDARY, "击杀爆炸","击杀敌人时触发小范围爆炸"),  # [已删除]
            (SpecialUpgradeType.LIGHTNING_CHAIN,Rarity.EPIC,     "闪电链",  "子弹有15%概率触发闪电链，跳跃3个敌人（伤害递减20%）"),
            (SpecialUpgradeType.BULLET_SHIELD,  Rarity.LEGENDARY,"弹幕护体","每10秒自动释放一圈清除子弹的脉冲（半径150）"),
            (SpecialUpgradeType.LOW_HP_FURY,    Rarity.EPIC,      "残血狂暴","生命低于30%时，伤害+30%，移速+15%"),
            # (SpecialUpgradeType.REBIRTH, Rarity.LEGENDARY, "重生", "死亡后复活一次，回复50%生命，仅一次"), # [已删除]
            (SpecialUpgradeType.BOSS_HUNTER,    Rarity.RARE,      "精英猎手","Boss伤害+25%"),
            (SpecialUpgradeType.EXP_MAGNET,     Rarity.UNCOMMON,  "经验磁铁","自动拾取全屏经验球，每5秒触发一次"),
        ]
        
        for upgrade_type, rarity, name, desc in special_upgrades:
            upgrades.append(UpgradeOption(
                item_type=ItemType.SPECIAL_UPGRADE,
                rarity=rarity,
                name=name,
                description=desc,
                upgrade_type=upgrade_type
            ))
        
        return upgrades
    
    def generate_random_options(self, count: int = 5) -> List[UpgradeOption]:
        """生成随机升级选项，排除已选择的武器和特殊强化"""
        all_options = []
        
        # 过滤掉已选择的武器
        available_weapons = [w for w in self.weapon_pool if w.weapon_type not in self.selected_weapons]
        
        # 过滤掉已选择的特殊强化
        available_special = [s for s in self.special_upgrade_pool 
                           if s.upgrade_type not in self.selected_special_upgrades]
        
        # 基础强化总是可用（可以叠加）
        available_base = self.base_upgrade_pool.copy()
        
        # 如果没有足够的可用选项，使用所有选项
        if len(available_weapons) < 1:
            available_weapons = self.weapon_pool.copy()
        if len(available_special) < 1:
            available_special = self.special_upgrade_pool.copy()
        
        # 添加武器选项 (30%)
        weapon_count = max(1, count // 3)
        if available_weapons:
            weapon_options = random.sample(available_weapons, min(weapon_count, len(available_weapons)))
            all_options.extend(weapon_options)
        
        # 添加基础强化选项 (50%)
        base_count = max(2, count // 2)
        if available_base:
            base_options = random.sample(available_base, min(base_count, len(available_base)))
            all_options.extend(base_options)
        
        # 添加特殊强化选项 (20%)
        special_count = max(1, count - len(all_options))
        if available_special:
            special_options = random.sample(available_special, min(special_count, len(available_special)))
            all_options.extend(special_options)
        
        # 如果选项不足，补充基础强化
        while len(all_options) < count and available_base:
            extra = random.choice(available_base)
            if extra not in all_options:
                all_options.append(extra)
        
        # 随机排序并返回指定数量
        random.shuffle(all_options)
        return all_options[:count]
    
    def get_option_by_type(self, item_type: ItemType, specific_type: Any) -> Optional[UpgradeOption]:
        """根据类型获取升级选项"""
        if item_type == ItemType.WEAPON:
            pool = self.weapon_pool
            for option in pool:
                if option.weapon_type == specific_type:
                    return option
        elif item_type == ItemType.BASE_UPGRADE:
            pool = self.base_upgrade_pool
            for option in pool:
                if option.upgrade_type == specific_type:
                    return option
        elif item_type == ItemType.SPECIAL_UPGRADE:
            pool = self.special_upgrade_pool
            for option in pool:
                if option.upgrade_type == specific_type:
                    return option
        return None
    
    def get_available_upgrades(self, player_level: int) -> List[UpgradeOption]:
        """根据玩家等级获取可用的升级选项（兼容旧版）"""
        # 简单实现：返回随机选项
        return self.generate_random_options(5)
    
    def record_selection(self, option: UpgradeOption):
        """记录玩家选择的选项"""
        if option.item_type == ItemType.WEAPON and option.weapon_type:
            self.selected_weapons.add(option.weapon_type)
            print(f"[DEBUG] 记录已选择武器: {option.weapon_type}")
        elif option.item_type == ItemType.SPECIAL_UPGRADE and option.upgrade_type:
            self.selected_special_upgrades.add(option.upgrade_type)
            print(f"[DEBUG] 记录已选择特殊强化: {option.upgrade_type}")
        # 基础强化不需要记录，可以重复选择
    
    def clear_selections(self):
        """清空选择记录（用于新游戏）"""
        self.selected_weapons.clear()
        self.selected_special_upgrades.clear()
        print("[DEBUG] 清空选择记录")


# ============================================================
# 单例实例
# ============================================================
_generator_instance = None


def get_upgrade_option_generator() -> UpgradeOptionGenerator:
    """获取升级选项生成器单例"""
    global _generator_instance
    if _generator_instance is None:
        _generator_instance = UpgradeOptionGenerator()
    return _generator_instance
