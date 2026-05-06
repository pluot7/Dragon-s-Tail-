"""
新的升级选择面板 - 左右双栏布局
左栏：已有强化列表 + 25格背包 + 4格武器槽
右栏：5个随机选项
底部：进入下一关按钮
"""

import arcade
from typing import List, Tuple, Optional
from utils import config as C
from utils.enums import Rarity, ItemType
from upgrade_system import get_upgrade_display_info, get_weapon_side_name


class UpgradeSelectionPanel:
    """升级选择面板 - 显示武器和强化选项"""
    
    def __init__(self, options: List, skill_points: int, x: float, y: float, width: float, height: float):
        self.options = options  # 选项列表
        self.skill_points = skill_points
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        # 选项按钮（右边面板）
        self.option_buttons = []
        self.selected_option = None
        
        # 创建选项按钮
        self._create_option_buttons()
        
        # 确认按钮
        self.confirm_button = {
            'x': x + width - 80,
            'y': y - height + 40,
            'width': 120,
            'height': 40,
            'text': '确认选择',
            'hovered': False
        }
    
    def _create_option_buttons(self):
        """创建选项按钮"""
        if not self.options:
            return
        
        option_count = len(self.options)
        option_height = min(80, (self.height - 60) / option_count)
        start_y = self.y - 30
        
        for i, option in enumerate(self.options):
            info = get_upgrade_display_info(option)
            if not info:
                continue
            
            btn_y = start_y - i * (option_height + 10)
            
            button = {
                'x': self.x + 10,
                'y': btn_y - option_height,
                'width': self.width - 20,
                'height': option_height,
                'option': option,
                'info': info,
                'hovered': False,
                'selected': False
            }
            self.option_buttons.append(button)
    
    def on_mouse_press(self, x: float, y: float):
        """处理鼠标点击"""
        # 检查确认按钮
        btn = self.confirm_button
        if (btn['x'] <= x <= btn['x'] + btn['width'] and
            btn['y'] <= y <= btn['y'] + btn['height']):
            if self.selected_option is not None:
                return self.selected_option
        
        # 检查选项按钮
        for i, button in enumerate(self.option_buttons):
            if (button['x'] <= x <= button['x'] + button['width'] and
                button['y'] <= y <= button['y'] + button['height']):
                # 取消所有选择
                for b in self.option_buttons:
                    b['selected'] = False
                # 选择当前
                button['selected'] = True
                self.selected_option = button['option']
                break
        
        return None
    
    def on_mouse_motion(self, x: float, y: float):
        """处理鼠标移动"""
        btn = self.confirm_button
        btn['hovered'] = (btn['x'] <= x <= btn['x'] + btn['width'] and
                         btn['y'] <= y <= btn['y'] + btn['height'])
        
        for button in self.option_buttons:
            button['hovered'] = (button['x'] <= x <= button['x'] + button['width'] and
                                button['y'] <= y <= button['y'] + button['height'])
    
    def draw(self):
        """绘制面板"""
        arcade.draw_lrbt_rectangle_filled(
            self.x, self.x + self.width,
            self.y - self.height, self.y,
            (20, 20, 40, 230)
        )
        
        arcade.draw_lrbt_rectangle_outline(
            self.x, self.x + self.width,
            self.y - self.height, self.y,
            (100, 100, 150), 2
        )
        
        # 标题
        title_text = f"选择强化 ({self.skill_points}点技能点)"
        arcade.Text(
            title_text,
            self.x + self.width / 2,
            self.y - 20,
            arcade.color.WHITE,
            18,
            bold=True,
            anchor_x='center'
        ).draw()
        
        for button in self.option_buttons:
            self._draw_option_button(button)
        
        self._draw_confirm_button()
    
    def _draw_option_button(self, button: dict):
        """绘制选项按钮"""
        info = button['info']
        x, y = button['x'], button['y']
        w, h = button['width'], button['height']
        
        if button['selected']:
            bg_color = (80, 80, 120, 255)
        elif button['hovered']:
            bg_color = (50, 50, 80, 255)
        else:
            bg_color = (40, 40, 60, 255)
        
        arcade.draw_lrbt_rectangle_filled(x, x + w, y, y + h, bg_color)
        
        rarity_color = info.get('color', (255, 255, 255))
        if button['selected']:
            border_color = (255, 255, 0)
        elif button['hovered']:
            border_color = rarity_color
        else:
            border_color = (80, 80, 100)
        
        arcade.draw_lrbt_rectangle_outline(x, x + w, y, y + h, border_color, 2)
        
        type_text = ""
        if info['type'] == 'weapon':
            type_text = f"[{get_weapon_side_name(info['data'])}]"
        elif info['type'] == 'base_upgrade':
            level = info.get('level', 1)
            max_stack = info.get('max_stack', 1)
            type_text = f"[基础强化 Lv.{level}/{max_stack}]"
        elif info['type'] == 'special_upgrade':
            type_text = "[特殊强化]"
        
        arcade.Text(
            f"{info['name']} {type_text}",
            x + 15,
            y + h - 25,
            rarity_color,
            16,
            bold=True
        ).draw()
        
        desc_lines = info['description'].split('\n')
        for i, line in enumerate(desc_lines[:2]):
            arcade.Text(
                line,
                x + 15,
                y + h - 50 - i * 18,
                (200, 200, 200),
                14
            ).draw()
    
    def _draw_confirm_button(self):
        """绘制确认按钮"""
        btn = self.confirm_button
        x, y = btn['x'], btn['y']
        w, h = btn['width'], btn['height']
        
        if self.selected_option is None:
            bg_color = (60, 60, 60)
            text_color = (120, 120, 120)
        elif btn['hovered']:
            bg_color = (50, 150, 50)
            text_color = (255, 255, 255)
        else:
            bg_color = (40, 100, 40)
            text_color = (200, 200, 200)
        
        arcade.draw_lrbt_rectangle_filled(x, x + w, y, y + h, bg_color)
        arcade.draw_lrbt_rectangle_outline(x, x + w, y, y + h, (100, 100, 100), 1)
        
        arcade.Text(
            btn['text'],
            x + w / 2,
            y + h / 2,
            text_color,
            14,
            bold=self.selected_option is not None,
            anchor_x='center',
            anchor_y='center'
        ).draw()


