"""
贴图管理器 - 加载和管理所有武器贴图
"""

import sys
import arcade
import os
from typing import Dict, Optional
from utils import config as C

class TextureManager:
    """贴图管理器"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._textures = {}
            cls._instance._loaded = False
        return cls._instance
    
    def load_all(self):
        """加载所有贴图"""
        if self._loaded:
            return
        
        base_path = C.get_asset_path("assets/wuqi")
        print(f"[贴图管理器] 开始加载贴图 (base: {base_path})...")
        
        # 武器贴图映射
        weapon_texture_map = {
            # 科技侧武器
            "速射机枪": "速射机枪.png",
            "霰弹炮": "霰弹炮.png",
            "激光步枪": "激光步枪.png",
            "导弹发射器": "导弹发射器.png",
            "电磁炮": "电磁炮.png",
            "火焰喷射器": "火焰喷射器.png",
            "高斯步枪": "高斯步枪.png",
            "特斯拉线圈": "特斯拉线圈.png",
            
            # 魔法侧武器
            "奥术飞弹": "奥术飞弹.png",
            "火球法杖": "火球法杖.png",
            "冰霜新星": "冰霜新星.png",
            "闪电权杖": "闪电权杖.png",
            "圣光之锤": "圣光之锤.png",
            "毒雾法杖": "毒雾法杖.png",
            "时空法球": "时空法球.png",
            "吸血镰刀": "吸血镰刀.png",
            
            # 弹药贴图
            "速射机枪弹药": "速射机枪弹药.png",
            "霰弹炮弹药": "霰弹炮弹药.png",
            "激光步枪弹药": "激光步枪弹药.png",
            "导弹发射器弹药": "导弹发射器弹药.png",
            "电磁炮弹药": "电磁炮弹药.png",
            "火焰喷射器弹药": "火焰喷射器弹药.png",
            "高斯步枪弹药": "高斯步枪弹药.png",
            "特斯拉线圈弹药": "特斯拉线圈弹药.png",
            "奥术飞弹弹药": "奥术飞弹弹药.png",
            "火球法杖弹药": "火球法杖弹药.png",
            "冰霜新星弹药": "冰霜新星弹药.png",
            "闪电权杖弹药": "闪电权杖弹药.png",
            "圣光之锤弹药": "圣光之锤弹药.png",
            "毒雾法杖弹药": "毒雾法杖弹药.png",
            "时空法球弹药": "时空法球弹药.png",
            "吸血镰刀弹药": "吸血镰刀弹药.png",
        }
        
        # 加载贴图
        loaded_count = 0
        for name, filename in weapon_texture_map.items():
            texture_path = os.path.join(base_path, filename)
            
            if os.path.exists(texture_path):
                try:
                    texture = arcade.load_texture(texture_path)
                    self._textures[name] = texture
                    loaded_count += 1
                    print(f"  [OK] 加载: {name} -> {filename}")
                except Exception as e:
                    print(f"  [FAIL] 加载失败: {name} ({filename}): {e}")
            else:
                print(f"  [WARN] 文件不存在: {texture_path}")
                # 创建占位贴图
                self._textures[name] = self._create_placeholder_texture(name)
        
        self._loaded = True
        print(f"[贴图管理器] 加载完成: {loaded_count}/{len(weapon_texture_map)} 个贴图")
    
    def _create_placeholder_texture(self, name: str):
        """创建占位贴图"""
        # 根据武器类型创建不同颜色的占位贴图
        if "科技" in name or "机枪" in name or "炮" in name or "枪" in name:
            color = (100, 150, 255, 255)  # 蓝色系
        elif "魔法" in name or "法杖" in name or "飞弹" in name or "新星" in name:
            color = (255, 100, 200, 255)  # 紫色系
        elif "圣光" in name or "锤" in name:
            color = (255, 255, 100, 255)  # 黄色系
        else:
            color = (200, 200, 200, 255)  # 灰色
        
        # 创建简单的圆形贴图
        from arcade import Texture
        import PIL.Image
        import PIL.ImageDraw
        
        size = 64
        image = PIL.Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = PIL.ImageDraw.Draw(image)
        
        # 绘制圆形
        draw.ellipse([5, 5, size-5, size-5], fill=color)
        
        # 添加武器类型文字
        draw.text((size//2, size//2), name[:2], fill=(255, 255, 255, 255), anchor="mm")
        
        return arcade.Texture(image, name=f"placeholder_{name}")
    
    def get_texture(self, name: str) -> Optional[arcade.Texture]:
        """获取贴图"""
        return self._textures.get(name)
    
    def get_weapon_texture(self, weapon_name: str) -> Optional[arcade.Texture]:
        """获取武器贴图"""
        return self.get_texture(weapon_name)
    
    def get_ammo_texture(self, weapon_name: str) -> Optional[arcade.Texture]:
        """获取弹药贴图"""
        ammo_name = f"{weapon_name}弹药"
        return self.get_texture(ammo_name)

# 全局实例
texture_manager = TextureManager()
