
from __future__ import annotations
from utils.enums import Rarity, UpgradeType
# -*- coding: utf-8 -*-
"""升级系统 - 所有升级按阶段解锁，武器强化需先解锁对应武器"""
from dataclasses import dataclass, field
import random
import sys
sys.path.insert(0, r'E:\Project-Collection\Dragons-Tail')
from utils import config as C

@dataclass
class Upgrade:
    type:      UpgradeType
    value:     int | float
    name:      str
    desc:      str
    rarity:    Rarity
    tier:      int = 1       # 阶段编号，1=第一阶段，2=第二阶段...
    requires:  str | None = None  # 前置需求：None=无，'LASER'=需先解锁激光，'KNIFE'=需先解锁飞刀，'NOVA'=需先解锁星爆
def get_available_upgrades(p, count: int, acquired_tiers: dict) -> list:
    """
    根据玩家状态和已获取的阶段记录，返回可用的升级列表。

    参数:
        p: Player 实例
        count: 需要返回的升级数量
        acquired_tiers: dict，记录每个 UpgradeType 已获取到的最高阶段
                        例如 {'HEALTH': 1, 'SPEED': 2, ...}
    """
    filtered = []
    for upg in UPGRADE_POOL:
        # ---- 武器解锁检查 ----
        if upg.type == UpgradeType.WEAPON_LASER:
            if acquired_tiers.get('WEAPON_LASER', 0) >= 1:
                continue  # 已经解锁过
            filtered.append(upg)
            continue

        if upg.type == UpgradeType.WEAPON_KNIFE:
            if acquired_tiers.get('WEAPON_KNIFE', 0) >= 1:
                continue
            filtered.append(upg)
            continue

        if upg.type == UpgradeType.WEAPON_SPREAD:
            if acquired_tiers.get('WEAPON_SPREAD', 0) >= 1:
                continue
            filtered.append(upg)
            continue

        if upg.type == UpgradeType.WEAPON_NOVA:
            if acquired_tiers.get('WEAPON_NOVA', 0) >= 1:
                continue
            filtered.append(upg)
            continue

        # ---- 武器强化：必须先解锁对应武器 ----
        if upg.requires == 'LASER' and acquired_tiers.get('WEAPON_LASER', 0) < 1:
            continue
        if upg.requires == 'KNIFE' and acquired_tiers.get('WEAPON_KNIFE', 0) < 1:
            continue
        if upg.requires == 'SPREAD' and acquired_tiers.get('WEAPON_SPREAD', 0) < 1:
            continue
        if upg.requires == 'NOVA' and acquired_tiers.get('WEAPON_NOVA', 0) < 1:
            continue

        # ---- 通用阶段检查：只能选下一阶段 ----
        type_key = upg.type.name  # e.g. 'HEALTH', 'SPEED'
        current_tier = acquired_tiers.get(type_key, 0)
        if upg.tier != current_tier + 1:
            continue

        filtered.append(upg)

    if not filtered:
        return []

    # 按稀有度权重随机选择
    rarity_weights = {
        Rarity.COMMON: 10,
        Rarity.UNCOMMON: 7,
        Rarity.RARE: 5,
        Rarity.EPIC: 3,
        Rarity.LEGENDARY: 1,
    }

    choices = []
    seen_types = set()
    attempts = 0
    while len(choices) < count and attempts < 300:
        attempts += 1
        upg = random.choice(filtered)
        if upg.type.name in seen_types:
            continue
        # 稀有度权重过滤（越稀有越难出）
        weight = rarity_weights.get(upg.rarity, 5)
        if random.random() > weight / 10.0:
            continue
        choices.append(upg)
        seen_types.add(upg.type.name)

    # 如果权重过滤太严导致不够，用简单随机补齐
    if len(choices) < count:
        for upg in filtered:
            if len(choices) >= count:
                break
            if upg.type.name not in seen_types:
                choices.append(upg)
                seen_types.add(upg.type.name)

    return choices[:count]

