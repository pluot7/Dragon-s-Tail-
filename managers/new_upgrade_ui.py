"""
新的升级选择面板 - 按用户要求布局
左栏:已有强化列表 + 25格背包 + 4格武器槽
右栏:5个随机选项
底部:进入下一关按钮
"""

import arcade
from typing import List, Tuple, Optional, TYPE_CHECKING
import random

from utils.enums import Rarity, ItemType, BaseUpgradeType, SpecialUpgradeType, WeaponType
from managers.weapon_definitions import get_weapon_definition, ALL_WEAPONS
from managers.cheat_panel import CheatPanel

if TYPE_CHECKING:
    from game import GameWindow


class UpgradeOption:
    """升级选项 - 兼容 upgrade_system_new.py 的选项"""
    def __init__(self, item_type, item_id=None, cost: int = 1, **kwargs):
        # 兼容两种格式
        # 1. upgrade_system_new.py 格式: item_type, rarity, name, description, weapon_type/upgrade_type
        # 2. 旧格式: item_type, item_id, cost
        self.item_type = item_type
        self.cost = cost

        # 从 kwargs 或直接参数获取其他属性
        if hasattr(item_id, 'rarity'):
            # 如果 item_id 是 upgrade_system_new.py 的 UpgradeOption 对象
            self._from_upgrade_system_option(item_id)
        elif isinstance(item_id, (int, str)) or item_id is None:
            # 旧格式
            self.item_id = item_id
            self._load_info()
        else:
            # 其他情况,尝试从 kwargs 获取
            self.item_id = kwargs.get('item_id', item_id)
            self.name = kwargs.get('name', "")
            self.description = kwargs.get('description', "")
            self.rarity = kwargs.get('rarity', Rarity.COMMON)
            self.level = kwargs.get('level', 1)
            self.max_level = kwargs.get('max_level', 1)

    def _from_upgrade_system_option(self, option):
        """从 upgrade_system_new.py 的 UpgradeOption 对象加载数据"""
        from upgrade_system_new import UpgradeOption as NewUpgradeOption

        if isinstance(option, NewUpgradeOption):
            # 复制属性
            self.rarity = option.rarity
            self.name = option.name
            self.description = option.description
            self.level = getattr(option, 'level', 1)
            self.max_level = 1  # 默认

            # 设置 item_id
            if option.item_type == ItemType.WEAPON and option.weapon_type:
                self.item_id = option.weapon_type
            elif option.item_type in (ItemType.BASE_UPGRADE, ItemType.SPECIAL_UPGRADE) and option.upgrade_type:
                self.item_id = option.upgrade_type
            else:
                self.item_id = None

            # 保留 weapon_type / upgrade_type 引用,让 record_selection 能访问
            self.weapon_type = option.weapon_type if option.item_type == ItemType.WEAPON else None
            self.upgrade_type = option.upgrade_type if option.item_type != ItemType.WEAPON else None
        else:
            # 不是期望的类型,使用默认值
            self.item_id = None
            self.name = ""
            self.description = ""
            self.rarity = Rarity.COMMON
            self.level = 1
            self.max_level = 1

    def _load_info(self):
        """加载选项信息 - 兼容旧版"""
        if self.item_type == ItemType.WEAPON:
            from managers.weapon_definitions import get_weapon_definition
            weapon_def = get_weapon_definition(self.item_id)
            if weapon_def:
                self.name = weapon_def.name
                self.description = weapon_def.description
                self.rarity = weapon_def.rarity
        elif self.item_type == ItemType.BASE_UPGRADE:
            from upgrade_system_new import get_upgrade_option_generator
            generator = get_upgrade_option_generator()
            option = generator.get_option_by_type(ItemType.BASE_UPGRADE, self.item_id)
            if option:
                self.name = option.get_display_name()
                self.description = option.description
                self.rarity = option.rarity
        elif self.item_type == ItemType.SPECIAL_UPGRADE:
            from upgrade_system_new import get_upgrade_option_generator
            generator = get_upgrade_option_generator()
            option = generator.get_option_by_type(ItemType.SPECIAL_UPGRADE, self.item_id)
            if option:
                self.name = option.get_display_name()
                self.description = option.description
                self.rarity = option.rarity

