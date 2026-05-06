# ============================================================
# 子弹
# ============================================================
import math
import arcade
from utils import config as C


class Bullet(arcade.SpriteCircle):
    def __init__(self, x: float, y: float, angle_deg: float,
                 damage: float, speed: float, is_crit: bool = False,
                 pierce: int = 0, homing: float = 0.0,
                 color=None, radius=None, max_range: float = None):
        if color is None: color = arcade.color.YELLOW
        if radius is None: radius = C.BULLET_RADIUS
        super().__init__(radius, color)
        self.center_x = x
        self.center_y = y
        self.angle    = angle_deg
        rad = math.radians(angle_deg)
        self.change_x = math.cos(rad) * speed
        self.change_y = math.sin(rad) * speed
        self.speed     = speed
        self.pierce    = pierce
        self.homing    = homing
        self.damage   = damage
        self.is_crit  = is_crit
        self._dead    = False
        self._weapon_texture = None  # 武器弹药贴图
        self.extras   = {}  # 特殊效果属性（圣光之锤、燃烧地面等）
        self.max_range = max_range  # 最大飞行距离
        self._distance_traveled = 0.0  # 已飞行距离

    def set_weapon_texture(self, weapon_name: str):
        """设置武器弹药贴图"""
        from managers.texture_manager import texture_manager
        if not texture_manager._loaded:
            texture_manager.load_all()
        tex = texture_manager.get_ammo_texture(weapon_name)
        if tex:
            self._weapon_texture = tex

    def update(self, dt: float = 1/60):
        self.center_x += self.change_x * dt
        self.center_y += self.change_y * dt
        
        # 检查射程限制
        if self.max_range is not None and self.max_range > 0:
            self._distance_traveled += math.hypot(self.change_x * dt, self.change_y * dt)
            if self._distance_traveled >= self.max_range:
                self._dead = True
                return
        
        # 检查边界
        if (self.center_x < -20 or self.center_x > C.WINDOW_WIDTH  + 20 or
            self.center_y < -20 or self.center_y > C.WINDOW_HEIGHT + 20):
            self._dead = True

    # 弹药贴图尺寸（30x30）
    _AMMO_WIDTH = 30
    _AMMO_HEIGHT = 30

    def draw(self):
        if self._weapon_texture:
            # 按弹药贴图尺寸绘制并旋转（弹头朝右为0°，按 angle 旋转朝向飞行方向）
            w = self._weapon_texture.width
            h = self._weapon_texture.height
            arcade.draw_texture_rect(
                self._weapon_texture,
                arcade.rect.XYWH(self.center_x, self.center_y, w, h),
                angle=self.angle
            )
        else:
            # 默认圆形子弹
            radius = self.width / 2
            arcade.draw_circle_filled(self.center_x, self.center_y, radius, self.color)
            if self.is_crit:
                arcade.draw_circle_outline(self.center_x, self.center_y,
                                           radius + 4, (255, 200, 50), 2)

# ============================================================
# 新武器类型的子弹类
# ============================================================

class Laser(arcade.Sprite):
    """激光类 - 用于激光步枪等武器"""
    
    def __init__(self, start_x: float, start_y: float, end_x: float, end_y: float,
                 damage: float, duration: float = 0.5, width: float = 10,
                 color=None):
        if color is None:
            color = arcade.color.RED
        
        super().__init__()
        self.start_x = start_x
        self.start_y = start_y
        self.end_x = end_x
        self.end_y = end_y
        self.damage = damage
        self.duration = duration
        self.width = width
        self.color = color
        self.timer = 0.0
        self._dead = False
        
        # 计算长度和角度
        dx = end_x - start_x
        dy = end_y - start_y
        self.length = math.sqrt(dx*dx + dy*dy)
        if dx == 0:
            self.angle = 90 if dy > 0 else -90
        else:
            self.angle = math.degrees(math.atan2(dy, dx))
    
    def update(self, dt: float):
        self.timer += dt
        if self.timer >= self.duration:
            self._dead = True
    
    def draw(self):
        # 绘制激光
        arcade.draw_line(
            self.start_x, self.start_y,
            self.end_x, self.end_y,
            self.color, self.width
        )
        
        # 绘制激光端点效果
        arcade.draw_circle_filled(self.start_x, self.start_y, self.width/2, self.color)
        arcade.draw_circle_filled(self.end_x, self.end_y, self.width/2, self.color)