def apply_upgrade(p, upg, acquired_tiers: dict) -> bool:
    """
    应用升级到玩家，并更新 acquired_tiers 记录。
    返回 True 表示成功应用，False 表示不符合条件。
    """
    type_key = upg.type.name

    # ---- 武器解锁 ----
    if upg.type == UpgradeType.WEAPON_LASER:
        if acquired_tiers.get('WEAPON_LASER', 0) >= 1:
            return False
        p.laser_damage = 6
        p.laser_range = C.LASER_RANGE
        p.laser_cd = 0.0
        p.laser_level = 1
        p.weapon_types.append(__import__('utils.enums', fromlist=['WeaponType']).WeaponType.LASER)
        acquired_tiers['WEAPON_LASER'] = 1
        return True

    if upg.type == UpgradeType.WEAPON_KNIFE:
        if acquired_tiers.get('WEAPON_KNIFE', 0) >= 1:
            return False
        p.knife_damage = 12
        p.knife_level = 1
        p.knife_cd = 0.0
        p.weapon_types.append(__import__('utils.enums', fromlist=['WeaponType']).WeaponType.KNIFE)
        acquired_tiers['WEAPON_KNIFE'] = 1
        return True

    if upg.type == UpgradeType.WEAPON_SPREAD:
        if acquired_tiers.get('WEAPON_SPREAD', 0) >= 1:
            return False
        p.spread_damage = 5
        p.spread_level = 1
        p.spread_cd = 0.0
        p.weapon_types.append(__import__('utils.enums', fromlist=['WeaponType']).WeaponType.SPREAD)
        acquired_tiers['WEAPON_SPREAD'] = 1
        return True

    if upg.type == UpgradeType.WEAPON_NOVA:
        if acquired_tiers.get('WEAPON_NOVA', 0) >= 1:
            return False
        p.nova_damage = 8
        p.nova_range = getattr(C, 'NOVA_RANGE', 150)
        p.nova_cd = 0.0
        p.nova_rate = 2.0
        p.nova_level = 1
        acquired_tiers['WEAPON_NOVA'] = 1
        return True

    # ---- 阶段检查 ----
    current_tier = acquired_tiers.get(type_key, 0)
    if upg.tier != current_tier + 1:
        return False

    # ---- 属性应用 ----
    if upg.type == UpgradeType.HEALTH:
        p.max_hp += upg.value
        p.hp = min(p.hp + upg.value, p.max_hp)

    elif upg.type == UpgradeType.SPEED:
        p.speed += upg.value

    elif upg.type == UpgradeType.BULLET_SPEED:
        p.bullet_speed += upg.value

    elif upg.type == UpgradeType.ATTACK_SPEED:
        p.fire_rate = max(0.05, p.fire_rate - upg.value)

    elif upg.type == UpgradeType.CRIT_RATE:
        p.crit_chance = min(1.0, p.crit_chance + upg.value)
        p.crit_rate = p.crit_chance

    elif upg.type == UpgradeType.ARMOR:
        p.armor += upg.value

    elif upg.type == UpgradeType.DAMAGE:
        p.damage_mult = p.damage_mult * (1 + upg.value)

    elif upg.type == UpgradeType.PIERCING:
        p.pierce += int(upg.value)
        p.piercing_level = p.pierce

    elif upg.type == UpgradeType.HEAL:
        p.hp = min(p.max_hp, p.hp + upg.value)

    elif upg.type == UpgradeType.LIFE_STEAL:
        p.life_steal += upg.value

    elif upg.type == UpgradeType.MAGNET:
        p.magnet_level += upg.value

    elif upg.type == UpgradeType.ORB_CAPACITY:
        p.orb_capacity += upg.value

    elif upg.type == UpgradeType.HOMING:
        p.homing_level += upg.value
        p.homing = 0.3 * p.homing_level

    elif upg.type == UpgradeType.BULLET_COUNT:
        p.bullet_count += int(upg.value)

    elif upg.type == UpgradeType.SHIELD:
        p.shield_max = upg.value
        p.shield_hp = upg.value

    elif upg.type == UpgradeType.RANGE:
        p.range_mult = p.range_mult * (1 + upg.value / 100)

    elif upg.type == UpgradeType.LASER_DAMAGE:
        p.laser_damage += upg.value
        p.laser_level = upg.tier

    elif upg.type == UpgradeType.KNIFE_DAMAGE:
        p.knife_damage += upg.value
        p.knife_level = upg.tier

    elif upg.type == UpgradeType.SPREAD_DAMAGE:
        p.spread_damage += upg.value
        p.spread_level = upg.tier

    elif upg.type == UpgradeType.NOVA_DAMAGE:
        p.nova_damage += upg.value
        p.nova_level = upg.tier
        if upg.tier == 2:
            p.nova_rate = max(1.0, p.nova_rate - 0.3)
        elif upg.tier == 3:
            p.nova_rate = max(0.8, p.nova_rate - 0.3)

    # 记录已获取阶段
    acquired_tiers[type_key] = upg.tier
    return True
