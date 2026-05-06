"""
武器攻击实现 - 16种武器的完整攻击逻辑
"""

import math
import arcade
import random
from typing import List, Optional, Tuple, Dict
from utils import config as C
from utils.enums import WeaponType, SpecialUpgradeType
from managers.weapon_definitions import get_weapon_definition, ALL_WEAPONS
from managers.texture_manager import texture_manager


class WeaponAttackResult:
    """武器攻击结果"""
    def __init__(self):
        self.bullets = []
        self.lasers = []
        self.effects = []
        self.towers = []
        self.clouds = []


class WeaponAttackHelper:
    """武器攻击辅助类"""
    
    @staticmethod
    def create_bullet(x: float, y: float, angle: float,
                     speed: float, damage: float,
                     range_distance: float,
                     texture_key: str = None,
                     piercing: int = 0,
                     homing: bool = False,
                     homing_strength: float = 0.02,
                     color: tuple = (255, 255, 100),
                     size: float = 4.0) -> dict:
        """创建标准子弹"""
        rad = math.radians(angle)
        return {
            'type': 'bullet',
            'x': x, 'y': y,
            'vx': math.cos(rad) * speed,
            'vy': math.sin(rad) * speed,
            'damage': damage,
            'range': range_distance,
            'distance_traveled': 0,
            'texture_key': texture_key,
            'piercing': piercing,
            'homing': homing,
            'homing_strength': homing_strength,
            'color': color,
            'size': size,
        }
    
    @staticmethod
    def create_missile(x: float, y: float, angle: float,
                      speed: float, damage: float,
                      explosion_radius: float,
                      range_distance: float) -> dict:
        """创建追踪导弹"""
        rad = math.radians(angle)
        return {
            'type': 'missile',
            'x': x, 'y': y,
            'vx': math.cos(rad) * speed,
            'vy': math.sin(rad) * speed,
            'angle': angle,
            'damage': damage,
            'explosion_radius': explosion_radius,
            'range': range_distance,
            'distance_traveled': 0,
            'homing_strength': 0.03,
            'color': (255, 100, 50),
            'size': 6.0,
            'texture_key': '导弹发射器',
        }
    
    @staticmethod
    def create_laser(x: float, y: float, target_x: float, target_y: float,
                     duration: float, damage: float,
                     width: float = 4.0,
                     color: tuple = (255, 0, 200),
                     piercing: bool = True) -> dict:
        """创建激光束"""
        return {
            'type': 'laser',
            'x': x, 'y': y,
            'target_x': target_x, 'target_y': target_y,
            'x1': x, 'y1': y,
            'x2': target_x, 'y2': target_y,
            'duration': duration,
            'max_duration': duration,
            'damage': damage,
            'width': width,
            'color': color,
            'piercing': piercing,
        }
    
    @staticmethod
    def create_explosion(x: float, y: float, radius: float,
                        damage: float, duration: float = 0.3) -> dict:
        """创建爆炸效果"""
        return {
            'type': 'explosion',
            'x': x, 'y': y,
            'radius': radius,
            'max_radius': radius,
            'damage': damage,
            'timer': duration,
            'hit_enemies': set(),
            'max_duration': duration,
            'texture_key': '火球法杖',
        }
    
    @staticmethod
    def create_aoe_effect(x: float, y: float, radius: float,
                         damage: float, duration: float,
                         effect_type: str = 'nova',
                         color: tuple = (100, 200, 255)) -> dict:
        """创建范围效果"""
        return {
            'type': 'aoe_effect',
            'x': x, 'y': y,
            'radius': radius,
            'max_radius': radius,
            'damage': damage,
            'timer': duration,
            'max_duration': duration,
            'effect_type': effect_type,
            'color': color,
            'hit_enemies': set(),
            'texture_key': '冰冻新星',
        }
    
    @staticmethod
    def create_tesla_tower(x: float, y: float, duration: float,
                          damage: float, range_radius: float,
                          chain_count: int = 3) -> dict:
        """创建特斯拉电塔"""
        return {
            'type': 'tesla_tower',
            'x': x, 'y': y,
            'duration': duration,
            'max_duration': duration,
            'damage': damage,
            'range': range_radius,
            'chain_count': chain_count,
            'attack_timer': 0,
            'attack_interval': 1.0,
        }
    
    @staticmethod
    def create_lightning(x1: float, y1: float, x2: float, y2: float,
                        damage: float, chain_count: int = 2,
                        duration: float = 0.2) -> dict:
        """创建闪电链"""
        return {
            'type': 'lightning',
            'texture_key': '闪电权杖',
            'segments': [(x1, y1), (x2, y2)],
            'damage': damage,
            'chain_count': chain_count,
            'timer': duration,
            'max_duration': duration,
            'texture_key': '闪电权杖',
        }
    
    @staticmethod
    def create_flame_stream(x: float, y: float, angle: float,
                           width: float, range_distance: float,
                           damage_per_tick: float,
                           dot_duration: float) -> dict:
        """创建火焰流"""
        return {
            'type': 'flame_stream',
            'x': x, 'y': y,
            'angle': angle,
            'width': width,
            'range': range_distance,
            'damage_per_tick': damage_per_tick,
            'dot_duration': dot_duration,
            'texture_key': '火焰喷射器',
        }
    
    @staticmethod
    def create_poison_cloud(x: float, y: float, radius: float,
                           damage_per_second: float,
                           duration: float) -> dict:
        """创建毒雾"""
        return {
            'type': 'poison_cloud',
            'x': x, 'y': y,
            'radius': radius,
            'damage_per_second': damage_per_second,
            'duration': duration,
            'max_duration': duration,
            'texture_key': '毒雾法杖',
        }
    
    @staticmethod
    def create_time_sphere(x: float, y: float, angle: float,
                          speed: float, damage: float,
                          slow_aura_radius: float,
                          explosion_radius: float,
                          range_distance: float) -> dict:
        """创建时空法球"""
        rad = math.radians(angle)
        return {
            'type': 'time_sphere',
            'x': x, 'y': y,
            'vx': math.cos(rad) * speed,
            'vy': math.sin(rad) * speed,
            'damage': damage,
            'slow_aura_radius': slow_aura_radius,
            'explosion_radius': explosion_radius,
            'range': range_distance,
            'distance_traveled': 0,
            'size': 12.0,
            'color': (180, 100, 255),
            'texture_key': '时空法球',
        }
    
    @staticmethod
    def create_holy_hammer(x: float, y: float, angle: float,
                          speed: float, damage: float,
                          range_distance: float):
        """创建圣光之锤（Bullet 对象）"""
        from entities.bullet import Bullet
        b = Bullet(x, y, angle, damage, speed, pierce=99, color=(255, 220, 100))
        b.set_weapon_texture('圣光之锤')  # 设置弹药贴图
        b.extras['holy_hammer'] = True
        b.extras['max_range'] = range_distance
        b.extras['distance_traveled'] = 0.0
        b.extras['returning'] = False
        b.extras['hit_enemies'] = []
        return b
    
    @staticmethod
    def create_vampire_scythe(x: float, y: float, angle: float,
                             speed: float, damage: float,
                             range_distance: float,
                             life_steal: float = 0.2) -> dict:
        """创建吸血镰刀"""
        rad = math.radians(angle)
        return {
            'type': 'vampire_scythe',
            'x': x, 'y': y,
            'vx': math.cos(rad) * speed,
            'vy': math.sin(rad) * speed,
            'angle': angle,
            'angle_offset': 0,
            'damage': damage,
            'range': range_distance,
            'distance_traveled': 0,
            'life_steal': life_steal,
            'hit_enemies': [],
            'size': 8.0,
            'color': (180, 0, 100),
            'texture_key': '吸血镰刀',
        }