class BackpackPanel:
    """背包面板 - 显示已拥有的武器和强化（左侧面板）"""
    
    def __init__(self, x: float, y: float, width: float, height: float,
                 equipped_weapons: List, backpack_items: List,
                 owned_upgrades: dict):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        # 武器槽 (4个)
        self.equipped_weapons = equipped_weapons
        self.slot_size = 50
        self.slot_spacing = 55
        
        # 背包物品 (25格)
        self.backpack_items = backpack_items
        self.bag_cols = 5
        self.bag_rows = 5
        self.bag_cell_size = 40
        self.bag_spacing = 45
        
        # 已拥有强化
        self.owned_upgrades = owned_upgrades
        
        # 选中状态
        self.selected_slot = None
        self.selected_bag_cell = None
    
    def draw(self):
        """绘制背包面板"""
        # 面板背景
        arcade.draw_lrbt_rectangle_filled(
            self.x, self.x + self.width,
            self.y - self.height, self.y,
            (15, 15, 30, 230)
        )
        
        # 面板边框
        arcade.draw_lrbt_rectangle_outline(
            self.x, self.x + self.width,
            self.y - self.height, self.y,
            (100, 100, 150), 2
        )
        
        # 标题
        arcade.Text(
            "背包与装备",
            self.x + self.width / 2,
            self.y - 20,
            arcade.color.WHITE,
            16,
            bold=True,
            anchor_x='center'
        ).draw()
        
        # 武器槽标题
        arcade.Text(
            "武器槽 (下一关使用)",
            self.x + 15,
            self.y - 50,
            (200, 200, 200),
            14
        ).draw()
        
        # 绘制武器槽
        self._draw_weapon_slots()
        
        # 背包标题
        arcade.Text(
            "背包 (25格)",
            self.x + 15,
            self.y - 130,
            (200, 200, 200),
            14
        ).draw()
        
        # 绘制背包格子
        self._draw_backpack_grid()
        
        # 已拥有强化标题
        arcade.Text(
            "已拥有强化",
            self.x + 15,
            self.y - 350,
            (200, 200, 200),
            14
        ).draw()
        
        # 绘制强化列表
        self._draw_upgrades_list()
    
    def _draw_weapon_slots(self):
        """绘制武器槽"""
        start_x = self.x + 15
        start_y = self.y - 85
        
        for i in range(4):
            x = start_x + i * self.slot_spacing
            y = start_y
            
            if i < len(self.equipped_weapons) and self.equipped_weapons[i]:
                bg_color = (50, 80, 50)
            else:
                bg_color = (40, 40, 50)
            
            arcade.draw_lrbt_rectangle_filled(x, x + self.slot_size, y, y + self.slot_size, bg_color)
            
            border_color = (100, 100, 150)
            if self.selected_slot == i:
                border_color = (255, 255, 0)
            
            arcade.draw_lrbt_rectangle_outline(x, x + self.slot_size, y, y + self.slot_size, border_color, 2)
            
            if i < len(self.equipped_weapons) and self.equipped_weapons[i]:
                weapon = self.equipped_weapons[i]
                arcade.Text(
                    weapon.definition.name[:3] if hasattr(weapon, 'definition') else str(weapon)[:3],
                    x + self.slot_size / 2,
                    y + self.slot_size / 2,
                    arcade.color.WHITE,
                    11,
                    anchor_x='center',
                    anchor_y='center'
                ).draw()
            
            arcade.Text(
                str(i + 1),
                x + 5,
                y + self.slot_size - 10,
                (150, 150, 150),
                10
            ).draw()
    
    def _draw_backpack_grid(self):
        """绘制背包格子"""
        start_x = self.x + 15
        start_y = self.y - 165
        
        cell_size = self.bag_cell_size
        
        for row in range(self.bag_rows):
            for col in range(self.bag_cols):
                idx = row * self.bag_cols + col
                x = start_x + col * self.bag_spacing
                y = start_y - row * self.bag_spacing
                
                bg_color = (35, 35, 45)
                arcade.draw_lrbt_rectangle_filled(x, x + cell_size, y, y + cell_size, bg_color)
                
                border_color = (70, 70, 90)
                arcade.draw_lrbt_rectangle_outline(x, x + cell_size, y, y + cell_size, border_color, 1)
                
                if idx < len(self.backpack_items) and self.backpack_items[idx]:
                    item = self.backpack_items[idx]
                    if hasattr(item, 'definition'):
                        arcade.Text(
                            item.definition.name[:2],
                            x + cell_size / 2,
                            y + cell_size / 2,
                            arcade.color.WHITE,
                            10,
                            anchor_x='center',
                            anchor_y='center'
                        ).draw()
    
    def _draw_upgrades_list(self):
        """绘制已拥有强化列表"""
        start_x = self.x + 15
        start_y = self.y - 375
        
        from upgrade_system import BASE_UPGRADES, SPECIAL_UPGRADES
        
        row = 0
        line_height = 18
        
        # 绘制基础强化
        for ut, level in self.owned_upgrades.items():
            if level <= 0:
                continue
            
            # 检查是否是基础强化
            if ut in BASE_UPGRADES:
                defn = BASE_UPGRADES[ut]
                text = f"{defn.name} Lv.{level}"
                color = (150, 150, 150)
            elif ut in SPECIAL_UPGRADES:
                defn = SPECIAL_UPGRADES[ut]
                text = f"{defn.name}"
                color = (200, 200, 100)
            else:
                continue
            
            y = start_y - row * line_height
            if y < self.y - self.height + 10:
                break
            
            arcade.Text(
                text,
                start_x,
                y,
                color,
                12
            ).draw()
            row += 1
    
    def on_mouse_press(self, x: float, y: float):
        """处理鼠标点击"""
        # 检查武器槽
        start_x = self.x + 15
        start_y = self.y - 85
        
        for i in range(4):
            sx = start_x + i * self.slot_spacing
            sy = start_y
            
            if (sx <= x <= sx + self.slot_size and
                sy <= y <= sy + self.slot_size):
                self.selected_slot = i
                return ('equip', i)
        
        # 检查背包格子
        start_y = self.y - 165
        
        for row in range(self.bag_rows):
            for col in range(self.bag_cols):
                idx = row * self.bag_cols + col
                sx = start_x + col * self.bag_spacing
                sy = start_y - row * self.bag_spacing
                
                if (sx <= x <= sx + self.bag_cell_size and
                    sy <= y <= sy + self.bag_cell_size):
                    self.selected_bag_cell = idx
                    return ('backpack', idx)
        
        return None
    
    def on_mouse_motion(self, x: float, y: float):
        """处理鼠标移动"""
        pass


