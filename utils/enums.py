"""
新的枚举系统 - 完全重写
包含16种武器和23种强化
"""

from enum import Enum, auto

# ============================================================
# 稀有度枚举
# ============================================================
class Rarity(Enum):
    COMMON    = 'common'      # 普通 - 灰色
    UNCOMMON  = 'uncommon'    # 稀有 - 绿色
    RARE      = 'rare'        # 史诗 - 蓝色
    EPIC      = 'epic'        # 传说 - 紫色
    LEGENDARY = 'legendary'   # 神话 - 橙色

# ============================================================
# 游戏状态枚举
# ============================================================
class GameState(Enum):
    MENU       = 'menu'
    PLAYING    = 'playing'
    UPGRADING  = 'upgrading'
    LEVEL_CLEAR= 'level_clear'
    GAME_OVER  = 'game_over'
    GAME_WIN   = 'game_win'
    INTRO      = 'intro'

# ============================================================
# 武器类型枚举 - 16种武器
# ============================================================
class WeaponType(Enum):
    # 科技侧武器 (8种)
    TECH_MACHINE_GUN    = 'tech_machine_gun'      # 速射机枪
    TECH_SHOTGUN        = 'tech_shotgun'          # 霰弹炮
    TECH_LASER_RIFLE    = 'tech_laser_rifle'      # 激光步枪
    TECH_MISSILE_LAUNCHER = 'tech_missile_launcher' # 导弹发射器
    TECH_RAILGUN        = 'tech_railgun'          # 电磁炮
    TECH_FLAMETHROWER   = 'tech_flamethrower'     # 火焰喷射器
    TECH_GAUSS_RIFLE    = 'tech_gauss_rifle'      # 高斯步枪
    TECH_TESLA_COIL     = 'tech_tesla_coil'       # 特斯拉线圈
    
    # 魔法侧武器 (8种)
    MAGIC_ARCANE_MISSILE = 'magic_arcane_missile' # 奥术飞弹
    MAGIC_FIREBALL_STAFF = 'magic_fireball_staff' # 火球法杖
    MAGIC_FROST_NOVA     = 'magic_frost_nova'     # 冰霜新星
    MAGIC_LIGHTNING_ROD  = 'magic_lightning_rod'  # 闪电权杖
    MAGIC_HOLY_HAMMER    = 'magic_holy_hammer'    # 圣光之锤
    MAGIC_POISON_MIST    = 'magic_poison_mist'    # 毒雾法杖
    MAGIC_TIME_SPHERE    = 'magic_time_sphere'    # 时空法球
    MAGIC_VAMPIRE_SCYTHE = 'magic_vampire_scythe' # 吸血镰刀

# ============================================================
# 基础强化类型枚举 - 12种可堆叠强化
# ============================================================
class BaseUpgradeType(Enum):
    # 攻击类
    DAMAGE          = 'damage'           # 火力 - 子弹伤害+10%
    ATTACK_SPEED    = 'attack_speed'     # 射速 - 攻击间隔-8%
    RANGE           = 'range'            # [已删除]
    PROJECTILE_SPEED = 'projectile_speed' # [已删除]
    CRIT_RATE       = 'crit_rate'        # 暴击率 +5%
    CRIT_DAMAGE     = 'crit_damage'      # 暴击伤害 +20%
    
    # 生存类
    MAX_HEALTH      = 'max_health'       # 生命上限 +15
    ARMOR           = 'armor'            # 护甲 - 受到伤害-1
    MOVE_SPEED      = 'move_speed'       # 移动速度 +8%
    HEALTH_REGEN    = 'health_regen'     # 生命恢复 - 每秒回复0.5生命
    
    # 成长类
    EXP_GAIN        = 'exp_gain'         # 经验获取 +10%
    KILL_HEAL       = 'kill_heal'        # 击杀回血 - 击杀敌人回复2生命