def attack_machine_gun(player, mouse_x: float, mouse_y: float,
                       game: 'GameWindow') -> WeaponAttackResult:
    """速射机枪 - 每秒8发穿甲弹"""
    result = WeaponAttackResult()
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 5.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    bullet = WeaponAttackHelper.create_bullet(
        player.center_x, player.center_y, angle,
        speed=800, damage=damage, range_distance=1600,
        color=(255, 200, 50), size=3.0, piercing=1
    ,
                    texture_key='速射机枪')
    result.bullets.append(bullet)
    return result


def attack_shotgun(player, mouse_x: float, mouse_y: float,
                   game: 'GameWindow') -> WeaponAttackResult:
    """霰弹炮 - 5颗霰弹45度扇形"""
    result = WeaponAttackResult()
    base_angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 12.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    spread_angle = 45
    pellet_count = 5
    
    for i in range(pellet_count):
        angle = base_angle - spread_angle/2 + (spread_angle / (pellet_count - 1)) * i
        bullet = WeaponAttackHelper.create_bullet(
            player.center_x, player.center_y, angle,
            speed=400, damage=damage, range_distance=1600,
            color=(255, 150, 50), size=4.0
        ,
                    texture_key='霰弹炮')
        result.bullets.append(bullet)
    return result


def attack_laser_rifle(player, mouse_x: float, mouse_y: float,
                       game: 'GameWindow') -> WeaponAttackResult:
    """激光步枪"""
    result = WeaponAttackResult()
    damage = 25.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    laser = WeaponAttackHelper.create_laser(
        player.center_x, player.center_y,
        mouse_x, mouse_y,
        duration=0.2, damage=damage,
        width=3.0, color=(255, 0, 200), piercing=True
    )
    result.lasers.append(laser)
    return result


