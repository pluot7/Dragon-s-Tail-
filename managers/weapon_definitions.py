"""
武器定义文件 - 16种武器的详细参数
"""

from utils.enums import WeaponType, Rarity, WeaponSide

class WeaponDefinition:
    """武器定义类"""
    
    def __init__(self, 
                 weapon_type: WeaponType,
                 name: str,
                 description: str,
                 rarity: Rarity,
                 base_damage: float,
                 attack_interval: float,  # 攻击间隔（秒）
                 projectile_speed: float,
                 range: float,
                 special_effects: dict,
                 texture_path: str,
                 ammo_texture_path: str):
        
        self.weapon_type = weapon_type
        self.name = name
        self.description = description
        self.rarity = rarity
        self.base_damage = base_damage
        self.attack_interval = attack_interval
        self.projectile_speed = projectile_speed
        self.range = range
        self.special_effects = special_effects
        self.texture_path = texture_path
        self.ammo_texture_path = ammo_texture_path
        self.side = WeaponSide.TECH if weapon_type.value.startswith('tech_') else WeaponSide.MAGIC

# ============================================================
# 科技侧武器定义
# ============================================================

TECH_WEAPONS = {
    WeaponType.TECH_MACHINE_GUN: WeaponDefinition(
        weapon_type=WeaponType.TECH_MACHINE_GUN,
        name="速射机枪",
        description="每秒发射8发穿甲弹，直线高速飞行，单发伤害低，弹道稳定",
        rarity=Rarity.COMMON,
        base_damage=5.0,
        attack_interval=0.22,  # ~4.5发/秒, DPS ~22.5
        projectile_speed=800.0,
        range=600.0,
        special_effects={
            "piercing": 1,  # 穿甲
            "fire_rate": 8,  # 每秒8发
        },
        texture_path="assets/wuqi/速射机枪.png",
        ammo_texture_path="assets/wuqi/速射机枪弹药.png"
    ),
    
    WeaponType.TECH_SHOTGUN: WeaponDefinition(
        weapon_type=WeaponType.TECH_SHOTGUN,
        name="霰弹炮",
        description="每次发射5颗霰弹，呈45度扇形扩散，单发伤害中等，近战爆发高",
        rarity=Rarity.UNCOMMON,
        base_damage=12.0,
        attack_interval=1.0,  # 1发/秒
        projectile_speed=400.0,
        range=300.0,
        special_effects={
            "pellet_count": 5,  # 5颗霰弹
            "spread_angle": 45,  # 45度扇形
        },
        texture_path="assets/wuqi/霰弹炮.png",
        ammo_texture_path="assets/wuqi/霰弹炮弹药.png"
    ),
    
    WeaponType.TECH_LASER_RIFLE: WeaponDefinition(
        weapon_type=WeaponType.TECH_LASER_RIFLE,
        name="激光步枪",
        description="发射激光束（持续0.2秒），穿透所有敌人，高精度",
        rarity=Rarity.UNCOMMON,
        base_damage=25.0,
        attack_interval=0.5,  # 2发/秒
        projectile_speed=float('inf'),  # 即时命中
        range=500.0,
        special_effects={
            "duration": 0.2,  # 持续0.2秒
            "piercing": 99,   # 穿透所有敌人
        },
        texture_path="assets/wuqi/激光步枪.png",
        ammo_texture_path="assets/wuqi/激光步枪弹药.png"
    ),
    
    WeaponType.TECH_MISSILE_LAUNCHER: WeaponDefinition(
        weapon_type=WeaponType.TECH_MISSILE_LAUNCHER,
        name="导弹发射器",
        description="发射追踪导弹，具有微弱追踪能力，命中后小范围爆炸",
        rarity=Rarity.RARE,
        base_damage=40.0,
        attack_interval=1.5,  # 0.67发/秒
        projectile_speed=300.0,
        range=700.0,
        special_effects={
            "homing": True,  # 追踪
            "explosion_radius": 60,  # 爆炸半径
        },
        texture_path="assets/wuqi/导弹发射器.png",
        ammo_texture_path="assets/wuqi/导弹发射器弹药.png"
    ),
    
    WeaponType.TECH_RAILGUN: WeaponDefinition(
        weapon_type=WeaponType.TECH_RAILGUN,
        name="电磁炮",
        description="蓄力1秒后发射电磁弹，速度极快，高伤害，附带闪电链",
        rarity=Rarity.RARE,
        base_damage=80.0,
        attack_interval=2.0,  # 含蓄力时间
        projectile_speed=1200.0,
        range=800.0,
        special_effects={
            "charge_time": 1.0,  # 蓄力1秒
            "lightning_chain": 2,  # 跳跃2个敌人
        },
        texture_path="assets/wuqi/电磁炮.png",
        ammo_texture_path="assets/wuqi/电磁炮弹药.png"
    ),
    
    WeaponType.TECH_FLAMETHROWER: WeaponDefinition(
        weapon_type=WeaponType.TECH_FLAMETHROWER,
        name="火焰喷射器",
        description="喷射火焰流（持续0.5秒），扇形范围，持续伤害，射程短",
        rarity=Rarity.EPIC,
        base_damage=15.0,
        attack_interval=0.15,  # 6.7次/秒
        projectile_speed=200.0,
        range=200.0,
        special_effects={
            "duration": 0.5,  # 持续0.5秒
            "dot_damage": 5.0,  # 持续伤害
            "dot_duration": 2.0,  # DOT持续2秒
        },
        texture_path="assets/wuqi/火焰喷射器.png",
        ammo_texture_path="assets/wuqi/火焰喷射器弹药.png"
    ),
    
    WeaponType.TECH_GAUSS_RIFLE: WeaponDefinition(
        weapon_type=WeaponType.TECH_GAUSS_RIFLE,
        name="高斯步枪",
        description="发射高速弹丸，单发高伤害，具有穿透1个敌人的效果",
        rarity=Rarity.EPIC,
        base_damage=60.0,
        attack_interval=1.2,  # 0.83发/秒
        projectile_speed=1000.0,
        range=700.0,
        special_effects={
            "piercing": 1,  # 穿透1个敌人
        },
        texture_path="assets/wuqi/高斯步枪.png",
        ammo_texture_path="assets/wuqi/高斯步枪弹药.png"
    ),
    
    WeaponType.TECH_TESLA_COIL: WeaponDefinition(
        weapon_type=WeaponType.TECH_TESLA_COIL,
        name="特斯拉线圈",
        description="在鼠标位置生成电塔（持续3秒），电塔每秒对周围敌人发射电弧",
        rarity=Rarity.LEGENDARY,
        base_damage=20.0,
        attack_interval=5.0,  # 冷却5秒
        projectile_speed=0.0,  # 固定位置
        range=300.0,
        special_effects={
            "tower_duration": 3.0,  # 电塔持续3秒
            "arc_rate": 1.0,  # 每秒1次电弧
            "chain_count": 3,  # 连锁3个敌人
        },
        texture_path="assets/wuqi/特斯拉线圈.png",
        ammo_texture_path="assets/wuqi/特斯拉线圈弹药.png"
    ),
}

