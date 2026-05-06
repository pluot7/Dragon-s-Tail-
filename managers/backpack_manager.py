"""
背包管理器 - 管理25个背包格和4个武器槽
"""

import arcade
from typing import List, Optional, Dict, Any
from utils.enums import WeaponType, BaseUpgradeType, SpecialUpgradeType, ItemType, Rarity
from .weapon_definitions import WeaponDefinition, get_weapon_definition

class BackpackItem:
    """背包物品基类"""
    
    def __init__(self, item_type: ItemType, data: Any):
        self.item_type = item_type
        self.data = data
        self.x = 0  # 在背包中的位置
        self.y = 0
        self.width = 60  # 物品格子大小
        self.height = 60
        
    @property
    def name(self) -> str:
        """物品名称"""
        if self.item_type == ItemType.WEAPON:
            return self.data.name
        elif self.item_type == ItemType.BASE_UPGRADE:
            from utils.enums import get_upgrade_display_name
            return get_upgrade_display_name(self.data)
        elif self.item_type == ItemType.SPECIAL_UPGRADE:
            from utils.enums import get_upgrade_display_name
            return get_upgrade_display_name(self.data)
        return "未知物品"
    
    @property
    def description(self) -> str:
        """物品描述"""
        if self.item_type == ItemType.WEAPON:
            return self.data.description
        elif self.item_type == ItemType.BASE_UPGRADE:
            return self._get_base_upgrade_description()
        elif self.item_type == ItemType.SPECIAL_UPGRADE:
            return self._get_special_upgrade_description()
        return ""
    
    def _get_base_upgrade_description(self) -> str:
        """基础强化描述"""
        descriptions = {
            BaseUpgradeType.DAMAGE: "子弹伤害+10%",
            BaseUpgradeType.ATTACK_SPEED: "攻击间隔-8%",
            # BaseUpgradeType.RANGE: "子弹飞行距离+20%",             # [已删除]
            # BaseUpgradeType.PROJECTILE_SPEED: "子弹速度+15%",       # [已删除]
            BaseUpgradeType.CRIT_RATE: "暴击率+5%",
            BaseUpgradeType.CRIT_DAMAGE: "暴击伤害+20%",
            BaseUpgradeType.MAX_HEALTH: "最大生命+15",
            BaseUpgradeType.ARMOR: "受到伤害-1（最低1）",
            BaseUpgradeType.MOVE_SPEED: "移动速度+8%",
            BaseUpgradeType.HEALTH_REGEN: "每秒回复0.5生命",
            BaseUpgradeType.EXP_GAIN: "经验获取+10%",
            BaseUpgradeType.KILL_HEAL: "击杀敌人回复2生命",
        }
        return descriptions.get(self.data, "")
    
    def _get_special_upgrade_description(self) -> str:
        """特殊强化描述"""
        descriptions = {
            SpecialUpgradeType.PIERCING: "子弹可穿透2个敌人",
            # SpecialUpgradeType.RICOCHET: "子弹碰到墙壁可反弹2次",     # [已删除]
            SpecialUpgradeType.HOMING: "子弹获得微弱追踪能力",
            SpecialUpgradeType.LIGHTNING_CHAIN: "15%概率触发闪电链，跳跃3个敌人",
            SpecialUpgradeType.LIFE_STEAL: "造成伤害的2%转化为生命回复",
            # SpecialUpgradeType.REBIRTH: "死亡后复活一次，回复50%生命",    # [已删除]
            # SpecialUpgradeType.KILL_EXPLOSION: "击杀敌人时触发小范围爆炸",  # [已删除]
            SpecialUpgradeType.BULLET_SHIELD: "每10秒自动释放清除子弹的脉冲",
            SpecialUpgradeType.BOSS_HUNTER: "Boss伤害+25%",
            SpecialUpgradeType.LOW_HP_FURY: "生命低于30%时，伤害+30%，移速+15%",
            SpecialUpgradeType.EXP_MAGNET: "自动拾取全屏经验球，每5秒触发一次",
        }
        return descriptions.get(self.data, "")
    
    @property
    def rarity(self) -> Rarity:
        """物品稀有度"""
        if self.item_type == ItemType.WEAPON:
            return self.data.rarity
        elif self.item_type == ItemType.BASE_UPGRADE:
            # 基础强化都是普通稀有度
            return Rarity.COMMON
        elif self.item_type == ItemType.SPECIAL_UPGRADE:
            # 特殊强化根据类型分配稀有度
            special_rarity = {
                SpecialUpgradeType.PIERCING: Rarity.UNCOMMON,
                # SpecialUpgradeType.RICOCHET: Rarity.UNCOMMON,   # [已删除]
                SpecialUpgradeType.HOMING: Rarity.RARE,
                SpecialUpgradeType.LIGHTNING_CHAIN: Rarity.RARE,
                SpecialUpgradeType.LIFE_STEAL: Rarity.EPIC,
                # SpecialUpgradeType.REBIRTH: Rarity.LEGENDARY,    # [已删除]
                # SpecialUpgradeType.KILL_EXPLOSION: Rarity.EPIC,  # [已删除]
                SpecialUpgradeType.BULLET_SHIELD: Rarity.EPIC,
                SpecialUpgradeType.BOSS_HUNTER: Rarity.RARE,
                SpecialUpgradeType.LOW_HP_FURY: Rarity.EPIC,
                SpecialUpgradeType.EXP_MAGNET: Rarity.LEGENDARY,
            }
            return special_rarity.get(self.data, Rarity.COMMON)
        return Rarity.COMMON

