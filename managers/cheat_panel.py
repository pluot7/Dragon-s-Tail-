"""
临时作弊面板 - 用于测试游戏强化
放在强化面板右侧，包含所有强化和武器
选择时不受技能点限制
"""

import arcade
from typing import List, Optional, TYPE_CHECKING

from utils.enums import (
    Rarity, ItemType, BaseUpgradeType, SpecialUpgradeType, WeaponType,
    get_weapon_display_name, get_upgrade_display_name, get_rarity_color
)
from managers.weapon_definitions import get_weapon_definition

if TYPE_CHECKING:
    from game import GameWindow


class CheatPanel:
    """作弊面板 - 显示所有武器和强化，点击直接获得"""
    
    def __init__(self, game: 'GameWindow', x: float, y: float, width: float, height: float):
        self.game = game
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        # 滚动偏移
        self.scroll_offset = 0
        self.max_scroll = 0
        
        # 鼠标悬停
        self.hovered_item = None
        
        # 分类折叠状态（默认全部折叠，点击标题展开）
        self.expanded = {
            'weapons_tech': False,
            'weapons_magic': False,
            'base_upgrades': False,
            'special_upgrades': False
        }
        
        # 预计算所有项目
        self._build_items()
    
    def _build_items(self):
        """构建所有可选项"""
        self.items = []
        
        # 科技侧武器
        tech_weapons = [
            WeaponType.TECH_MACHINE_GUN,
            WeaponType.TECH_SHOTGUN,
            WeaponType.TECH_LASER_RIFLE,
            WeaponType.TECH_MISSILE_LAUNCHER,
            WeaponType.TECH_RAILGUN,
            WeaponType.TECH_FLAMETHROWER,
            WeaponType.TECH_GAUSS_RIFLE,
            WeaponType.TECH_TESLA_COIL,
        ]
        self.items.append(('weapons_tech', "【科技侧武器】", None))
        for wt in tech_weapons:
            self.items.append(('weapon', get_weapon_display_name(wt), wt))
        
        # 魔法侧武器
        magic_weapons = [
            WeaponType.MAGIC_ARCANE_MISSILE,
            WeaponType.MAGIC_FIREBALL_STAFF,
            WeaponType.MAGIC_FROST_NOVA,
            WeaponType.MAGIC_LIGHTNING_ROD,
            WeaponType.MAGIC_HOLY_HAMMER,
            WeaponType.MAGIC_POISON_MIST,
            WeaponType.MAGIC_TIME_SPHERE,
            WeaponType.MAGIC_VAMPIRE_SCYTHE,
        ]
        self.items.append(('weapons_magic', "【魔法侧武器】", None))
        for wt in magic_weapons:
            self.items.append(('weapon', get_weapon_display_name(wt), wt))
        
        # 基础强化（排除已删除的RANGE和PROJECTILE_SPEED）
        deleted_base = {BaseUpgradeType.RANGE, BaseUpgradeType.PROJECTILE_SPEED}
        base_upgrades = [u for u in BaseUpgradeType if u not in deleted_base]
        self.items.append(('base_upgrades', "【基础强化】", None))
        for ut in base_upgrades:
            self.items.append(('base_upgrade', get_upgrade_display_name(ut), ut))
        
        # 特殊强化
        special_upgrades = list(SpecialUpgradeType)
        self.items.append(( 'special_upgrades', "【特殊强化】", None))
        for ut in special_upgrades:
            self.items.append(('special_upgrade', get_upgrade_display_name(ut), ut))
    
    def on_mouse_press(self, x: float, y: float, button: int) -> Optional[tuple]:
        """处理鼠标点击，返回 (action, item) 或 None"""
        if button != 1:  # 只处理左键
            return None
        
        # 检查是否在面板内
        if not (self.x <= x <= self.x + self.width and
                self.y - self.height <= y <= self.y):
            return None
        
        # 计算点击的项
        item_height = 22
        header_height = 26
        start_y = self.y - 30 + self.scroll_offset
        
        current_y = start_y
        skip_till_header = False  # 跳过所有子项直到下一分类标题
        for item in self.items:
            item_type, name, data = item
            
            if item_type in ('weapons_tech', 'weapons_magic', 'base_upgrades', 'special_upgrades'):
                # 遇到分类标题，重置跳过标志
                skip_till_header = False
                # 这是分类标题
                if self.expanded.get(item_type, True):
                    # 展开状态，标题可点击折叠
                    if current_y - header_height <= y <= current_y:
                        self.expanded[item_type] = False
                        return None
                    current_y -= header_height
                else:
                    # 折叠状态，标题可点击展开
                    if current_y - header_height <= y <= current_y:
                        self.expanded[item_type] = True
                        return None
                    current_y -= header_height
                    skip_till_header = True  # 标记跳过子项
                    continue
            else:
                if skip_till_header:
                    # 折叠状态，跳过所有子项
                    continue
                # 这是具体项
                if current_y - item_height <= y <= current_y:
                    # 点击了这个项
                    return (item_type, data)
                current_y -= item_height
        
        return None
    
    def on_mouse_scroll(self, x: float, y: float, scroll_y: int):
        """处理鼠标滚轮"""
        if not (self.x <= x <= self.x + self.width and
                self.y - self.height <= y <= self.y):
            return
        
        # 计算最大滚动量
        self._calc_max_scroll()
        
        # 滚动
        scroll_speed = 30
        self.scroll_offset += scroll_y * scroll_speed
        self.scroll_offset = max(0, min(self.scroll_offset, self.max_scroll))
    
    def on_mouse_motion(self, x: float, y: float):
        """处理鼠标移动"""
        if not (self.x <= x <= self.x + self.width and
                self.y - self.height <= y <= self.y):
            self.hovered_item = None
            return
        
        # 计算悬停的项
        item_height = 22
        header_height = 26
        start_y = self.y - 30 + self.scroll_offset
        
        current_y = start_y
        skip_till_header = False
        for item in self.items:
            item_type, name, data = item
            
            if item_type in ('weapons_tech', 'weapons_magic', 'base_upgrades', 'special_upgrades'):
                skip_till_header = False
                if self.expanded.get(item_type, True):
                    current_y -= header_height
                else:
                    current_y -= header_height
                    skip_till_header = True
                    continue
            else:
                if skip_till_header:
                    continue
                if current_y - item_height <= y <= current_y:
                    self.hovered_item = item
                    return
                current_y -= item_height
        
        self.hovered_item = None
    
    def _calc_max_scroll(self):
        """计算最大滚动量"""
        item_height = 22
        header_height = 26
        total_height = 0
        
        for item in self.items:
            item_type, name, data = item
            if item_type in ('weapons_tech', 'weapons_magic', 'base_upgrades', 'special_upgrades'):
                total_height += header_height
                if not self.expanded.get(item_type, True):
                    continue
            else:
                total_height += item_height
        
        visible_height = self.height - 40
        self.max_scroll = max(0, total_height - visible_height)
    
    def draw(self):
        """绘制作弊面板"""
        # 面板背景（红色调表示作弊）
        arcade.draw_lrbt_rectangle_filled(
            self.x, self.x + self.width,
            self.y - self.height, self.y,
            (40, 15, 15, 230)
        )
        
        # 面板边框
        arcade.draw_lrbt_rectangle_outline(
            self.x, self.x + self.width,
            self.y - self.height, self.y,
            (200, 100, 100), 2
        )
        
        # 标题
        arcade.Text(
            "🔧 作弊面板",
            self.x + self.width / 2,
            self.y - 15,
            (255, 200, 200),
            16,
            bold=True,
            anchor_x='center'
        ).draw()
        
        # 绘制项目列表
        self._draw_items()
    
    def _draw_items(self):
        """绘制项目列表"""
        item_height = 22
        header_height = 26
        start_y = self.y - 30 + self.scroll_offset
        
        current_y = start_y
        skip_till_header = False
        
        for item in self.items:
            item_type, name, data = item
            
            if item_type in ('weapons_tech', 'weapons_magic', 'base_upgrades', 'special_upgrades'):
                # 遇到分类标题，重置跳过标志
                skip_till_header = False
                # 分类标题
                self._draw_header(current_y, item_type, name)
                if self.expanded.get(item_type, True):
                    current_y -= header_height
                else:
                    current_y -= header_height
                    skip_till_header = True
                    continue
            else:
                # 折叠状态跳过子项，不绘制
                if skip_till_header:
                    continue
                # 检查是否在可见范围内
                if current_y < self.y - self.height - item_height:
                    break
                if current_y > self.y + item_height:
                    current_y -= item_height
                    continue
                # 具体项
                is_hovered = self.hovered_item == item
                self._draw_item(current_y, item_type, name, data, is_hovered)
                current_y -= item_height
    
    def _draw_header(self, y: float, header_type: str, name: str):
        """绘制分类标题"""
        expanded = self.expanded.get(header_type, True)
        prefix = "▼ " if expanded else "▶ "
        
        # 背景
        arcade.draw_lrbt_rectangle_filled(
            self.x + 5, self.x + self.width - 5,
            y - 24, y,
            (60, 30, 30)
        )
        
        # 文字
        arcade.Text(
            prefix + name,
            self.x + 10,
            y - 12,
            (255, 180, 180),
            13,
            bold=True,
            anchor_y='center'
        ).draw()
    
    def _draw_item(self, y: float, item_type: str, name: str, data, is_hovered: bool):
        """绘制具体项"""
        # 背景色
        if is_hovered:
            bg_color = (80, 50, 50)
        else:
            bg_color = (50, 30, 30)
        
        arcade.draw_lrbt_rectangle_filled(
            self.x + 10, self.x + self.width - 10,
            y - 20, y - 2,
            bg_color
        )
        
        # 根据类型选择颜色
        if item_type == 'weapon':
            # 获取武器稀有度
            weapon_def = get_weapon_definition(data)
            if weapon_def:
                color = get_rarity_color(weapon_def.rarity)
            else:
                color = (200, 200, 200)
            prefix = "🔫 "
        elif item_type == 'base_upgrade':
            color = (100, 200, 100)  # 绿色
            prefix = "⬆️ "
        elif item_type == 'special_upgrade':
            color = (255, 200, 100)  # 橙色
            prefix = "⭐ "
        else:
            color = (200, 200, 200)
            prefix = "• "
        
        # 文字
        arcade.Text(
            prefix + name,
            self.x + 15,
            y - 11,
            color,
            12,
            anchor_y='center'
        ).draw()
        
        # 悬停时显示提示
        if is_hovered:
            arcade.Text(
                "点击获得",
                self.x + self.width - 60,
                y - 11,
                (255, 255, 100),
                10,
                anchor_y='center'
            ).draw()