def attack_missile_launcher(player, mouse_x: float, mouse_y: float,
                            game: 'GameWindow') -> WeaponAttackResult:
    """导弹发射器"""
    result = WeaponAttackResult()
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 40.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    missile = WeaponAttackHelper.create_missile(
        player.center_x, player.center_y, angle,
        speed=300, damage=damage, explosion_radius=60, range_distance=1600
    )
    result.bullets.append(missile)
    return result


def attack_railgun(player, mouse_x: float, mouse_y: float,
                  game: 'GameWindow') -> WeaponAttackResult:
    """电磁炮 - 需要按住1秒充能后发射"""
    result = WeaponAttackResult()
    
    # 初始化充能状态（只在未充能时初始化）
    if not hasattr(player, '_railgun_charging') or not player._railgun_charging:
        player._railgun_charging = True
        player._railgun_charge_time = 0.0
        return result
    
    # 充能中
    if player._railgun_charge_time < 1.0:
        player._railgun_charge_time += 1/60
        return result
    
    # 充能完成，发射！
    player._railgun_charging = False
    player._railgun_charge_time = 0.0
    
    damage = 80.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    
    bullet = WeaponAttackHelper.create_bullet(
        player.center_x, player.center_y, angle,
        speed=1200, damage=damage, range_distance=1600,
        color=(100, 200, 255), size=8.0, piercing=99
    ,
                    texture_key='电磁炮')
    result.bullets.append(bullet)
    
    lightning = WeaponAttackHelper.create_lightning(
        player.center_x, player.center_y,
        mouse_x, mouse_y,
        damage=damage * 0.5, chain_count=2
    )
    result.effects.append(lightning)
    return result


def attack_flamethrower(player, mouse_x: float, mouse_y: float,
                       game: 'GameWindow') -> WeaponAttackResult:
    """火焰喷射器 - 发射火焰子弹"""
    result = WeaponAttackResult()
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 8.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    # 发射火焰子弹，飞行160像素后消失（用户反馈火焰太快消失）
    for i in range(3):
        spread = random.uniform(-15, 15)
        bullet = WeaponAttackHelper.create_bullet(
            player.center_x, player.center_y, angle + spread,
            speed=250, damage=damage, range_distance=160,
            color=(255, 150, 0), size=6.0
        ,
                    texture_key='火焰喷射器')
        result.bullets.append(bullet)
    
    return result