class Flame(arcade.Sprite):
    """火焰类 - 用于火焰喷射器等武器"""
    
    def __init__(self, x: float, y: float, angle: float,
                 damage: float, duration: float = 1.0, radius: float = 50,
                 color=None):
        if color is None:
            color = arcade.color.ORANGE
        
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.angle = angle
        self.damage = damage
        self.duration = duration
        self.radius = radius
        self.color = color
        self.timer = 0.0
        self._dead = False
        
        # 火焰移动
        rad = math.radians(angle)
        self.speed = 200
        self.change_x = math.cos(rad) * self.speed
        self.change_y = math.sin(rad) * self.speed
    
    def update(self, dt: float):
        self.timer += dt
        if self.timer >= self.duration:
            self._dead = True
            return
            
        # 移动
        self.center_x += self.change_x * dt
        self.center_y += self.change_y * dt
        
        # 半径随时间减小
        self.radius = max(10, 50 * (1 - self.timer/self.duration))
    
    def draw(self):
        # 绘制火焰（渐变圆形）
        alpha = int(200 * (1 - self.timer/self.duration))
        color_with_alpha = (*self.color[:3], alpha)
        
        arcade.draw_circle_filled(
            self.center_x, self.center_y,
            self.radius, color_with_alpha
        )
        
        # 内层火焰
        inner_color = (255, 100, 0, alpha)
        arcade.draw_circle_filled(
            self.center_x, self.center_y,
            self.radius * 0.6, inner_color
        )


class FrostNova(arcade.Sprite):
    """冰霜新星类 - 用于冰霜新星等武器"""
    
    def __init__(self, x: float, y: float, radius: float,
                 damage: float, slow_percent: float = 40,
                 slow_duration: float = 2.0, color=None):
        if color is None:
            color = (100, 200, 255, 150)
        
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.radius = radius
        self.damage = damage
        self.slow_percent = slow_percent
        self.slow_duration = slow_duration
        self.color = color
        self.timer = 0.0
        self._dead = False
        self.max_radius = radius
    
    def update(self, dt: float):
        self.timer += dt
        if self.timer >= 0.5:  # 冰霜新星持续时间
            self._dead = True
        
        # 半径扩展效果
        if self.timer < 0.3:
            self.radius = self.max_radius * (self.timer / 0.3)
    
    def draw(self):
        # 绘制冰霜新星（渐变圆环）
        alpha = int(150 * (1 - self.timer/0.5))
        color_with_alpha = (*self.color[:3], alpha)
        
        # 外环
        arcade.draw_circle_outline(
            self.center_x, self.center_y,
            self.radius, color_with_alpha, 5
        )
        
        # 内环
        arcade.draw_circle_outline(
            self.center_x, self.center_y,
            self.radius * 0.7, color_with_alpha, 3
        )
        
        # 中心
        arcade.draw_circle_filled(
            self.center_x, self.center_y,
            self.radius * 0.3, color_with_alpha
        )