UPGRADE_POOL = [
    # ===== 武器解锁（一次性，tier=1 表示只有第一次能选）=====
    Upgrade(UpgradeType.WEAPON_LASER,  0, '解锁激光',   '获得激光武器',       Rarity.RARE,  tier=1),
    Upgrade(UpgradeType.WEAPON_KNIFE,  0, '解锁飞刀',   '获得飞刀武器',       Rarity.RARE,  tier=1),
    Upgrade(UpgradeType.WEAPON_SPREAD, 0, '解锁散射',   '获得散射武器',       Rarity.UNCOMMON, tier=1),
    Upgrade(UpgradeType.WEAPON_NOVA,   0, '解锁星爆',   '获得星爆武器',       Rarity.EPIC,  tier=1),

    # ===== 生命强化（5阶段）=====
    Upgrade(UpgradeType.HEALTH,  20,  '生命强化 I',   '+20最大生命',   Rarity.COMMON,    tier=1),
    Upgrade(UpgradeType.HEALTH,  40,  '生命强化 II',  '+40最大生命',   Rarity.UNCOMMON,  tier=2),
    Upgrade(UpgradeType.HEALTH,  60,  '生命强化 III', '+60最大生命',   Rarity.RARE,      tier=3),
    Upgrade(UpgradeType.HEALTH,  80,  '生命强化 IV',  '+80最大生命',   Rarity.EPIC,      tier=4),
    Upgrade(UpgradeType.HEALTH, 100,  '生命强化 V',   '+100最大生命',  Rarity.LEGENDARY,  tier=5),

    # ===== 移动速度（3阶段）=====
    Upgrade(UpgradeType.SPEED, 0.5, '敏捷 I',  '移速+0.5',  Rarity.COMMON, tier=1),
    Upgrade(UpgradeType.SPEED, 0.8, '敏捷 II', '移速+0.8',  Rarity.RARE,   tier=2),
    Upgrade(UpgradeType.SPEED, 1.0, '敏捷 III','移速+1.0',  Rarity.EPIC,   tier=3),

    # ===== 弹幕速度（3阶段）=====
    Upgrade(UpgradeType.BULLET_SPEED, 2.0, '弹药加速 I',  '弹速+2',   Rarity.UNCOMMON, tier=1),
    Upgrade(UpgradeType.BULLET_SPEED, 3.5, '弹药加速 II', '弹速+3.5', Rarity.RARE,     tier=2),
    Upgrade(UpgradeType.BULLET_SPEED, 5.0, '弹药加速 III','弹速+5',   Rarity.EPIC,     tier=3),

    # ===== 攻速（3阶段）=====
    Upgrade(UpgradeType.ATTACK_SPEED, 0.03, '快攻 I',  '攻速+3%',  Rarity.UNCOMMON, tier=1),
    Upgrade(UpgradeType.ATTACK_SPEED, 0.05, '快攻 II', '攻速+5%',  Rarity.RARE,     tier=2),
    Upgrade(UpgradeType.ATTACK_SPEED, 0.07, '快攻 III','攻速+7%',  Rarity.EPIC,     tier=3),

    # ===== 暴击率（3阶段）=====
    Upgrade(UpgradeType.CRIT_RATE, 0.05, '精准打击 I',  '暴击率+5%',  Rarity.UNCOMMON, tier=1),
    Upgrade(UpgradeType.CRIT_RATE, 0.08, '精准打击 II', '暴击率+8%',  Rarity.RARE,     tier=2),
    Upgrade(UpgradeType.CRIT_RATE, 0.12, '精准打击 III','暴击率+12%', Rarity.EPIC,     tier=3),

    # ===== 伤害倍率（3阶段）=====
    Upgrade(UpgradeType.DAMAGE, 0.1, '力量 I',  '伤害+10%', Rarity.RARE,      tier=1),
    Upgrade(UpgradeType.DAMAGE, 0.2, '力量 II', '伤害+20%', Rarity.EPIC,      tier=2),
    Upgrade(UpgradeType.DAMAGE, 0.3, '力量 III','伤害+30%', Rarity.LEGENDARY,  tier=3),

    # ===== 攻击范围（3阶段）=====
    Upgrade(UpgradeType.RANGE, 20, '射程 I',  '攻击范围+20%', Rarity.UNCOMMON, tier=1),
    Upgrade(UpgradeType.RANGE, 40, '射程 II', '攻击范围+40%', Rarity.RARE,     tier=2),
    Upgrade(UpgradeType.RANGE, 60, '射程 III','攻击范围+60%', Rarity.EPIC,     tier=3),

    # ===== 穿透（3阶段）=====
    Upgrade(UpgradeType.PIERCING, 1, '穿透 I',  '穿透+1',  Rarity.RARE,     tier=1),
    Upgrade(UpgradeType.PIERCING, 2, '穿透 II', '穿透+2',  Rarity.EPIC,     tier=2),
    Upgrade(UpgradeType.PIERCING, 3, '穿透 III','穿透+3',  Rarity.LEGENDARY, tier=3),

    # ===== 吸血（3阶段）=====
    Upgrade(UpgradeType.LIFE_STEAL, 0.03, '生命汲取 I',  '击杀回血3%', Rarity.RARE, tier=1),
    Upgrade(UpgradeType.LIFE_STEAL, 0.05, '生命汲取 II', '击杀回血5%', Rarity.EPIC, tier=2),
    Upgrade(UpgradeType.LIFE_STEAL, 0.08, '生命汲取 III','击杀回血8%', Rarity.LEGENDARY, tier=3),

    # ===== 子弹数量（3阶段）=====
    Upgrade(UpgradeType.BULLET_COUNT, 1, '双发 I',  '并排射出2颗子弹', Rarity.UNCOMMON, tier=1),
    Upgrade(UpgradeType.BULLET_COUNT, 2, '双发 II', '并排射出3颗子弹', Rarity.RARE,     tier=2),
    Upgrade(UpgradeType.BULLET_COUNT, 3, '双发 III','并排射出4颗子弹', Rarity.EPIC,     tier=3),

    # ===== 散射（3阶段）=====
    Upgrade(UpgradeType.SPREAD_ANGLE, 15, '散射 I',  '散射角度+15°', Rarity.RARE,     tier=1),
    Upgrade(UpgradeType.SPREAD_ANGLE, 30, '散射 II', '散射角度+30°', Rarity.EPIC,     tier=2),
    Upgrade(UpgradeType.SPREAD_ANGLE, 45, '散射 III','散射角度+45°', Rarity.LEGENDARY, tier=3),

    # ===== 护盾（3阶段）=====
    Upgrade(UpgradeType.SHIELD, 30, '能量护盾 I',  '+30护盾', Rarity.RARE,      tier=1),
    Upgrade(UpgradeType.SHIELD, 50, '能量护盾 II', '+50护盾', Rarity.EPIC,      tier=2),
    Upgrade(UpgradeType.SHIELD, 80, '能量护盾 III','+80护盾', Rarity.LEGENDARY,  tier=3),

    # ===== 飞刀强化（需先解锁飞刀，3阶段）=====
    Upgrade(UpgradeType.KNIFE_DAMAGE, 12, '飞刀强化 I',  '飞刀伤害+12', Rarity.EPIC,      tier=1, requires='KNIFE'),
    Upgrade(UpgradeType.KNIFE_DAMAGE, 18, '飞刀强化 II', '飞刀伤害+18', Rarity.EPIC,      tier=2, requires='KNIFE'),
    Upgrade(UpgradeType.KNIFE_DAMAGE, 25, '飞刀强化 III','飞刀伤害+25', Rarity.LEGENDARY,  tier=3, requires='KNIFE'),

    # ===== 激光强化（需先解锁激光，3阶段）=====
    Upgrade(UpgradeType.LASER_DAMAGE, 6,  '激光强化 I',  '激光伤害+6',  Rarity.RARE,      tier=1, requires='LASER'),
    Upgrade(UpgradeType.LASER_DAMAGE, 10, '激光强化 II', '激光伤害+10', Rarity.EPIC,      tier=2, requires='LASER'),
    Upgrade(UpgradeType.LASER_DAMAGE, 15, '激光强化 III','激光伤害+15', Rarity.LEGENDARY,  tier=3, requires='LASER'),

    # ===== 散射强化（需先解锁散射，3阶段）=====
    Upgrade(UpgradeType.SPREAD_DAMAGE, 4,  '散射强化 I',  '散射伤害+4',  Rarity.RARE,      tier=1, requires='SPREAD'),
    Upgrade(UpgradeType.SPREAD_DAMAGE, 8,  '散射强化 II', '散射伤害+8',  Rarity.EPIC,      tier=2, requires='SPREAD'),
    Upgrade(UpgradeType.SPREAD_DAMAGE, 12, '散射强化 III','散射伤害+12', Rarity.LEGENDARY,  tier=3, requires='SPREAD'),

    # ===== 星爆强化（需先解锁星爆，3阶段）=====
    Upgrade(UpgradeType.NOVA_DAMAGE, 8,  '星爆强化 I',  '星爆伤害+8',  Rarity.EPIC,      tier=1, requires='NOVA'),
    Upgrade(UpgradeType.NOVA_DAMAGE, 15, '星爆强化 II', '星爆伤害+15', Rarity.EPIC,      tier=2, requires='NOVA'),
    Upgrade(UpgradeType.NOVA_DAMAGE, 25, '星爆强化 III','星爆伤害+25', Rarity.LEGENDARY,  tier=3, requires='NOVA'),

    # ===== 治疗（3阶段）=====
    Upgrade(UpgradeType.HEAL, 30, '生命恢复 I',  '立即回血30', Rarity.UNCOMMON, tier=1),
    Upgrade(UpgradeType.HEAL, 50, '生命恢复 II', '立即回血50', Rarity.RARE,     tier=2),
    Upgrade(UpgradeType.HEAL, 80, '生命恢复 III','立即回血80', Rarity.EPIC,     tier=3),
]