def attack_gauss_rifle(player, mouse_x: float, mouse_y: float,
                      game: 'GameWindow') -> WeaponAttackResult:
    """高斯步枪"""
    result = WeaponAttackResult()
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 60.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    bullet = WeaponAttackHelper.create_bullet(
        player.center_x, player.center_y, angle,
        speed=1000, damage=damage, range_distance=1600,
        color=(0, 255, 255), size=6.0, piercing=1
    ,
                    texture_key='高斯步枪')
    result.bullets.append(bullet)
    return result


def attack_tesla_coil(player, mouse_x: float, mouse_y: float,
                     game: 'GameWindow') -> WeaponAttackResult:
    """特斯拉线圈"""
    result = WeaponAttackResult()
    damage = 20.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    tower = WeaponAttackHelper.create_tesla_tower(
        mouse_x, mouse_y,
        duration=3.0, damage=damage, range_radius=300, chain_count=3
    )
    result.towers.append(tower)
    return result


def attack_arcane_missile(player, mouse_x: float, mouse_y: float,
                          game: 'GameWindow') -> WeaponAttackResult:
    """奥术飞弹"""
    result = WeaponAttackResult()
    base_angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 8.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    for i in range(3):
        angle = base_angle + (i - 1) * 5
        bullet = WeaponAttackHelper.create_bullet(
            player.center_x, player.center_y, angle,
            speed=400, damage=damage, range_distance=1600,
            color=(150, 100, 255), size=5.0, homing=True, homing_strength=0.02
        ,
                    texture_key='奥术飞弹')
        result.bullets.append(bullet)
    return result


def attack_fireball_staff(player, mouse_x: float, mouse_y: float,
                         game: 'GameWindow') -> WeaponAttackResult:
    """火球法杖"""
    result = WeaponAttackResult()
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 35.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    bullet = WeaponAttackHelper.create_bullet(
        player.center_x, player.center_y, angle,
        speed=350, damage=damage,
        color=(255, 100, 0), size=8.0,
        range_distance=1600
    ,
                    texture_key='火球法杖')
    bullet['explosion_radius'] = 40
    bullet['burn_ground'] = 2.0
    bullet['burn_dps'] = 8.0
    result.bullets.append(bullet)
    return result


def attack_frost_nova(player, mouse_x: float, mouse_y: float,
                     game: 'GameWindow') -> WeaponAttackResult:
    """冰霜新星"""
    result = WeaponAttackResult()
    damage = 20.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    nova = WeaponAttackHelper.create_aoe_effect(
        player.center_x, player.center_y,
        radius=150, damage=damage, duration=0.3,
        effect_type='frost_nova', color=(100, 200, 255)
    )
    nova['slow_percent'] = 40
    nova['slow_duration'] = 2.0
    result.effects.append(nova)
    return result


def attack_lightning_rod(player, mouse_x: float, mouse_y: float,
                         game: 'GameWindow') -> WeaponAttackResult:
    """闪电权杖"""
    result = WeaponAttackResult()
    damage = 50.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    lightning = WeaponAttackHelper.create_lightning(
        player.center_x, player.center_y,
        mouse_x, mouse_y,
        damage=damage, chain_count=0, duration=0.3
    )
    lightning['aoe_radius'] = 30
    result.effects.append(lightning)
    
    explosion = WeaponAttackHelper.create_explosion(
        mouse_x, mouse_y, radius=30, damage=damage * 0.5, duration=0.2
    )
    result.effects.append(explosion)
    return result