class UpgradeUIManager:
    """升级UI管理器 - 管理升级面板和背包面板"""
    
    def __init__(self, skill_points: int = 3):
        self.skill_points = skill_points
        self.options = []
        self.selection_panel = None
        self.backpack_panel = None
        self.visible = False
        
        # 玩家数据
        self.equipped_weapons = []
        self.backpack_weapons = []
        self.owned_upgrades = {}
    
    def show(self, options: List, skill_points: int = None,
             equipped_weapons: List = None, backpack_weapons: List = None,
             owned_upgrades: dict = None):
        """显示升级面板"""
        if skill_points is not None:
            self.skill_points = skill_points
        
        if equipped_weapons is not None:
            self.equipped_weapons = equipped_weapons
        if backpack_weapons is not None:
            self.backpack_weapons = backpack_weapons
        if owned_upgrades is not None:
            self.owned_upgrades = owned_upgrades
        
        self.options = options
        self.visible = True
        
        # 左边面板 - 背包
        left_panel_x = 50
        left_panel_y = C.WINDOW_HEIGHT - 50
        left_panel_width = 300
        left_panel_height = C.WINDOW_HEIGHT - 100
        
        self.backpack_panel = BackpackPanel(
            left_panel_x, left_panel_y, left_panel_width, left_panel_height,
            self.equipped_weapons, self.backpack_weapons, self.owned_upgrades
        )
        
        # 右边面板 - 选项
        right_panel_x = C.WINDOW_WIDTH - 400
        right_panel_y = C.WINDOW_HEIGHT - 50
        right_panel_width = 350
        right_panel_height = C.WINDOW_HEIGHT - 100
        
        self.selection_panel = UpgradeSelectionPanel(
            options, self.skill_points,
            right_panel_x, right_panel_y, right_panel_width, right_panel_height
        )
    
    def hide(self):
        """隐藏升级面板"""
        self.visible = False
        self.selection_panel = None
        self.backpack_panel = None
    
    def draw(self):
        """绘制"""
        if not self.visible:
            return
        
        # 半透明背景
        arcade.draw_lrbt_rectangle_filled(
            0, C.WINDOW_WIDTH, 0, C.WINDOW_HEIGHT,
            (0, 0, 0, 180)
        )
        
        # 绘制面板
        if self.backpack_panel:
            self.backpack_panel.draw()
        
        if self.selection_panel:
            self.selection_panel.draw()
        
        # 底部 - 进入下一关按钮
        self._draw_next_level_button()
    
    def _draw_next_level_button(self):
        """绘制进入下一关按钮"""
        btn_x = C.WINDOW_WIDTH / 2 - 80
        btn_y = 30
        btn_w = 160
        btn_h = 50
        
        arcade.draw_lrbt_rectangle_filled(btn_x, btn_x + btn_w, btn_y, btn_y + btn_h, (50, 100, 50))
        arcade.draw_lrbt_rectangle_outline(btn_x, btn_x + btn_w, btn_y, btn_y + btn_h, (100, 200, 100), 2)
        
        arcade.Text(
            "进入下一关",
            btn_x + btn_w / 2,
            btn_y + btn_h / 2,
            arcade.color.WHITE,
            16,
            bold=True,
            anchor_x='center',
            anchor_y='center'
        ).draw()
    
    def on_mouse_press(self, x: float, y: float):
        """处理鼠标点击"""
        if not self.visible:
            return None
        
        # 检查进入下一关按钮
        btn_x = C.WINDOW_WIDTH / 2 - 80
        btn_y = 30
        btn_w = 160
        btn_h = 50
        
        if (btn_x <= x <= btn_x + btn_w and btn_y <= y <= btn_y + btn_h):
            return ('next_level', None)
        
        # 先检查选择面板
        if self.selection_panel:
            result = self.selection_panel.on_mouse_press(x, y)
            if result:
                return ('select', result)
        
        # 检查背包面板
        if self.backpack_panel:
            return self.backpack_panel.on_mouse_press(x, y)
        
        return None
    
    def on_mouse_motion(self, x: float, y: float):
        """处理鼠标移动"""
        if self.selection_panel:
            self.selection_panel.on_mouse_motion(x, y)
        
        if self.backpack_panel:
            self.backpack_panel.on_mouse_motion(x, y)
    
    def add_equipped_weapon(self, weapon):
        """添加装备武器"""
        if len(self.equipped_weapons) < 4:
            self.equipped_weapons.append(weapon)
    
    def add_backpack_weapon(self, weapon):
        """添加背包武器"""
        self.backpack_weapons.append(weapon)
    
    def add_upgrade(self, upgrade_type, level: int = 1):
        """添加强化"""
        if upgrade_type in self.owned_upgrades:
            self.owned_upgrades[upgrade_type] += level
        else:
            self.owned_upgrades[upgrade_type] = level
    
    def get_upgrade_level(self, upgrade_type) -> int:
        """获取强化等级"""
        return self.owned_upgrades.get(upgrade_type, 0)