class BackpackPanel:
    """背包面板 - 显示已拥有的武器和强化(左侧面板)"""

    def __init__(self, x: float, y: float, width: float, height: float,
                 equipped_weapons: List, backpack_items: List,
                 owned_upgrades: dict, game=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.game = game  # 引用游戏实例

        # 武器槽 (4个)
        self.equipped_weapons = equipped_weapons
        self.slot_size = 60
        self.slot_spacing = 70

        # 背包物品 (25格)
        self.backpack_items = backpack_items
        self.bag_cols = 5
        self.bag_rows = 5
        self.bag_cell_size = 50
        self.bag_spacing = 55

        # 已拥有强化(格式:{'base': {BaseUpgradeType: level, ...}, 'special': {SpecialUpgradeType, ...}})
        if isinstance(owned_upgrades, dict) and 'base' in owned_upgrades:
            self.owned_base = owned_upgrades.get('base', {})
            self.owned_special = owned_upgrades.get('special', set())
        else:
            # 兼容旧格式
            self.owned_base = owned_upgrades if isinstance(owned_upgrades, dict) else {}
            self.owned_special = set()

        # 选中状态
        self.selected_slot = None
        self.selected_bag_cell = None

        # 拖拽状态
        self.dragging = False
        self.drag_item = None
        self.drag_source = None  # ('slot', index) 或 ('bag', index)
        self.mouse_x = 0
        self.mouse_y = 0

    def on_mouse_press(self, x: float, y: float, button: int) -> bool:
        """处理鼠标按下 - 开始拖拽"""
        if button != 1:  # 只处理左键
            return False

        # 获取 backpack
        bp = None
        if self.game and hasattr(self.game, 'player') and self.game.player:
            bp = getattr(self.game.player, 'backpack', None)

        # 检查武器槽
        slot_idx = self._get_weapon_slot_at(x, y)
        if slot_idx is not None and bp:
            weapon_slots = getattr(bp, 'weapon_slots', [])
            if slot_idx < len(weapon_slots) and weapon_slots[slot_idx] is not None:
                self.dragging = True
                self.drag_item = weapon_slots[slot_idx]
                self.drag_source = ('slot', slot_idx)
                self.mouse_x = x
                self.mouse_y = y
                return True

        # 检查背包格
        bag_idx = self._get_backpack_cell_at(x, y)
        if bag_idx is not None and bp:
            if bag_idx < len(bp.backpack_items) and bp.backpack_items[bag_idx]:
                item = bp.backpack_items[bag_idx]
                self.dragging = True
                self.drag_item = item
                self.drag_source = ('bag', bag_idx)
                self.mouse_x = x
                self.mouse_y = y
                return True

        return False

    def on_mouse_release(self, x: float, y: float, button: int) -> bool:
        """处理鼠标释放 - 放置物品"""
        if not self.dragging or button != 1:
            return False

        moved = False

        # 获取 backpack
        bp = None
        if self.game and hasattr(self.game, 'player') and self.game.player:
            bp = getattr(self.game.player, 'backpack', None)

        # 检查放置位置
        slot_idx = self._get_weapon_slot_at(x, y)
        bag_idx = self._get_backpack_cell_at(x, y)

        if slot_idx is not None:
            # 放置到武器槽
            if self.drag_source[0] == 'bag':
                # 从背包移动到武器槽
                if bp:
                    if bp.move_to_weapon_slot(self.drag_source[1], slot_idx):
                        moved = True
            elif self.drag_source[0] == 'slot':
                # 武器槽之间移动(交换)
                if bp and slot_idx != self.drag_source[1]:
                    weapon_slots = getattr(bp, 'weapon_slots', [])
                    if slot_idx < len(weapon_slots) and self.drag_source[1] < len(weapon_slots):
                        weapon_slots[self.drag_source[1]], weapon_slots[slot_idx] = \
                            weapon_slots[slot_idx], weapon_slots[self.drag_source[1]]
                        moved = True

        elif bag_idx is not None:
            # 放置到背包格
            if self.drag_source[0] == 'slot':
                # 从武器槽移动到背包 - 检查武器数量限制
                if bp:
                    weapon_slots = getattr(bp, 'weapon_slots', [])
                    # 计算武器槽中非空槽位数量
                    equipped_count = sum(1 for w in weapon_slots if w is not None)
                    if equipped_count <= 1:
                        # 只剩1个武器时不能拆下
                        print(f"[UI] 武器槽只剩1个武器,不允许拆卸(必须保留至少1个武器)")
                        pass  # 不移动
                    else:
                        if bp.move_to_backpack(self.drag_source[1], bag_idx):
                            moved = True
            elif self.drag_source[0] == 'bag':
                # 背包内移动
                if bp and self.drag_source[1] != bag_idx:
                    bp.backpack_items[self.drag_source[1]], bp.backpack_items[bag_idx] = \
                        bp.backpack_items[bag_idx], bp.backpack_items[self.drag_source[1]]
                    moved = True

        # 重置拖拽状态
        self.dragging = False
        self.drag_item = None
        self.drag_source = None

        return moved

    def on_mouse_motion(self, x: float, y: float):
        """处理鼠标移动 - 更新拖拽位置"""
        self.mouse_x = x
        self.mouse_y = y

    def _get_weapon_slot_at(self, x: float, y: float) -> Optional[int]:
        """获取鼠标位置对应的武器槽索引"""
        start_x = self.x + 15
        start_y = self.y - 85

        for i in range(4):
            slot_x = start_x + i * self.slot_spacing
            slot_y = start_y

            if (slot_x <= x <= slot_x + self.slot_size and
                slot_y <= y <= slot_y + self.slot_size):
                return i

        return None

    def _get_backpack_cell_at(self, x: float, y: float) -> Optional[int]:
        """获取鼠标位置对应的背包格索引"""
        start_x = self.x + 15
        start_y = self.y - 165

        for row in range(self.bag_rows):
            for col in range(self.bag_cols):
                cell_x = start_x + col * self.bag_spacing
                cell_y = start_y - row * self.bag_spacing
                idx = row * self.bag_cols + col

                if (cell_x <= x <= cell_x + self.bag_cell_size and
                    cell_y <= y <= cell_y + self.bag_cell_size):
                    return idx

        return None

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

        # 绘制强化列表(标题在 _draw_upgrades_list 中)
        self._draw_upgrades_list()

        # 绘制正在拖拽的物品
        if self.dragging and self.drag_item:
            self._draw_dragging_item()

    def _draw_dragging_item(self):
        """绘制正在拖拽的物品"""
        if not self.drag_item:
            return

        x = self.mouse_x
        y = self.mouse_y

        # 获取物品定义
        if hasattr(self.drag_item, 'definition'):
            item_def = self.drag_item.definition
        elif hasattr(self.drag_item, 'data'):
            item_def = self.drag_item.data
        else:
            item_def = None

        # 绘制半透明物品
        if item_def and hasattr(item_def, 'name'):
            from managers.texture_manager import texture_manager
            tex = texture_manager.get_weapon_texture(item_def.name)
            if tex:
                arcade.draw_texture_rect(
                    tex,
                    arcade.rect.XYWH(x, y, self.slot_size - 5, self.slot_size - 5),
                    alpha=200
                )
            else:
                # 降级为文字显示
                arcade.Text(
                    item_def.name[:3],
                    x, y,
                    (255, 255, 255, 200),
                    14,
                    anchor_x='center',
                    anchor_y='center'
                ).draw()

    def _draw_weapon_slots(self):
        """绘制武器槽 - 显示立绘(从 backpack.weapon_slots 读取)"""
        start_x = self.x + 15
        start_y = self.y - 85

        # 获取 backpack.weapon_slots
        weapon_slots_data = []
        if self.game and hasattr(self.game, 'player') and self.game.player:
            bp = getattr(self.game.player, 'backpack', None)
            if bp:
                weapon_slots_data = getattr(bp, 'weapon_slots', [])

        for i in range(4):
            x = start_x + i * self.slot_spacing
            y = start_y

            # 获取武器数据
            has_weapon = False
            weapon_def = None
            if i < len(weapon_slots_data) and weapon_slots_data[i] is not None:
                # 如果正在拖拽这个槽位的武器,则不绘制
                if self.dragging and self.drag_source and self.drag_source[0] == 'slot' and self.drag_source[1] == i:
                    has_weapon = False
                else:
                    has_weapon = True
                    slot_item = weapon_slots_data[i]
                    if hasattr(slot_item, 'data'):
                        weapon_def = slot_item.data

            # 槽位背景
            bg_color = (50, 100, 50) if has_weapon else (40, 40, 50)
            arcade.draw_lrbt_rectangle_filled(x, x + self.slot_size, y, y + self.slot_size, bg_color)

            # 边框颜色(正在拖拽的槽位高亮)
            border_color = (100, 100, 150)
            if self.dragging and self.drag_source and self.drag_source[0] == 'slot' and self.drag_source[1] == i:
                border_color = (255, 255, 0)
            arcade.draw_lrbt_rectangle_outline(x, x + self.slot_size, y, y + self.slot_size, border_color, 2)

            # 绘制武器立绘
            if has_weapon and weapon_def:
                from managers.texture_manager import texture_manager
                tex = texture_manager.get_weapon_texture(weapon_def.name)
                if tex:
                    arcade.draw_texture_rect(
                        tex,
                        arcade.rect.XYWH(x + self.slot_size/2, y + self.slot_size/2,
                                       self.slot_size - 10, self.slot_size - 10)
                    )
                else:
                    # 降级为文字显示
                    arcade.Text(
                        weapon_def.name[:3],
                        x + self.slot_size / 2,
                        y + self.slot_size / 2,
                        arcade.color.WHITE,
                        12,
                        anchor_x='center',
                        anchor_y='center'
                    ).draw()

            # 槽位编号
            arcade.Text(
                str(i + 1),
                x + 5,
                y + self.slot_size - 10,
                (150, 150, 150),
                10
            ).draw()

    def _draw_backpack_grid(self):
        """绘制背包格子 - 显示立绘"""
        start_x = self.x + 15
        start_y = self.y - 165

        cell_size = self.bag_cell_size

        for row in range(self.bag_rows):
            for col in range(self.bag_cols):
                idx = row * self.bag_cols + col
                x = start_x + col * self.bag_spacing
                y = start_y - row * self.bag_spacing

                # 获取物品数据
                has_item = False
                item_data = None
                if self.game and hasattr(self.game, 'player') and hasattr(self.game.player, 'backpack'):
                    backpack = self.game.player.backpack
                    if idx < len(backpack.backpack_items) and backpack.backpack_items[idx]:
                        # 如果正在拖拽这个格子的物品,则不绘制
                        if self.dragging and self.drag_source and self.drag_source[0] == 'bag' and self.drag_source[1] == idx:
                            has_item = False
                        else:
                            has_item = True
                            item = backpack.backpack_items[idx]
                            if hasattr(item, 'data'):
                                item_data = item.data

                # 格子背景
                bg_color = (50, 70, 50) if has_item else (35, 35, 45)
                arcade.draw_lrbt_rectangle_filled(x, x + cell_size, y, y + cell_size, bg_color)

                # 边框颜色(正在拖拽的格子高亮)
                border_color = (70, 70, 90)
                if self.dragging and self.drag_source and self.drag_source[0] == 'bag' and self.drag_source[1] == idx:
                    border_color = (255, 255, 0)
                arcade.draw_lrbt_rectangle_outline(x, x + cell_size, y, y + cell_size, border_color, 1)

                # 绘制物品立绘
                if has_item and item_data:
                    from managers.texture_manager import texture_manager
                    if hasattr(item_data, 'name'):
                        tex = texture_manager.get_weapon_texture(item_data.name)
                        if tex:
                            arcade.draw_texture_rect(
                                tex,
                                arcade.rect.XYWH(x + cell_size/2, y + cell_size/2,
                                               cell_size - 8, cell_size - 8)
                            )
                        else:
                            # 降级为文字显示
                            arcade.Text(
                                item_data.name[:2],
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

        from utils.enums import get_upgrade_display_name, BaseUpgradeType, SpecialUpgradeType

        row = 0
        line_height = 18
        max_rows = 12  # 防止溢出

        # 标题
        arcade.Text("已拥有强化", start_x, start_y + 5, (200, 200, 200), 12, bold=True).draw()
        start_y -= 20

        # 基础强化
        for ut, level in self.owned_base.items():
            if level <= 0 or row >= max_rows:
                continue
            try:
                display_name = get_upgrade_display_name(ut)
            except:
                display_name = str(ut).split('.')[-1]
            text = f"{display_name} Lv.{level}"
            y = start_y - row * line_height
            if y < self.y - self.height + 10:
                break
            arcade.Text(text, start_x, y, (140, 200, 140), 11).draw()
            row += 1

        # 特殊强化
        for ut in self.owned_special:
            if row >= max_rows:
                break
            try:
                display_name = get_upgrade_display_name(ut)
            except:
                display_name = str(ut).split('.')[-1]
            text = f"✦ {display_name}"
            y = start_y - row * line_height
            if y < self.y - self.height + 10:
                break
            arcade.Text(text, start_x, y, (220, 200, 100), 11).draw()
            row += 1


class UpgradeSelectionPanel:
    """升级选择面板 - 显示武器和强化选项(右侧面板)"""

    def __init__(self, options: List, skill_points: int, x: float, y: float, width: float, height: float):
        self.options = options
        self.skill_points = skill_points
        self.x = x
        self.y = y
        self.width = width
        self.height = height

        self.visible = True  # 面板可见性

        # 选项按钮
        self.option_buttons = []
        self.selected_option = None

        # 创建选项按钮
        self._create_option_buttons()

    def _create_option_buttons(self):
        """创建选项按钮"""
        if not self.options:
            return

        option_count = len(self.options)
        option_height = min(80, (self.height - 80) / option_count)
        start_y = self.y - 40

        for i, option in enumerate(self.options):
            btn_y = start_y - i * (option_height + 10)

            button = {
                'x': self.x + 10,
                'y': btn_y - option_height,
                'width': self.width - 20,
                'height': option_height,
                'option': option,
                'hovered': False,
                'selected': False
            }
            self.option_buttons.append(button)

    def on_mouse_press(self, x: float, y: float):
        """处理鼠标点击"""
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
                return ('select', button['option'])

        # UpgradeSelectionPanel 只处理选项选择
        # 确认和跳过按钮由 NewUpgradeUI 处理
        return None


    def show_no_more_upgrades(self):
        """显示没有更多强化选项,只保留跳过/进入下一关按钮"""
        # Hide selection panel
        if self.selection_panel:
            self.selection_panel.visible = False
        # Disable confirm button
        self.confirm_button['enabled'] = False
        self.confirm_button['visible'] = False
        self._no_more = True  # 标记已选完

    def on_mouse_motion(self, x: float, y: float):
        """处理鼠标移动"""
        for button in self.option_buttons:
            button['hovered'] = (button['x'] <= x <= button['x'] + button['width'] and
                                button['y'] <= y <= button['y'] + button['height'])

    def draw(self):
        """绘制面板"""
        if not self.visible:
            return
        # 面板背景
        arcade.draw_lrbt_rectangle_filled(
            self.x, self.x + self.width,
            self.y - self.height, self.y,
            (20, 20, 40, 230)
        )

        # 面板边框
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

    def _draw_option_button(self, button: dict):
        """绘制选项按钮"""
        option = button['option']
        x, y = button['x'], button['y']
        w, h = button['width'], button['height']

        # 稀有度颜色
        rarity_colors = {
            Rarity.COMMON: (180, 180, 180),
            Rarity.UNCOMMON: (0, 200, 100),
            Rarity.RARE: (80, 120, 255),
            Rarity.EPIC: (180, 80, 255),
            Rarity.LEGENDARY: (255, 150, 0),
        }
        rarity_color = rarity_colors.get(option.rarity, (255, 255, 255))

        if button['selected']:
            bg_color = (40, 100, 80, 255)  # 选中时深绿色背景
        elif button['hovered']:
            bg_color = (50, 50, 80, 255)
        else:
            bg_color = (40, 40, 60, 255)

        arcade.draw_lrbt_rectangle_filled(x, x + w, y, y + h, bg_color)

        if button['selected']:
            border_color = (100, 255, 150)  # 选中时亮绿色边框
            # 外层光晕
            arcade.draw_lrbt_rectangle_outline(x - 2, x + w + 2, y - 2, y + h + 2, (100, 255, 150, 80), 4)
        elif button['hovered']:
            border_color = rarity_color
        else:
            border_color = (80, 80, 100)

        arcade.draw_lrbt_rectangle_outline(x, x + w, y, y + h, border_color, 3 if button['selected'] else 2)

        # 选中时添加勾选标记
        if button['selected']:
            arcade.Text("✓", x + w - 30, y + h - 25, (100, 255, 150), 20, bold=True).draw()

        # 选项类型
        type_text = ""
        if option.item_type == ItemType.WEAPON:
            type_text = "[武器]"
        elif option.item_type == ItemType.BASE_UPGRADE:
            level = getattr(option, 'level', 1)
            max_stack = getattr(option, 'max_level', 1)
            type_text = f"[基础强化 Lv.{level}/{max_stack}]"
        elif option.item_type == ItemType.SPECIAL_UPGRADE:
            type_text = "[特殊强化]"

        arcade.Text(
            f"{option.name} {type_text}",
            x + 15,
            y + h - 25,
            rarity_color,
            16,
            bold=True
        ).draw()

        # 描述
        desc_lines = option.description.split('\n')
        for i, line in enumerate(desc_lines[:2]):
            arcade.Text(
                line,
                x + 15,
                y + h - 50 - i * 18,
                (200, 200, 200),
                14
            ).draw()

        # 消耗
        arcade.Text(
            f"消耗: {option.cost}点",
            x + w - 80,
            y + h - 25,
            (255, 200, 100),
            12
        ).draw()


class NewUpgradeUI:
    """新的升级UI管理器 - 按用户要求的布局"""

    def __init__(self, game: 'GameWindow'):
        self.game = game
        self.width = game.width
        self.height = game.height

        # 面板尺寸
        self.panel_padding = 20
        self.left_panel_width = 320
        self.right_panel_width = 400
        self.cheat_panel_width = 280  # 作弊面板宽度
        self.panel_height = self.height - 2 * self.panel_padding - 80  # 留出底部按钮空间

        # 左面板 - 背包
        self.left_panel_x = self.panel_padding
        self.left_panel_y = self.height - self.panel_padding - 80

        # 右面板 - 选项
        self.right_panel_x = self.left_panel_x + self.left_panel_width + self.panel_padding
        self.right_panel_y = self.height - self.panel_padding - 80

        # 作弊面板 - 最右侧
        self.cheat_panel_x = self.right_panel_x + self.right_panel_width + self.panel_padding
        self.cheat_panel_y = self.height - self.panel_padding - 80

        # 面板实例
        self.backpack_panel: Optional[BackpackPanel] = None
        self.selection_panel: Optional[UpgradeSelectionPanel] = None
        self.cheat_panel: Optional[CheatPanel] = None  # 作弊面板

        # 确认按钮
        self.confirm_button = {
            'x': self.width // 2 - 80,
            'y': 30,
            'width': 160,
            'height': 50,
            'text': '确认选择',
            'hovered': False,
            'enabled': False
        }

        self.skip_button = {
            'x': self.width // 2 + 100,
            'y': 30,
            'width': 160,
            'height': 50,
            'text': '进入下一关',
            'hovered': False
        }

        # 数据
        self.skill_points = 3
        self.options: List[UpgradeOption] = []
        self.selected_option: Optional[UpgradeOption] = None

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

        # 处理选项
        self.options = []
        for opt in options:
            if isinstance(opt, UpgradeOption):
                # 已经是本模块的 UpgradeOption 类
                self.options.append(opt)
            elif hasattr(opt, '__class__') and opt.__class__.__name__ == 'UpgradeOption':
                # 可能是 upgrade_system_new.py 的 UpgradeOption 类
                try:
                    # 尝试导入 upgrade_system_new 的 UpgradeOption
                    from upgrade_system_new import UpgradeOption as NewUpgradeOption
                    if isinstance(opt, NewUpgradeOption):
                        # 转换为本模块的 UpgradeOption
                        converted = UpgradeOption(opt.item_type, opt, cost=1)
                        self.options.append(converted)
                        continue
                except ImportError:
                    pass

                # 尝试作为通用对象处理
                try:
                    item_type = getattr(opt, 'item_type', None)
                    if item_type:
                        converted = UpgradeOption(
                            item_type,
                            getattr(opt, 'weapon_type', getattr(opt, 'upgrade_type', None)),
                            cost=1,
                            name=getattr(opt, 'name', ''),
                            description=getattr(opt, 'description', ''),
                            rarity=getattr(opt, 'rarity', Rarity.COMMON),
                            level=getattr(opt, 'level', 1),
                            max_level=getattr(opt, 'max_level', 1)
                        )
                        self.options.append(converted)
                        continue
                except Exception as e:
                    print(f"[ERROR] 转换选项失败: {e}")
            elif isinstance(opt, dict):
                # 字典格式的选项
                option = UpgradeOption(opt.get('type'), opt.get('id'), opt.get('cost', 1))
                self.options.append(option)
            else:
                print(f"[WARNING] 未知选项类型: {type(opt)}")
        # 创建左面板 - 背包
        self.backpack_panel = BackpackPanel(
            self.left_panel_x, self.left_panel_y,
            self.left_panel_width, self.panel_height,
            self.equipped_weapons, self.backpack_weapons, self.owned_upgrades,
            game=self.game
        )

        # 创建右面板 - 选项
        self.selection_panel = UpgradeSelectionPanel(
            self.options, self.skill_points,
            self.right_panel_x, self.right_panel_y,
            self.right_panel_width, self.panel_height
        )

        # 创建作弊面板(仅当作弊模式开启时)
        if self.game and getattr(self.game, 'cheat_enabled', False):
            self.cheat_panel = CheatPanel(
                self.game,
                self.cheat_panel_x, self.cheat_panel_y,
                self.cheat_panel_width, self.panel_height
            )
        else:
            self.cheat_panel = None

        self.selected_option = None
        self.confirm_button['enabled'] = False
        self.confirm_button['visible'] = True  # Reset visibility
        self._no_more = False  # Reset "no more" flag

    def hide(self):
        """隐藏升级面板"""
        self.backpack_panel = None
        self.selection_panel = None
        self.cheat_panel = None

    def draw(self):
        """绘制"""
        # 半透明背景
        arcade.draw_lrbt_rectangle_filled(
            0, self.width, 0, self.height,
            (0, 0, 0, 180)
        )

        # 标题(根据状态显示不同内容)
        if getattr(self, '_no_more', False):
            title_text = f"关卡 {self.game.level} 完成 - 强化已选择"
        else:
            title_text = f"关卡 {self.game.level} 完成 - 选择强化"
        arcade.Text(
            title_text,
            self.width // 2,
            self.height - 40,
            arcade.color.WHITE,
            24,
            bold=True,
            anchor_x='center'
        ).draw()

        # 已选完时显示提示
        if getattr(self, '_no_more', False):
            arcade.Text(
                "点击下方按钮进入下一关",
                self.width // 2,
                self.height - 80,
                (150, 255, 150),
                16,
                anchor_x='center'
            ).draw()

        # 绘制面板
        if self.backpack_panel:
            self.backpack_panel.draw()

        if self.selection_panel and getattr(self.selection_panel, 'visible', True):
            self.selection_panel.draw()

        # 绘制作弊面板(只有作弊模式开启时才显示)
        if self.cheat_panel and self.game and getattr(self.game, 'cheat_enabled', False):
            self.cheat_panel.draw()

        # 底部按钮
        self._draw_buttons()

    def _draw_buttons(self):
        """绘制底部按钮"""
        # 确认按钮(可能被隐藏)
        btn = self.confirm_button
        if not btn.get('visible', True):
            # 只绘制跳过按钮
            btn = self.skip_button
            x, y = btn['x'], btn['y']
            w, h = btn['width'], btn['height']

            if btn['hovered']:
                bg_color = (100, 100, 50)
                text_color = (255, 255, 255)
            else:
                bg_color = (80, 80, 40)
                text_color = (200, 200, 200)

            arcade.draw_lrbt_rectangle_filled(x, x + w, y, y + h, bg_color)
            arcade.draw_lrbt_rectangle_outline(x, x + w, y, y + h, (150, 150, 50), 2)
            arcade.Text(btn['text'], x + w / 2, y + h / 2, text_color, 14, bold=True, anchor_x='center', anchor_y='center').draw()
            return

        btn = self.confirm_button
        x, y = btn['x'], btn['y']
        w, h = btn['width'], btn['height']

        if not btn['enabled']:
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
            bold=btn['enabled'],
            anchor_x='center',
            anchor_y='center'
        ).draw()

        # 跳过按钮
        btn = self.skip_button
        x, y = btn['x'], btn['y']
        w, h = btn['width'], btn['height']

        if btn['hovered']:
            bg_color = (100, 100, 50)
            text_color = (255, 255, 255)
        else:
            bg_color = (80, 80, 40)
            text_color = (200, 200, 200)

        arcade.draw_lrbt_rectangle_filled(x, x + w, y, y + h, bg_color)
        arcade.draw_lrbt_rectangle_outline(x, x + w, y, y + h, (150, 150, 50), 2)

        arcade.Text(
            btn['text'],
            x + w / 2,
            y + h / 2,
            text_color,
            14,
            bold=True,
            anchor_x='center',
            anchor_y='center'
        ).draw()

    def on_mouse_press(self, x: float, y: float):
        """处理鼠标点击"""
        # 优先处理作弊面板
        if self.cheat_panel:
            result = self.cheat_panel.on_mouse_press(x, y, 1)
            if result:
                return ('cheat', result)

        # 优先处理背包面板的拖拽
        if self.backpack_panel:
            if self.backpack_panel.on_mouse_press(x, y, 1):
                return ('drag_start', None)

        # 检查确认按钮(可能被隐藏)
        btn = self.confirm_button
        if btn.get('visible', True):
            if (btn['x'] <= x <= btn['x'] + btn['width'] and
                btn['y'] <= y <= btn['y'] + btn['height']):
                if self.selected_option:
                    return ('confirm', self.selected_option)
                return None

        # 检查跳过按钮
        btn = self.skip_button
        if (btn['x'] <= x <= btn['x'] + btn['width'] and
            btn['y'] <= y <= btn['y'] + btn['height']):
            return ('skip', None)

        # 检查选项
        if self.selection_panel:
            selected = self.selection_panel.on_mouse_press(x, y)
            if selected:
                self.selected_option = selected
                self.confirm_button['enabled'] = True
                return ('select', selected)

        return None

    def on_mouse_release(self, x: float, y: float):
        """处理鼠标释放"""
        if self.backpack_panel:
            if self.backpack_panel.on_mouse_release(x, y, 1):
                return ('drag_end', None)
        return None

    def show_no_more_upgrades(self):
        """显示没有更多强化选项,只保留跳过/进入下一关按钮"""
        # Hide selection panel
        if self.selection_panel:
            self.selection_panel.visible = False
        # Disable confirm button
        self.confirm_button['enabled'] = False
        self.confirm_button['visible'] = False
        self._no_more = True  # 标记已选完

    def on_mouse_motion(self, x: float, y: float):
        """处理鼠标移动"""
        # 更新背包面板的鼠标位置
        if self.backpack_panel:
            self.backpack_panel.on_mouse_motion(x, y)

        # 更新作弊面板的悬停（只在作弊开启时）
        if self.cheat_panel and self.game and getattr(self.game, 'cheat_enabled', False):
            self.cheat_panel.on_mouse_motion(x, y)

        # 确认按钮
        btn = self.confirm_button
        btn['hovered'] = (btn['x'] <= x <= btn['x'] + btn['width'] and
                         btn['y'] <= y <= btn['y'] + btn['height'])

        # 跳过按钮
        btn = self.skip_button
        btn['hovered'] = (btn['x'] <= x <= btn['x'] + btn['width'] and
                         btn['y'] <= y <= btn['y'] + btn['height'])

        if self.selection_panel:
            self.selection_panel.on_mouse_motion(x, y)