class TeslaTower(arcade.Sprite):
    """特斯拉电塔类 - 用于特斯拉线圈等武器"""
    
    def __init__(self, x: float, y: float, duration: float = 3.0,
                 arc_rate: float = 1.0, chain_count: int = 3,
                 damage: float = 1, radius: float = 200):
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.duration = duration
        self.arc_rate = arc_rate  # 电弧频率（次/秒）
        self.chain_count = chain_count  # 连锁次数
        self.damage = damage
        self.radius = radius
        self.timer = 0.0
        self.arc_timer = 0.0
        self._dead = False
        self.targets = []  # 当前电弧目标
    
    def update(self, dt: float):
        self.timer += dt
        if self.timer >= self.duration:
            self._dead = True
        
        # 更新电弧计时
        self.arc_timer += dt
        if self.arc_timer >= 1.0 / self.arc_rate:
            self.arc_timer = 0
            # 这里应该寻找敌人并创建电弧
            # 简化：清空目标列表，游戏逻辑会处理
            self.targets = []
    
    def draw(self):
        # 绘制电塔底座
        arcade.draw_circle_filled(
            self.center_x, self.center_y, 20,
            (50, 150, 255, 200)
        )
        
        # 绘制电塔顶部
        arcade.draw_circle_filled(
            self.center_x, self.center_y, 10,
            (100, 200, 255, 255)
        )
        
        # 绘制作用范围
        arcade.draw_circle_outline(
            self.center_x, self.center_y,
            self.radius, (100, 200, 255, 100), 2
        )
        
        # 绘制电弧（如果有目标）
        for target in self.targets:
            arcade.draw_line(
                self.center_x, self.center_y,
                target[0], target[1],
                (200, 200, 255, 200), 3
            )


# ============================================================
# 子弹管理器辅助函数
# ============================================================