class BackpackManager:
    """背包管理器"""
    
    def __init__(self):
        # 背包配置
        self.backpack_rows = 5  # 5行
        self.backpack_cols = 5  # 5列
        self.backpack_capacity = self.backpack_rows * self.backpack_cols  # 25格
        
        # 武器槽配置
        self.weapon_slot_count = 4
        
        # 存储
        self.backpack_items: List[Optional[BackpackItem]] = [None] * self.backpack_capacity
        self.weapon_slots: List[Optional[BackpackItem]] = [None] * self.weapon_slot_count
        
        # 基础强化等级记录
        self.base_upgrade_levels: Dict[BaseUpgradeType, int] = {
            upgrade_type: 0 for upgrade_type in BaseUpgradeType
        }
        
        # 特殊强化记录（唯一）
        self.special_upgrades: Dict[SpecialUpgradeType, bool] = {
            upgrade_type: False for upgrade_type in SpecialUpgradeType
        }
        
        # 武器记录
        self.owned_weapons: Dict[WeaponType, bool] = {
            weapon_type: False for weapon_type in WeaponType
        }
        
        # 位置信息（用于UI绘制）
        self.backpack_x = 100
        self.backpack_y = 100
        self.cell_size = 60
        self.cell_spacing = 10
        
        self.weapon_slots_x = 500
        self.weapon_slots_y = 400
        self.weapon_slot_size = 80
        
    def add_item(self, item: BackpackItem) -> bool:
        """添加物品到背包，返回是否成功"""
        # 所有物品（包括武器）统一放入背包格，不直接放入武器槽
        # 玩家需要通过拖拽将物品从背包格移动到武器槽
        for i in range(self.backpack_capacity):
            if self.backpack_items[i] is None:
                self.backpack_items[i] = item
                
                # 记录物品类型
                if item.item_type == ItemType.WEAPON:
                    self.owned_weapons[item.data.weapon_type] = True
                elif item.item_type == ItemType.BASE_UPGRADE:
                    self.base_upgrade_levels[item.data] += 1
                elif item.item_type == ItemType.SPECIAL_UPGRADE:
                    self.special_upgrades[item.data] = True
                
                print(f"[背包] 添加 {item.name} 到背包格 {i}")
                return True
        
        print("[背包] 背包已满，无法添加物品")
        return False
    
    def remove_item(self, index: int, from_backpack: bool = True) -> Optional[BackpackItem]:
        """从背包或武器槽移除物品"""
        if from_backpack:
            if 0 <= index < self.backpack_capacity:
                item = self.backpack_items[index]
                self.backpack_items[index] = None
                return item
        else:
            if 0 <= index < self.weapon_slot_count:
                item = self.weapon_slots[index]
                self.weapon_slots[index] = None
                return item
        return None
    
    def move_to_weapon_slot(self, backpack_index: int, weapon_slot_index: int) -> bool:
        """将背包中的武器移动到武器槽"""
        if not (0 <= backpack_index < self.backpack_capacity and 
                0 <= weapon_slot_index < self.weapon_slot_count):
            return False
        
        item = self.backpack_items[backpack_index]
        if item is None or item.item_type != ItemType.WEAPON:
            return False
        
        # 检查武器槽是否为空
        if self.weapon_slots[weapon_slot_index] is not None:
            return False
        
        # 移动武器
        self.weapon_slots[weapon_slot_index] = item
        self.backpack_items[backpack_index] = None
        print(f"[背包] 移动 {item.name} 到武器槽 {weapon_slot_index}")
        return True
    
    def move_to_backpack(self, weapon_slot_index: int, backpack_index: int) -> bool:
        """将武器槽中的武器移动到背包"""
        if not (0 <= weapon_slot_index < self.weapon_slot_count and 
                0 <= backpack_index < self.backpack_capacity):
            return False
        
        item = self.weapon_slots[weapon_slot_index]
        if item is None:
            return False
        
        # 检查背包格是否为空
        if self.backpack_items[backpack_index] is not None:
            return False
        
        # 移动武器
        self.backpack_items[backpack_index] = item
        self.weapon_slots[weapon_slot_index] = None
        print(f"[背包] 移动 {item.name} 到背包格 {backpack_index}")
        return True
    
    def swap_items(self, index1: int, index2: int, from_backpack1: bool, from_backpack2: bool) -> bool:
        """交换两个物品的位置"""
        if from_backpack1 and from_backpack2:
            # 背包内交换
            if 0 <= index1 < self.backpack_capacity and 0 <= index2 < self.backpack_capacity:
                self.backpack_items[index1], self.backpack_items[index2] = \
                    self.backpack_items[index2], self.backpack_items[index1]
                return True
        elif not from_backpack1 and not from_backpack2:
            # 武器槽内交换
            if 0 <= index1 < self.weapon_slot_count and 0 <= index2 < self.weapon_slot_count:
                self.weapon_slots[index1], self.weapon_slots[index2] = \
                    self.weapon_slots[index2], self.weapon_slots[index1]
                return True
        # 背包和武器槽之间的交换通过move方法处理
        return False
    
    def get_equipped_weapons(self) -> List[WeaponDefinition]:
        """获取当前装备的武器"""
        weapons = []
        for item in self.weapon_slots:
            if item is not None and item.item_type == ItemType.WEAPON:
                weapons.append(item.data)
        return weapons
    
    def get_base_upgrade_level(self, upgrade_type: BaseUpgradeType) -> int:
        """获取基础强化等级"""
        return self.base_upgrade_levels.get(upgrade_type, 0)
    
    def has_special_upgrade(self, upgrade_type: SpecialUpgradeType) -> bool:
        """检查是否拥有特殊强化"""
        return self.special_upgrades.get(upgrade_type, False)
    
    def has_weapon(self, weapon_type: WeaponType) -> bool:
        """检查是否拥有武器"""
        return self.owned_weapons.get(weapon_type, False)
    
    def get_backpack_item_at_position(self, x: float, y: float) -> Optional[tuple]:
        """获取指定位置的背包物品"""
        for i in range(self.backpack_capacity):
            row = i // self.backpack_cols
            col = i % self.backpack_cols
            
            item_x = self.backpack_x + col * (self.cell_size + self.cell_spacing)
            item_y = self.backpack_y + row * (self.cell_size + self.cell_spacing)
            
            if (item_x <= x <= item_x + self.cell_size and 
                item_y <= y <= item_y + self.cell_size):
                return i, self.backpack_items[i]
        
        return None
    
    def get_weapon_slot_at_position(self, x: float, y: float) -> Optional[tuple]:
        """获取指定位置的武器槽"""
        for i in range(self.weapon_slot_count):
            slot_x = self.weapon_slots_x + i * (self.weapon_slot_size + 20)
            slot_y = self.weapon_slots_y
            
            if (slot_x <= x <= slot_x + self.weapon_slot_size and 
                slot_y <= y <= slot_y + self.weapon_slot_size):
                return i, self.weapon_slots[i]
        
        return None
    
    def get_empty_backpack_count(self) -> int:
        """获取空背包格数量"""
        return sum(1 for item in self.backpack_items if item is None)
    
    def get_equipped_weapon_count(self) -> int:
        """获取已装备武器数量"""
        return sum(1 for item in self.weapon_slots if item is not None)
    
    def draw(self):
        """绘制背包和武器槽（基础版本，UI会扩展）"""
        # 绘制背包标题
        arcade.draw_text("背包 (25格)", 
                        self.backpack_x, self.backpack_y + 300,
                        arcade.color.WHITE, 16)
        
        # 绘制背包格子
        for i in range(self.backpack_capacity):
            row = i // self.backpack_cols
            col = i % self.backpack_cols
            
            x = self.backpack_x + col * (self.cell_size + self.cell_spacing)
            y = self.backpack_y + row * (self.cell_size + self.cell_spacing)
            
            # 绘制格子背景
            arcade.draw_lbwh_rectangle_filled(
                x, y, self.cell_size, self.cell_size,
                (50, 50, 50, 200)
            )
            
            # 绘制格子边框
            arcade.draw_lbwh_rectangle_outline(
                x, y, self.cell_size, self.cell_size,
                (100, 100, 100), 2
            )
            
            # 绘制物品（如果有）
            item = self.backpack_items[i]
            if item is not None:
                # 根据稀有度绘制颜色
                from utils.enums import get_rarity_color
                color = get_rarity_color(item.rarity)
                arcade.draw_lbwh_rectangle_filled(
                    x + 2, y + 2, self.cell_size - 4, self.cell_size - 4,
                    (*color, 150)
                )
                
                # 绘制物品名称（简写）
                if item.item_type == ItemType.WEAPON:
                    text = item.name[:2]
                else:
                    text = item.name[:2]
                
                arcade.draw_text(
                    text, x + self.cell_size // 2, y + self.cell_size // 2,
                    arcade.color.WHITE, 12,
                    anchor_x="center", anchor_y="center"
                )
        
        # 绘制武器槽标题
        arcade.draw_text("武器槽 (最多4个)", 
                        self.weapon_slots_x, self.weapon_slots_y + 100,
                        arcade.color.WHITE, 16)
        
        # 绘制武器槽
        for i in range(self.weapon_slot_count):
            x = self.weapon_slots_x + i * (self.weapon_slot_size + 20)
            y = self.weapon_slots_y
            
            # 绘制武器槽背景
            arcade.draw_lbwh_rectangle_filled(
                x, y, self.weapon_slot_size, self.weapon_slot_size,
                (30, 30, 60, 200)
            )
            
            # 绘制武器槽边框
            arcade.draw_lbwh_rectangle_outline(
                x, y, self.weapon_slot_size, self.weapon_slot_size,
                (100, 100, 200), 3
            )
            
            # 绘制武器槽编号
            arcade.draw_text(
                f"槽{i+1}", x + self.weapon_slot_size // 2, y - 20,
                arcade.color.LIGHT_BLUE, 14,
                anchor_x="center"
            )
            
            # 绘制武器（如果有）
            item = self.weapon_slots[i]
            if item is not None:
                # 根据稀有度绘制颜色
                from utils.enums import get_rarity_color
                color = get_rarity_color(item.rarity)
                arcade.draw_lbwh_rectangle_filled(
                    x + 2, y + 2, self.weapon_slot_size - 4, self.weapon_slot_size - 4,
                    (*color, 200)
                )
                
                # 绘制武器名称
                arcade.draw_text(
                    item.name[:4], x + self.weapon_slot_size // 2, y + self.weapon_slot_size // 2,
                    arcade.color.WHITE, 14,
                    anchor_x="center", anchor_y="center"
                )
        
        # 绘制统计信息
        stats_y = self.weapon_slots_y - 80
        arcade.draw_text(
            f"已装备武器: {self.get_equipped_weapon_count()}/4",
            self.weapon_slots_x, stats_y,
            arcade.color.LIGHT_GREEN, 14
        )
        
        arcade.draw_text(
            f"空背包格: {self.get_empty_backpack_count()}/25",
            self.weapon_slots_x, stats_y - 25,
            arcade.color.LIGHT_YELLOW, 14
        )
        
        # 绘制基础强化等级
        upgrade_y = stats_y - 60
        arcade.draw_text("基础强化等级:", self.weapon_slots_x, upgrade_y, arcade.color.WHITE, 14)
        
        upgrade_y -= 25
        from utils.enums import BaseUpgradeType
        upgrades_to_show = [
            (BaseUpgradeType.DAMAGE, "火力"),
            (BaseUpgradeType.ATTACK_SPEED, "射速"),
            (BaseUpgradeType.MAX_HEALTH, "生命"),
            (BaseUpgradeType.CRIT_RATE, "暴击"),
        ]
        
        for i, (upgrade_type, name) in enumerate(upgrades_to_show):
            level = self.get_base_upgrade_level(upgrade_type)
            if level > 0:
                x = self.weapon_slots_x + (i % 2) * 120
                y = upgrade_y - (i // 2) * 20
                arcade.draw_text(
                    f"{name}: Lv.{level}", x, y,
                    arcade.color.LIGHT_BLUE, 12
                )

# 测试代码
if __name__ == "__main__":
    print("背包管理器测试...")
    
    # 创建背包管理器
    backpack = BackpackManager()
    
    # 测试添加武器
    from weapon_definitions import get_weapon_definition
    machine_gun_def = get_weapon_definition(WeaponType.TECH_MACHINE_GUN)
    if machine_gun_def:
        weapon_item = BackpackItem(ItemType.WEAPON, machine_gun_def)
        backpack.add_item(weapon_item)
        print(f"添加武器: {weapon_item.name}")
    
    # 测试添加基础强化
    damage_upgrade = BackpackItem(ItemType.BASE_UPGRADE, BaseUpgradeType.DAMAGE)
    backpack.add_item(damage_upgrade)
    print(f"添加基础强化: {damage_upgrade.name}")
    
    # 测试添加特殊强化
    piercing_upgrade = BackpackItem(ItemType.SPECIAL_UPGRADE, SpecialUpgradeType.PIERCING)
    backpack.add_item(piercing_upgrade)
    print(f"添加特殊强化: {piercing_upgrade.name}")
    
    # 测试统计
    print(f"空背包格: {backpack.get_empty_backpack_count()}")
    print(f"已装备武器: {backpack.get_equipped_weapon_count()}")
    print(f"火力等级: {backpack.get_base_upgrade_level(BaseUpgradeType.DAMAGE)}")
    print(f"拥有穿透弹: {backpack.has_special_upgrade(SpecialUpgradeType.PIERCING)}")