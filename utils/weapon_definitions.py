# -*- coding: utf-8 -*-
"""
武器定义 - Dragon's Tail
16种武器的详细属性定义
"""

from utils.enums import WeaponType, WeaponCategory

# 武器基础数据
WEAPON_DATA = {
    # ===== 科技侧武器 =====
    WeaponType.TECH_MACHINE_GUN: {
        'name': '速射机枪',
        'category': WeaponCategory.TECH,
        'base_damage': 8,
        'fire_rate': 10.0,      # 10发/秒
        'range': 400,
        'projectile_speed': 800,
        'ammo_type': 'BULLET',
        'spread_angle': 5.0,    # 散射角度
        'magazine_size': 50,    # 弹匣容量
        'reload_time': 2.0,     # 装填时间
        'description': '高速连射的机枪，射速极快但单发伤害较低'
    },
    
    WeaponType.TECH_SHOTGUN: {
        'name': '霰弹炮',
        'category': WeaponCategory.TECH,
        'base_damage': 15,
        'fire_rate': 1.5,       # 1.5发/秒
        'range': 200,
        'projectile_speed': 600,
        'ammo_type': 'PELLET',
        'pellet_count': 8,      # 弹丸数量
        'spread_angle': 20.0,   # 散射角度
        'magazine_size': 6,
        'reload_time': 3.0,
        'description': '发射多发弹丸的霰弹枪，近距离威力巨大'
    },
    
    WeaponType.TECH_LASER_RIFLE: {
        'name': '激光步枪',
        'category': WeaponCategory.TECH,
        'base_damage': 25,
        'fire_rate': 3.0,       # 3发/秒
        'range': 500,
        'projectile_speed': 1200,  # 激光速度极快
        'ammo_type': 'LASER',
        'piercing': 2,          # 穿透敌人数量
        'magazine_size': 30,
        'reload_time': 2.5,
        'description': '发射高能激光束，具有穿透效果'
    },
    
    WeaponType.TECH_MISSILE_LAUNCHER: {
        'name': '导弹发射器',
        'category': WeaponCategory.TECH,
        'base_damage': 40,
        'fire_rate': 0.8,       # 0.8发/秒
        'range': 600,
        'projectile_speed': 300,
        'ammo_type': 'MISSILE',
        'explosion_radius': 80,  # 爆炸半径
        'homing_strength': 0.5,  # 追踪强度
        'magazine_size': 4,
        'reload_time': 4.0,
        'description': '发射追踪导弹，命中后产生爆炸'
    },
    
    WeaponType.TECH_RAILGUN: {
        'name': '电磁炮',
        'category': WeaponCategory.TECH,
        'base_damage': 60,
        'fire_rate': 0.5,       # 0.5发/秒
        'range': 800,
        'projectile_speed': 1500,
        'ammo_type': 'RAIL',
        'piercing': 5,          # 高穿透
        'charge_time': 0.5,     # 蓄力时间
        'magazine_size': 10,
        'reload_time': 3.5,
        'description': '电磁加速的超高速弹丸，具有极强的穿透能力'
    },
    
    WeaponType.TECH_FLAMETHROWER: {
        'name': '火焰喷射器',
        'category': WeaponCategory.TECH,
        'base_damage': 12,
        'fire_rate': 20.0,      # 20发/秒（持续火焰）
        'range': 150,
        'projectile_speed': 200,
        'ammo_type': 'FIRE',
        'burn_duration': 3.0,   # 燃烧持续时间
        'burn_dps': 5.0,        # 燃烧每秒伤害
        'magazine_size': 100,
        'reload_time': 5.0,
        'description': '喷射持续火焰，对敌人造成持续燃烧伤害'
    },
    
    WeaponType.TECH_GAUSS_RIFLE: {
        'name': '高斯步枪',
        'category': WeaponCategory.TECH,
        'base_damage': 35,
        'fire_rate': 2.0,       # 2发/秒
        'range': 700,
        'projectile_speed': 1000,
        'ammo_type': 'GAUSS',
        'ricochet_count': 2,    # 反弹次数
        'magazine_size': 20,
        'reload_time': 2.8,
        'description': '发射高速弹丸，可在墙壁间反弹'
    },
    
    WeaponType.TECH_TESLA_COIL: {
        'name': '特斯拉线圈',
        'category': WeaponCategory.TECH,
        'base_damage': 18,
        'fire_rate': 4.0,       # 4发/秒
        'range': 300,
        'projectile_speed': 900,
        'ammo_type': 'LIGHTNING',
        'chain_count': 3,       # 连锁数量
        'chain_range': 150,     # 连锁范围
        'magazine_size': 40,
        'reload_time': 3.0,
        'description': '发射闪电链，可在多个敌人间跳跃'
    },
    
    # ===== 魔法侧武器 =====
    WeaponType.MAGIC_ARCANE_MISSILE: {
        'name': '奥术飞弹',
        'category': WeaponCategory.MAGIC,
        'base_damage': 10,
        'fire_rate': 6.0,       # 6发/秒
        'range': 350,
        'projectile_speed': 700,
        'ammo_type': 'ARCANE',
        'homing_strength': 0.3,  # 轻微追踪
        'magazine_size': 60,
        'reload_time': 2.0,
        'description': '自动追踪的奥术飞弹，命中率极高'
    },
    
    WeaponType.MAGIC_FIREBALL_STAFF: {
        'name': '火球法杖',
        'category': WeaponCategory.MAGIC,
        'base_damage': 30,
        'fire_rate': 1.2,       # 1.2发/秒
        'range': 400,
        'projectile_speed': 500,
        'ammo_type': 'FIREBALL',
        'explosion_radius': 60,
        'burn_duration': 2.0,
        'magazine_size': 12,
        'reload_time': 3.0,
        'description': '发射爆炸火球，命中后产生范围伤害和燃烧'
    },
    
    WeaponType.MAGIC_FROST_NOVA: {
        'name': '冰霜新星',
        'category': WeaponCategory.MAGIC,
        'base_damage': 20,
        'fire_rate': 0.7,       # 0.7发/秒
        'range': 250,
        'projectile_speed': 400,
        'ammo_type': 'FROST',
        'aoe_radius': 120,      # 范围半径
        'slow_duration': 2.0,   # 减速持续时间
        'slow_amount': 0.5,     # 减速50%
        'magazine_size': 8,
        'reload_time': 3.5,
        'description': '释放冰霜新星，对范围内敌人造成伤害和减速'
    },
    
    WeaponType.MAGIC_LIGHTNING_ROD: {
        'name': '闪电权杖',
        'category': WeaponCategory.MAGIC,
        'base_damage': 45,
        'fire_rate': 1.0,       # 1发/秒
        'range': 450,
        'projectile_speed': 1000,
        'ammo_type': 'LIGHTNING',
        'chain_count': 4,
        'stun_chance': 0.2,     # 20%眩晕几率
        'magazine_size': 10,
        'reload_time': 3.2,
        'description': '召唤闪电，可在多个敌人间跳跃并有几率眩晕'
    },
    
    WeaponType.MAGIC_HOLY_HAMMER: {
        'name': '圣光之锤',
        'category': WeaponCategory.MAGIC,
        'base_damage': 35,
        'fire_rate': 1.5,       # 1.5发/秒
        'range': 300,
        'projectile_speed': 600,
        'ammo_type': 'HOLY',
        'heal_amount': 5.0,     # 每次攻击回复生命
        'magazine_size': 15,
        'reload_time': 2.5,
        'description': '投掷圣光之锤，攻击敌人的同时回复自身生命'
    },
    
    WeaponType.MAGIC_POISON_STAFF: {
        'name': '毒雾法杖',
        'category': WeaponCategory.MAGIC,
        'base_damage': 15,
        'fire_rate': 2.5,       # 2.5发/秒
        'range': 200,
        'projectile_speed': 300,
        'ammo_type': 'POISON',
        'poison_duration': 4.0,  # 中毒持续时间
        'poison_dps': 8.0,       # 中毒每秒伤害
        'magazine_size': 25,
        'reload_time': 3.0,
        'description': '释放毒雾，使敌人持续中毒'
    },
    
    WeaponType.MAGIC_TIME_SPHERE: {
        'name': '时空法球',
        'category': WeaponCategory.MAGIC,
        'base_damage': 25,
        'fire_rate': 3.0,       # 3发/秒
        'range': 500,
        'projectile_speed': 800,
        'ammo_type': 'CHRONO',
        'slow_duration': 1.5,
        'slow_amount': 0.7,     # 减速70%
        'magazine_size': 20,
        'reload_time': 2.8,
        'description': '发射时空法球，大幅减缓敌人速度'
    },
    
    WeaponType.MAGIC_VAMPIRE_SCYTHE: {
        'name': '吸血镰刀',
        'category': WeaponCategory.MAGIC,
        'base_damage': 28,
        'fire_rate': 2.0,       # 2发/秒
        'range': 350,
        'projectile_speed': 650,
        'ammo_type': 'BLOOD',
        'life_steal': 0.15,     # 15%吸血
        'magazine_size': 18,
        'reload_time': 3.0,
        'description': '投掷吸血镰刀，攻击时回复生命值'
    }
}

