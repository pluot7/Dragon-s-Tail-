# -*- coding: utf-8 -*-
"""
背包管理器 - Dragon's Tail
管理武器槽、背包格子和强化
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
import arcade

@dataclass
class Weapon:
    """武器类"""
    weapon_type: Any  # WeaponType枚举
    rarity: Any       # Rarity枚举
    level: int = 1
    damage: float = 0
    fire_rate: float = 0
    range: float = 0
    projectile_speed: float = 0
    ammo_type: str = 'BULLET'
    slot_index: int = -1      # 装备槽位，-1表示未装备
    bag_index: int = -1       # 背包位置，-1表示未放入背包
    _weapon_data: Dict[str, Any] = field(default_factory=dict, init=False)
    
    def __post_init__(self):
        """初始化武器属性"""
        self._init_stats()
    
    def _init_stats(self):
        """从武器定义中加载属性"""
        try:
            # 尝试导入武器定义
            import sys
            import os
            sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
            from utils.weapon_definitions import calculate_weapon_stats
            
            stats = calculate_weapon_stats(self.weapon_type, self.rarity.name, self.level)
            
            self.damage = stats.get('damage', 10)
            self.fire_rate = stats.get('fire_rate', 1.0)
            self.range = stats.get('range', 300)
            self.projectile_speed = stats.get('projectile_speed', 500)
            self.ammo_type = stats.get('ammo_type', 'BULLET')
            self._weapon_data = stats  # 保存完整数据
            
            print(f'[武器] 初始化 {self.weapon_type.value}: 伤害={self.damage:.1f}, 射速={self.fire_rate:.1f}')
            
        except ImportError as e:
            # 回退到简单计算
            print(f'[武器] 警告：无法导入武器定义，使用默认值 ({e})')
            self.damage = 10 * self.level
            self.fire_rate = 1.0
            self.range = 300
            self.projectile_speed = 500
            self.ammo_type = 'BULLET'
            self._weapon_data = {}
    
    def get_texture_path(self) -> str:
        """获取武器贴图路径"""
        weapon_name = self.weapon_type.name.lower().replace('_', '')
        return f'assets/wuqi/{weapon_name}.png'
    
    def get_ammo_texture_path(self) -> str:
        """获取弹药贴图路径"""
        weapon_name = self.weapon_type.name.lower().replace('_', '')
        return f'assets/wuqi/{weapon_name}弹药.png'
    
    def get_description(self) -> str:
        """获取武器描述"""
        return self._weapon_data.get('description', '未知武器')

@dataclass  
class Enhancement:
    """强化类"""
    enh_type: Any     # UpgradeType枚举
    level: int = 1
    is_special: bool = False  # 是否为特殊强化（唯一）

class BackpackManager:
    """背包管理器"""
    
    def __init__(self):
        # 4个武器槽
        self.weapon_slots: List[Optional[Weapon]] = [None] * 4
        
        # 30个背包格
        self.backpack: List[Optional[Weapon]] = [None] * 30
        
        # 已获得的强化
        self.enhancements: List[Enhancement] = []
        
        # 当前选中的槽位/格子
        self.selected_slot: int = 0
        self.selected_bag_index: int = -1
        
        # 强化效果缓存
        self._enhancement_cache: Dict[str, float] = {}
        
    def add_weapon(self, weapon: Weapon) -> bool:
        """添加武器到背包第一个空位"""
        for i in range(len(self.backpack)):
            if self.backpack[i] is None:
                self.backpack[i] = weapon
                weapon.bag_index = i
                print(f'[背包] 武器 {weapon.weapon_type.value} 添加到背包格 {i+1}')
                return True
        print(f'[背包] 错误：背包已满，无法添加武器 {weapon.weapon_type.value}')
        return False
        
    def equip_weapon(self, bag_index: int, slot_index: int) -> bool:
        """从背包装备武器到武器槽"""
        if not (0 <= bag_index < 30):
            print(f'[背包] 错误：背包索引 {bag_index} 无效')
            return False
            
        if not (0 <= slot_index < 4):
            print(f'[背包] 错误：武器槽索引 {slot_index} 无效')
            return False
            
        weapon = self.backpack[bag_index]
        if weapon is None:
            print(f'[背包] 错误：背包格 {bag_index} 为空')
            return False
            
        # 如果目标槽位已有武器，先卸下
        old_weapon = self.weapon_slots[slot_index]
        if old_weapon is not None:
            self.unequip_weapon(slot_index)
            
        # 装备新武器
        self.weapon_slots[slot_index] = weapon
        weapon.slot_index = slot_index
        self.backpack[bag_index] = None
        weapon.bag_index = -1
        
        print(f'[背包] 武器 {weapon.weapon_type.value} 装备到槽位 {slot_index+1}')
        return True
        
    def unequip_weapon(self, slot_index: int) -> bool:
        """从武器槽卸下武器到背包"""
        if not (0 <= slot_index < 4):
            return False
            
        weapon = self.weapon_slots[slot_index]
        if weapon is None:
            return False
            
        # 找到第一个空背包格
        for i in range(len(self.backpack)):
            if self.backpack[i] is None:
                self.backpack[i] = weapon
                weapon.bag_index = i
                weapon.slot_index = -1
                self.weapon_slots[slot_index] = None
                
                print(f'[背包] 武器 {weapon.weapon_type.value} 卸下到背包格 {i+1}')
                return True
                
        print(f'[背包] 错误：背包已满，无法卸下武器')
        return False
        
    def swap_weapons(self, slot_index1: int, slot_index2: int) -> bool:
        """交换两个武器槽的武器"""
        if not (0 <= slot_index1 < 4 and 0 <= slot_index2 < 4):
            return False
            
        weapon1 = self.weapon_slots[slot_index1]
        weapon2 = self.weapon_slots[slot_index2]
        
        if weapon1:
            weapon1.slot_index = slot_index2
        if weapon2:
            weapon2.slot_index = slot_index1
            
        self.weapon_slots[slot_index1], self.weapon_slots[slot_index2] = weapon2, weapon1
        return True
        
    def add_enhancement(self, enhancement: Enhancement) -> bool:
        """添加强化"""
        # 如果是特殊强化且已存在，则升级
        if enhancement.is_special:
            for i, existing in enumerate(self.enhancements):
                if existing.enh_type == enhancement.enh_type:
                    existing.level += enhancement.level
                    print(f'[背包] 特殊强化 {enhancement.enh_type.value} 升级到 Lv.{existing.level}')
                    return True
                    
        # 添加新强化
        self.enhancements.append(enhancement)
        print(f'[背包] 添加强化 {enhancement.enh_type.value} Lv.{enhancement.level}')
        
        # 更新缓存
        self._update_enhancement_cache()
        return True
        
    def get_equipped_weapons(self) -> List[Weapon]:
        """获取已装备的武器列表（过滤None）"""
        return [w for w in self.weapon_slots if w is not None]
        
    def get_weapon_count(self) -> int:
        """获取背包中武器数量"""
        return sum(1 for w in self.backpack if w is not None)
        
    def get_empty_slots(self) -> int:
        """获取空背包格数量"""
        return sum(1 for w in self.backpack if w is None)
        
    def is_backpack_full(self) -> bool:
        """检查背包是否已满"""
        return all(w is not None for w in self.backpack)
        
    def get_enhancement_value(self, enh_type: Any) -> float:
        """获取指定强化的总加成值"""
        return self._enhancement_cache.get(enh_type.name, 0.0)
        
    def _update_enhancement_cache(self):
        """更新强化效果缓存"""
        self._enhancement_cache.clear()
        
        for enh in self.enhancements:
            key = enh.enh_type.name
            # 这里需要根据强化类型计算加成值
            # 简化处理：每个等级提供固定加成
            base_value = 0.1 if enh.is_special else 0.05  # 特殊强化加成更高
            current = self._enhancement_cache.get(key, 0.0)
            self._enhancement_cache[key] = current + base_value * enh.level
            
    def debug_info(self) -> str:
        """调试信息"""
        equipped = self.get_equipped_weapons()
        weapon_count = self.get_weapon_count()
        
        info = []
        info.append(f'=== 背包调试信息 ===')
        info.append(f'武器槽: {len(equipped)}/4 装备')
        for i, weapon in enumerate(self.weapon_slots):
            if weapon:
                info.append(f'  槽位{i+1}: {weapon.weapon_type.value} (伤害:{weapon.damage:.1f})')
            else:
                info.append(f'  槽位{i+1}: 空')
            
        info.append(f'背包: {weapon_count}/30 武器')
        info.append(f'强化: {len(self.enhancements)} 个')
        for enh in self.enhancements:
            info.append(f'  - {enh.enh_type.value} Lv.{enh.level}')
            
        return '\n'.join(info)