# ============================================================
# 魔法侧武器定义
# ============================================================

MAGIC_WEAPONS = {
    WeaponType.MAGIC_ARCANE_MISSILE: WeaponDefinition(
        weapon_type=WeaponType.MAGIC_ARCANE_MISSILE,
        name="奥术飞弹",
        description="发射3枚奥术飞弹，直线排列，每枚有微弱追踪",
        rarity=Rarity.COMMON,
        base_damage=12.0,
        attack_interval=0.4,  # 2.5次/秒, DPS 30
        projectile_speed=400.0,
        range=500.0,
        special_effects={
            "missile_count": 3,  # 3枚飞弹
            "homing": True,  # 微弱追踪
        },
        texture_path="assets/wuqi/奥术飞弹.png",
        ammo_texture_path="assets/wuqi/奥术飞弹弹药.png"
    ),
    
    WeaponType.MAGIC_FIREBALL_STAFF: WeaponDefinition(
        weapon_type=WeaponType.MAGIC_FIREBALL_STAFF,
        name="火球法杖",
        description="发射火球，命中后爆炸，留下燃烧地面2秒",
        rarity=Rarity.UNCOMMON,
        base_damage=35.0,
        attack_interval=1.0,  # 1发/秒
        projectile_speed=350.0,
        range=450.0,
        special_effects={
            "explosion_radius": 30,  # 爆炸半径30
            "burn_ground": 2.0,  # 燃烧地面2秒
        },
        texture_path="assets/wuqi/火球法杖.png",
        ammo_texture_path="assets/wuqi/火球法杖弹药.png"
    ),
    
    WeaponType.MAGIC_FROST_NOVA: WeaponDefinition(
        weapon_type=WeaponType.MAGIC_FROST_NOVA,
        name="冰霜新星",
        description="释放冰霜环（圆形扩散），造成伤害并减速40%",
        rarity=Rarity.UNCOMMON,
        base_damage=20.0,
        attack_interval=1.0,  # 冷却1秒
        projectile_speed=300.0,
        range=250.0,
        special_effects={
            "aoe_radius": 150,  # 范围半径
            "slow_percent": 40,  # 减速40%
            "slow_duration": 2.0,  # 减速持续2秒
        },
        texture_path="assets/wuqi/冰霜新星.png",
        ammo_texture_path="assets/wuqi/冰霜新星弹药.png"
    ),
    
    WeaponType.MAGIC_LIGHTNING_ROD: WeaponDefinition(
        weapon_type=WeaponType.MAGIC_LIGHTNING_ROD,
        name="闪电权杖",
        description="召唤闪电击中目标位置，高伤害，即时命中",
        rarity=Rarity.RARE,
        base_damage=50.0,
        attack_interval=1.5,  # 冷却1.5秒
        projectile_speed=float('inf'),  # 即时命中
        range=400.0,
        special_effects={
            "aoe_radius": 30,  # 范围半径30
            "instant_hit": True,  # 即时命中
        },
        texture_path="assets/wuqi/闪电权杖.png",
        ammo_texture_path="assets/wuqi/闪电权杖弹药.png"
    ),
    
    WeaponType.MAGIC_HOLY_HAMMER: WeaponDefinition(
        weapon_type=WeaponType.MAGIC_HOLY_HAMMER,
        name="圣光之锤",
        description="投掷光锤，弧形飞行并返回，穿透敌人造成两次伤害",
        rarity=Rarity.RARE,
        base_damage=25.0,
        attack_interval=0.8,  # 1.25次/秒
        projectile_speed=300.0,
        range=400.0,
        special_effects={
            "returning": True,  # 返回
            "piercing": 99,  # 穿透所有敌人
            "double_hit": True,  # 两次伤害
        },
        texture_path="assets/wuqi/圣光之锤.png",
        ammo_texture_path="assets/wuqi/圣光之锤弹药.png"
    ),
    
    WeaponType.MAGIC_POISON_MIST: WeaponDefinition(
        weapon_type=WeaponType.MAGIC_POISON_MIST,
        name="毒雾法杖",
        description="释放毒雾（持续5秒），范围内敌人持续中毒伤害",
        rarity=Rarity.EPIC,
        base_damage=10.0,
        attack_interval=3.0,  # 冷却3秒
        projectile_speed=0.0,  # 固定位置
        range=200.0,
        special_effects={
            "cloud_duration": 5.0,  # 毒雾持续5秒
            "dot_damage": 5.0,  # 每秒伤害
            "dot_duration": 3.0,  # 中毒持续3秒
        },
        texture_path="assets/wuqi/毒雾法杖.png",
        ammo_texture_path="assets/wuqi/毒雾法杖弹药.png"
    ),
    
    WeaponType.MAGIC_TIME_SPHERE: WeaponDefinition(
        weapon_type=WeaponType.MAGIC_TIME_SPHERE,
        name="时空法球",
        description="发射时空法球，缓慢移动，周围敌人减速50%，命中后爆炸",
        rarity=Rarity.EPIC,
        base_damage=30.0,
        attack_interval=2.0,  # 冷却2秒
        projectile_speed=150.0,
        range=350.0,
        special_effects={
            "slow_aura": 50,  # 周围减速50%
            "explosion_radius": 40,  # 爆炸半径
        },
        texture_path="assets/wuqi/时空法球.png",
        ammo_texture_path="assets/wuqi/时空法球弹药.png"
    ),
    
    WeaponType.MAGIC_VAMPIRE_SCYTHE: WeaponDefinition(
        weapon_type=WeaponType.MAGIC_VAMPIRE_SCYTHE,
        name="吸血镰刀",
        description="发射飞镰，弧形穿透敌人，造成伤害并回复20%伤害的生命值",
        rarity=Rarity.LEGENDARY,
        base_damage=40.0,
        attack_interval=1.5,  # 0.67次/秒
        projectile_speed=350.0,
        range=400.0,
        special_effects={
            "life_steal": 0.2,  # 20%吸血
            "curved_path": True,  # 弧形轨迹
            "piercing": 99,  # 穿透所有敌人
        },
        texture_path="assets/wuqi/吸血镰刀.png",
        ammo_texture_path="assets/wuqi/吸血镰刀弹药.png"
    ),
}

# ============================================================
# 所有武器字典
# ============================================================
ALL_WEAPONS = {**TECH_WEAPONS, **MAGIC_WEAPONS}

def get_weapon_definition(weapon_type: WeaponType) -> WeaponDefinition:
    """获取武器定义"""
    return ALL_WEAPONS.get(weapon_type)

def get_weapons_by_side(side: WeaponSide):
    """按侧别获取武器"""
    if side == WeaponSide.TECH:
        return TECH_WEAPONS
    else:
        return MAGIC_WEAPONS

def get_weapons_by_rarity(rarity: Rarity):
    """按稀有度获取武器"""
    return {k: v for k, v in ALL_WEAPONS.items() if v.rarity == rarity}