# ============================================================
# 特殊强化类型枚举 - 11种唯一强化
# ============================================================
class SpecialUpgradeType(Enum):
    # 攻击类
    PIERCING        = 'piercing'         # 穿透弹 - 子弹可穿透2个敌人
    HOMING          = 'homing'           # 追踪弹 - 子弹获得微弱追踪能力
    LIGHTNING_CHAIN = 'lightning_chain'  # 闪电链 - 15%概率触发闪电链
    
    # 生存类
    LIFE_STEAL      = 'life_steal'       # 吸血 - 造成伤害的2%转化为生命回复
    
    # 清场类
    BULLET_SHIELD   = 'bullet_shield'    # 弹幕护体 - 每10秒自动释放清除子弹的脉冲
    
    # 针对性
    BOSS_HUNTER     = 'boss_hunter'      # 精英猎手 - Boss伤害+25%
    
    # 逆境
    LOW_HP_FURY     = 'low_hp_fury'      # 残血狂暴 - 生命低于30%时，伤害+30%，移速+15%
    
    # 成长
    EXP_MAGNET      = 'exp_magnet'       # 经验磁铁 - 自动拾取全屏经验球

# ============================================================
# 物品类型枚举
# ============================================================
class ItemType(Enum):
    WEAPON          = 'weapon'           # 武器
    BASE_UPGRADE    = 'base_upgrade'     # 基础强化
    SPECIAL_UPGRADE = 'special_upgrade'  # 特殊强化

# ============================================================
# 武器侧别枚举
# ============================================================
class WeaponSide(Enum):
    TECH = 'tech'    # 科技侧
    MAGIC = 'magic'  # 魔法侧

# ============================================================
# 辅助函数
# ============================================================
def get_weapon_side(weapon_type: WeaponType) -> WeaponSide:
    """获取武器属于科技侧还是魔法侧"""
    if weapon_type.value.startswith('tech_'):
        return WeaponSide.TECH
    elif weapon_type.value.startswith('magic_'):
        return WeaponSide.MAGIC
    else:
        raise ValueError(f"未知的武器类型: {weapon_type}")

def get_rarity_color(rarity: Rarity) -> tuple:
    """获取稀有度对应的颜色 (RGB)"""
    colors = {
        Rarity.COMMON: (150, 150, 150),    # 灰色
        Rarity.UNCOMMON: (0, 200, 0),      # 绿色
        Rarity.RARE: (0, 100, 255),        # 蓝色
        Rarity.EPIC: (180, 0, 180),        # 紫色
        Rarity.LEGENDARY: (255, 165, 0),   # 橙色
    }
    return colors.get(rarity, (255, 255, 255))

def get_weapon_display_name(weapon_type: WeaponType) -> str:
    """获取武器的显示名称"""
    names = {
        # 科技侧
        WeaponType.TECH_MACHINE_GUN: "速射机枪",
        WeaponType.TECH_SHOTGUN: "霰弹炮",
        WeaponType.TECH_LASER_RIFLE: "激光步枪",
        WeaponType.TECH_MISSILE_LAUNCHER: "导弹发射器",
        WeaponType.TECH_RAILGUN: "电磁炮",
        WeaponType.TECH_FLAMETHROWER: "火焰喷射器",
        WeaponType.TECH_GAUSS_RIFLE: "高斯步枪",
        WeaponType.TECH_TESLA_COIL: "特斯拉线圈",
        
        # 魔法侧
        WeaponType.MAGIC_ARCANE_MISSILE: "奥术飞弹",
        WeaponType.MAGIC_FIREBALL_STAFF: "火球法杖",
        WeaponType.MAGIC_FROST_NOVA: "冰霜新星",
        WeaponType.MAGIC_LIGHTNING_ROD: "闪电权杖",
        WeaponType.MAGIC_HOLY_HAMMER: "圣光之锤",
        WeaponType.MAGIC_POISON_MIST: "毒雾法杖",
        WeaponType.MAGIC_TIME_SPHERE: "时空法球",
        WeaponType.MAGIC_VAMPIRE_SCYTHE: "吸血镰刀",
    }
    return names.get(weapon_type, weapon_type.value)