def attack_holy_hammer(player, mouse_x: float, mouse_y: float,
                       game: 'GameWindow') -> WeaponAttackResult:
    """圣光之锤"""
    result = WeaponAttackResult()
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 25.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    hammer = WeaponAttackHelper.create_holy_hammer(
        player.center_x, player.center_y, angle,
        speed=300, damage=damage, range_distance=480
    )
    result.bullets.append(hammer)
    return result


def attack_poison_mist(player, mouse_x: float, mouse_y: float,
                       game: 'GameWindow') -> WeaponAttackResult:
    """毒雾法杖"""
    result = WeaponAttackResult()
    damage = 10.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    cloud = WeaponAttackHelper.create_poison_cloud(
        mouse_x, mouse_y, radius=100,
        damage_per_second=damage, duration=5.0
    )
    result.clouds.append(cloud)
    return result


def attack_time_sphere(player, mouse_x: float, mouse_y: float,
                      game: 'GameWindow') -> WeaponAttackResult:
    """时空法球"""
    result = WeaponAttackResult()
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 30.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    sphere = WeaponAttackHelper.create_time_sphere(
        player.center_x, player.center_y, angle,
        speed=150, damage=damage,
        slow_aura_radius=60, explosion_radius=40, range_distance=1600
    )
    result.bullets.append(sphere)
    return result


def attack_vampire_scythe(player, mouse_x: float, mouse_y: float,
                         game: 'GameWindow') -> WeaponAttackResult:
    """吸血镰刀"""
    result = WeaponAttackResult()
    angle = math.degrees(math.atan2(mouse_y - player.center_y, mouse_x - player.center_x))
    damage = 40.0 * (1 + player.get_attribute('damage', 0) * 0.1)
    
    scythe = WeaponAttackHelper.create_vampire_scythe(
        player.center_x, player.center_y, angle,
        speed=350, damage=damage, range_distance=1600, life_steal=0.2
    )
    result.bullets.append(scythe)
    return result


WEAPON_ATTACK_HANDLERS = {
    WeaponType.TECH_MACHINE_GUN: attack_machine_gun,
    WeaponType.TECH_SHOTGUN: attack_shotgun,
    WeaponType.TECH_LASER_RIFLE: attack_laser_rifle,
    WeaponType.TECH_MISSILE_LAUNCHER: attack_missile_launcher,
    WeaponType.TECH_RAILGUN: attack_railgun,
    WeaponType.TECH_FLAMETHROWER: attack_flamethrower,
    WeaponType.TECH_GAUSS_RIFLE: attack_gauss_rifle,
    WeaponType.TECH_TESLA_COIL: attack_tesla_coil,
    WeaponType.MAGIC_ARCANE_MISSILE: attack_arcane_missile,
    WeaponType.MAGIC_FIREBALL_STAFF: attack_fireball_staff,
    WeaponType.MAGIC_FROST_NOVA: attack_frost_nova,
    WeaponType.MAGIC_LIGHTNING_ROD: attack_lightning_rod,
    WeaponType.MAGIC_HOLY_HAMMER: attack_holy_hammer,
    WeaponType.MAGIC_POISON_MIST: attack_poison_mist,
    WeaponType.MAGIC_TIME_SPHERE: attack_time_sphere,
    WeaponType.MAGIC_VAMPIRE_SCYTHE: attack_vampire_scythe,
}


def get_weapon_attack_handler(weapon_type: WeaponType):
    """获取武器攻击处理函数"""
    return WEAPON_ATTACK_HANDLERS.get(weapon_type)


def execute_weapon_attack(weapon_type: WeaponType, player, mouse_x: float, mouse_y: float, game) -> WeaponAttackResult:
    """执行武器攻击"""
    # 保存 weapon 引用到 player 临时属性，供各 handler 使用（如 charge 时间）
    player._current_weapon = weapon_type
    
    handler = get_weapon_attack_handler(weapon_type)
    if handler:
        return handler(player, mouse_x, mouse_y, game)
    return WeaponAttackResult()