def create_bullet_from_data(bullet_data: dict):
    """根据子弹数据创建相应的子弹对象"""
    bullet_type = bullet_data.get('type', 'projectile')
    
    if bullet_type == 'projectile' or bullet_type == 'bullet':
        # 普通子弹 - 支持 'projectile' 和 'bullet' 两种类型
        # 检查是否有 vx/vy（新格式）还是 angle/speed（旧格式）
        if 'vx' in bullet_data and 'vy' in bullet_data:
            # 新格式：直接使用速度向量
            # 计算角度和速度
            vx = bullet_data.get('vx', 0)
            vy = bullet_data.get('vy', 0)
            speed = math.sqrt(vx*vx + vy*vy)
            angle = math.degrees(math.atan2(vy, vx)) if speed > 0 else 0
        else:
            # 旧格式：使用角度和速度
            angle = bullet_data.get('angle', 0)
            speed = bullet_data.get('speed', 300)
        
        bullet = Bullet(
            bullet_data.get('x', 0),
            bullet_data.get('y', 0),
            angle,
            bullet_data.get('damage', 1),
            speed,
            bullet_data.get('is_crit', False),
            bullet_data.get('pierce', 0),
            bullet_data.get('homing', 0.0),
            bullet_data.get('color', None),
            bullet_data.get('radius', None),
            bullet_data.get('range', None)  # max_range 参数
        )
        # 设置武器贴图
        texture_key = bullet_data.get('texture_key')
        if texture_key:
            bullet.set_weapon_texture(texture_key)
        # 普通子弹也传递特殊属性
        SPECIAL_ATTRS = ['life_steal', 'explosion_radius', 'dot_duration', 'damage_per_tick', 'burn_ground', 'burn_dps', 'homing_strength', 'max_range', 'distance_traveled', 'returning', 'hit_enemies', 'slow_aura_radius']
        for attr in SPECIAL_ATTRS:
            if attr in bullet_data:
                setattr(bullet, attr, bullet_data[attr])
        return bullet
    
    elif bullet_type == 'laser':
        # 激光
        return Laser(
            bullet_data.get('start_x', 0),
            bullet_data.get('start_y', 0),
            bullet_data.get('end_x', 0),
            bullet_data.get('end_y', 0),
            bullet_data.get('damage', 1),
            bullet_data.get('duration', 0.5),
            bullet_data.get('width', 10),
            bullet_data.get('color', None)
        )
    
    elif bullet_type == 'flame':
        # 火焰
        return Flame(
            bullet_data.get('x', 0),
            bullet_data.get('y', 0),
            bullet_data.get('angle', 0),
            bullet_data.get('damage', 1),
            bullet_data.get('duration', 1.0),
            bullet_data.get('radius', 50),
            bullet_data.get('color', None)
        )
    
    elif bullet_type == 'frost_nova':
        # 冰霜新星
        return FrostNova(
            bullet_data.get('x', 0),
            bullet_data.get('y', 0),
            bullet_data.get('radius', 150),
            bullet_data.get('damage', 1),
            bullet_data.get('slow_percent', 40),
            bullet_data.get('slow_duration', 2.0),
            bullet_data.get('color', None)
        )
    
    elif bullet_type == 'tesla_tower':
        # 特斯拉电塔
        return TeslaTower(
            bullet_data.get('x', 0),
            bullet_data.get('y', 0),
            bullet_data.get('duration', 3.0),
            bullet_data.get('arc_rate', 1.0),
            bullet_data.get('chain_count', 3),
            bullet_data.get('damage', 1),
            bullet_data.get('radius', 200)
        )
    
    else:
        # 其他类型（holy_hammer, missile, vampire_scythe, time_sphere, flame_stream, aoe_effect等）
        # 用 vx/vy 创建带颜色和大小的子弹
        if 'vx' in bullet_data and 'vy' in bullet_data:
            vx = bullet_data.get('vx', 0)
            vy = bullet_data.get('vy', 0)
            speed = math.sqrt(vx*vx + vy*vy)
            angle = math.degrees(math.atan2(vy, vx)) if speed > 0 else 0
        else:
            angle = bullet_data.get('angle', 0)
            speed = bullet_data.get('speed', 300)
        
        # 特殊类型的颜色和大小
        color = bullet_data.get('color', None)
        radius = bullet_data.get('size', bullet_data.get('radius', None))
        
        # 默认颜色映射
        if color is None:
            type_colors = {
                'holy_hammer': (255, 255, 200),
                'missile': (255, 150, 50),
                'vampire_scythe': (180, 0, 255),
                'time_sphere': (0, 200, 255),
                'flame_stream': (255, 100, 0),
                'aoe_effect': (255, 200, 100),
                'lightning': (200, 200, 255),
                'poison_cloud': (0, 200, 0),
            }
            color = type_colors.get(bullet_type, (255, 255, 100))
        
        bullet = Bullet(
            bullet_data.get('x', 0),
            bullet_data.get('y', 0),
            angle,
            bullet_data.get('damage', 1),
            speed,
            bullet_data.get('is_crit', False),
            bullet_data.get('pierce', 0),
            bullet_data.get('homing', 0.0),
            color,
            radius
        )
        # 特殊类型使用对应武器弹药贴图
        weapon_name_map = {
            'holy_hammer': '圣光之锤',
            'missile': '导弹发射器',
            'vampire_scythe': '吸血镰刀',
            'time_sphere': '时空法球',
            'flame_stream': '火焰喷射器',
            'aoe_effect': '冰霜新星',
            'lightning': '闪电权杖',
            'poison_cloud': '毒雾法杖',
            'frost_nova': '冰霜新星',
        }
        # 优先用texture_key字段，其次用类型映射
        tex_name = bullet_data.get('texture_key')
        if not tex_name:
            tex_name = weapon_name_map.get(bullet_type)
        if tex_name:
            bullet.set_weapon_texture(tex_name)

        # 传递特殊属性（life_steal, explosion_radius, burn_ground 等）到 Bullet 对象上
        SPECIAL_ATTRS = ['life_steal', 'explosion_radius', 'dot_duration', 'damage_per_tick', 'burn_ground', 'burn_dps', 'homing_strength', 'max_range', 'distance_traveled', 'returning', 'hit_enemies', 'slow_aura_radius']
        for attr in SPECIAL_ATTRS:
            if attr in bullet_data:
                setattr(bullet, attr, bullet_data[attr])

        return bullet