# 稀有度加成系数
RARITY_MULTIPLIERS = {
    'COMMON': 1.0,      # 普通：100%
    'UNCOMMON': 1.25,   # 稀有：125%
    'RARE': 1.5,        # 史诗：150%
    'EPIC': 1.8,        # 传说：180%
    'LEGENDARY': 2.2    # 神话：220%
}

def get_weapon_data(weapon_type: WeaponType) -> dict:
    """获取武器数据"""
    return WEAPON_DATA.get(weapon_type, {}).copy()

def calculate_weapon_stats(weapon_type: WeaponType, rarity: str, level: int) -> dict:
    """计算武器最终属性"""
    base_data = get_weapon_data(weapon_type)
    if not base_data:
        return {}
    
    rarity_mult = RARITY_MULTIPLIERS.get(rarity, 1.0)
    level_mult = 1.0 + (level - 1) * 0.1  # 每级增加10%
    
    stats = base_data.copy()
    stats['damage'] = base_data.get('base_damage', 10) * rarity_mult * level_mult
    stats['fire_rate'] = base_data.get('fire_rate', 1.0) * (1.0 + (level - 1) * 0.05)  # 每级增加5%射速
    stats['range'] = base_data.get('range', 300) * (1.0 + (level - 1) * 0.03)  # 每级增加3%射程
    
    return stats