def get_upgrade_display_name(upgrade_type) -> str:
    """获取强化的显示名称"""
    if isinstance(upgrade_type, BaseUpgradeType):
        names = {
            BaseUpgradeType.DAMAGE: "火力",
            BaseUpgradeType.ATTACK_SPEED: "射速",
            # BaseUpgradeType.RANGE: "射程",      # [已删除]
            # BaseUpgradeType.PROJECTILE_SPEED: "弹道速度", # [已删除]
            BaseUpgradeType.CRIT_RATE: "暴击率",
            BaseUpgradeType.CRIT_DAMAGE: "暴击伤害",
            BaseUpgradeType.MAX_HEALTH: "生命上限",
            BaseUpgradeType.ARMOR: "护甲",
            BaseUpgradeType.MOVE_SPEED: "移动速度",
            BaseUpgradeType.HEALTH_REGEN: "生命恢复",
            BaseUpgradeType.EXP_GAIN: "经验获取",
            BaseUpgradeType.KILL_HEAL: "击杀回血",
        }
        return names.get(upgrade_type, upgrade_type.value)
    
    elif isinstance(upgrade_type, SpecialUpgradeType):
        names = {
            SpecialUpgradeType.PIERCING: "穿透弹",
            SpecialUpgradeType.HOMING: "追踪弹",
            SpecialUpgradeType.LIGHTNING_CHAIN: "闪电链",
            SpecialUpgradeType.LIFE_STEAL: "吸血",
            SpecialUpgradeType.BULLET_SHIELD: "弹幕护体",
            SpecialUpgradeType.BOSS_HUNTER: "精英猎手",
            SpecialUpgradeType.LOW_HP_FURY: "残血狂暴",
            SpecialUpgradeType.EXP_MAGNET: "经验磁铁",
        }
        return names.get(upgrade_type, upgrade_type.value)
    
    return str(upgrade_type)

# ============================================================
# 旧版兼容 - UpgradeType作为BaseUpgradeType的别名
# ============================================================
class UpgradeType(Enum):
    """旧版升级类型（兼容性）"""
    DAMAGE          = 'damage'           # 伤害 - 子弹伤害+10%
    ATTACK_SPEED    = 'attack_speed'     # 攻速 - 攻击间隔-8%
    RANGE           = 'range'            # [已删除]
    PROJECTILE_SPEED = 'projectile_speed' # [已删除]
    CRIT_RATE       = 'crit_rate'        # 暴击率 +5%
    CRIT_DAMAGE     = 'crit_damage'      # 暴击伤害 +20%
    
    # 生存类
    MAX_HEALTH      = 'max_health'       # 最大生命 +15
    HEALTH          = 'max_health'       # 生命值（兼容旧版）
    ARMOR           = 'armor'            # 护甲 - 受到伤害-1
    MOVE_SPEED      = 'move_speed'       # 移动速度 +8%
    HEALTH_REGEN    = 'health_regen'     # 生命恢复 - 每秒回复0.5生命
    
    # 成长类
    EXP_GAIN        = 'exp_gain'         # 经验获取 +10%
    KILL_HEAL       = 'kill_heal'        # 击杀回血 - 击杀敌人回复2生命
    
    # 特殊类（兼容）
    PIERCING        = 'piercing'         # 穿透
    RICOCHET        = 'ricochet'         # [已删除]
    HOMING          = 'homing'           # 追踪
    LIFE_STEAL      = 'life_steal'       # 吸血
    REBIRTH         = 'rebirth'          # 复活
    
    # 武器类（兼容旧版）
    WEAPON_LASER    = 'weapon_laser'     # 激光武器
    WEAPON_KNIFE    = 'weapon_knife'     # 飞刀武器
    WEAPON_NOVA     = 'weapon_nova'      # 星爆武器
    WEAPON_SPREAD   = 'weapon_spread'    # 散射武器
    
    # 更多兼容值
    SPEED           = 'speed'            # 速度
    BULLET_COUNT    = 'bullet_count'     # 子弹数量
    BULLET_SPEED    = 'bullet_speed'     # 子弹速度
    HEAL            = 'heal'             # 治疗
    KNIFE_DAMAGE    = 'knife_damage'     # 飞刀伤害
    LASER_DAMAGE    = 'laser_damage'     # 激光伤害
    NOVA_DAMAGE     = 'nova_damage'      # 星爆伤害
    SPREAD_DAMAGE   = 'spread_damage'    # 散射伤害
    SPREAD_ANGLE    = 'spread_angle'     # 散射角度
    SHIELD          = 'shield'           # 护盾
    MAGNET          = 'magnet'           # 磁铁
    ORB_CAPACITY    = 'orb_capacity'     # 能量球容量
