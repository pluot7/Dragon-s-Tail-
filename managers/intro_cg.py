# -*- coding: utf-8 -*-
"""
Dragon's Tail - 开场CG管理器
支持幻灯片式CG播放：图片 + 旁白对话框，可点击跳过
"""
import arcade
import os
from dataclasses import dataclass
from typing import List, Optional, Tuple

from utils import config as C
from utils.enums import GameState

@dataclass
class IntroSlide:
    """开场CG单张幻灯片数据"""
    image_path: str          # 图片路径（相对assets/intro/）
    narration: str          # 旁白文本
    bg_color: Tuple[int, int, int] = (0, 0, 0)  # 图片缺失时的背景色

class IntroCGManager:
    """开场CG管理器"""
    
    def __init__(self, window):
        self.window = window
        self.slides: List[IntroSlide] = []
        self.current_slide_index = 0
        self.is_active = False
        self.alpha = 255  # 整体透明度（用于淡入淡出）
        self.narration_box_height = 180  # 旁白对话框高度（确保长文本完整显示）(120 * 1.5)
        self.narration_text_margin = 75  # 旁白文本边距（充足边距避免文本贴边）(50 * 1.5)
        
        # 加载幻灯片序列
        self._load_slides()
        
        # 预加载纹理（占位符）
        self.textures = []
        self._load_textures()
    
    def _load_slides(self):
        """加载幻灯片序列（基于用户描述的7个镜头）"""
        # 注意：这里使用占位图片路径，实际图片将由用户提供
        # 图片路径相对于 assets/intro/ 目录
        self.slides = [
            IntroSlide(
                image_path="1.png",
                narration="在古老的艾瑟兰大陆，人类、精灵、矮人、地精……无数种族共同编织着和平的岁月。",
                bg_color=(30, 60, 90)  # 深蓝色
            ),
            IntroSlide(
                image_path="2.png",
                narration="直到恶龙'焚翼者'撕裂天空，掳走了王国最珍视的明珠——伊琳娜公主。",
                bg_color=(80, 20, 30)  # 暗红色
            ),
            IntroSlide(
                image_path="3.png",
                narration="",  # 镜头3有角色对话，这里留空，用单独文本绘制
                bg_color=(40, 40, 60)  # 暗紫色
            ),
            IntroSlide(
                image_path="4.png",
                narration="人类与地精联手，将钢铁与奥术融合——'龙尾'战机，诞生了。",
                bg_color=(20, 40, 60)  # 钢蓝色
            ),
            IntroSlide(
                image_path="5.png",
                narration="",  # 镜头5有角色对话，留空
                bg_color=(30, 50, 40)  # 深绿色
            ),
            IntroSlide(
                image_path="6.png",
                narration="你的任务：穿越二十层炼狱空域，击溃恶龙的四大军团，救回公主。",
                bg_color=(60, 40, 80)  # 紫罗兰色
            ),
            # 第7张CG已移除（用户认为多余）
        ]
    
    def _load_textures(self):
        """预加载图片纹理，如果文件不存在则使用None"""
        self.textures = []
        for slide in self.slides:
            full_path = C.get_asset_path(os.path.join("assets", "intro", slide.image_path))
            try:
                if os.path.exists(full_path):
                    texture = arcade.load_texture(full_path)
                    self.textures.append(texture)
                else:
                    self.textures.append(None)
            except Exception:
                self.textures.append(None)
    
    def start(self):
        """开始播放开场CG"""
        self.current_slide_index = 0
        self.is_active = True
        self.alpha = 255
    
    def stop(self):
        """停止并结束CG"""
        self.is_active = False
        # 切换回游戏状态
        if self.window and hasattr(self.window, 'state'):
            self.window.state = GameState.PLAYING
            # 调用_start_game方法初始化游戏
            if hasattr(self.window, '_start_game'):
                self.window._start_game()
    
    def next_slide(self):
        """切换到下一张幻灯片"""
        if self.current_slide_index < len(self.slides) - 1:
            self.current_slide_index += 1
            return True
        else:
            # 已经是最后一张，结束CG
            self.stop()
            return False
    
    def prev_slide(self):
        """切换到上一张幻灯片（可选功能）"""
        if self.current_slide_index > 0:
            self.current_slide_index -= 1
            return True
        return False
    
    def update(self, delta_time):
        """更新CG状态（淡入淡出等）"""
        # 目前暂无需要每帧更新的逻辑
        pass
    
    def draw(self):
        """绘制当前幻灯片"""
        if not self.is_active or self.current_slide_index >= len(self.slides):
            return
        
        slide = self.slides[self.current_slide_index]
        texture = self.textures[self.current_slide_index]
        
        # 绘制背景图片或占位背景
        if texture is not None:
            # 绘制图片（全屏）
            # 使用中心点坐标绘制纹理
            rect = arcade.rect.XYWH(C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2,
                                    C.WINDOW_WIDTH, C.WINDOW_HEIGHT)
            arcade.draw_texture_rect(texture, rect)
        else:
            # 绘制占位背景色
            arcade.draw_lbwh_rectangle_filled(
                0, 0, C.WINDOW_WIDTH, C.WINDOW_HEIGHT,
                slide.bg_color
            )
            # 在占位背景上绘制标签
            label = f"镜头{self.current_slide_index + 1}: {slide.narration[:30]}..."
            arcade.draw_text(
                label,
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2,
                (255, 255, 255), 36,  # 24 * 1.5
                anchor_x="center", anchor_y="center",
                font_name="Microsoft YaHei"
            )
        
        # 绘制旁白对话框（如果有旁白文本）
        if slide.narration:
            self._draw_narration_box(slide.narration)
        
        # 注意：镜头3、5现在都只显示CG，不显示任何文字（用户要求）
        # 第7张CG已移除（用户认为多余）
    
    def _draw_narration_box(self, text: str):
        """绘制旁白对话框"""
        box_height = self.narration_box_height
        box_y = box_height // 2  # 垂直居中
        
        # 对话框背景（半透明黑色）
        arcade.draw_lbwh_rectangle_filled(
            0, 0, C.WINDOW_WIDTH, box_height,
            (0, 0, 0, 200)
        )
        
        # 绘制旁白文本（自动换行）
        text_x = C.WINDOW_WIDTH // 2  # 水平居中
        text_y = box_y  # 垂直居中
        text_width = C.WINDOW_WIDTH - 2 * self.narration_text_margin
        
        arcade.draw_text(
            text,
            text_x, text_y,
            (255, 255, 255), 24,  # 16 * 1.5，减小字体大小确保更多文本显示
            width=text_width, align="center",
            anchor_x="center", anchor_y="center",
            multiline=True,
            font_name="Microsoft YaHei"
        )
    
    def _draw_character_lines(self, char1_name: str, char1_text: str, color1: tuple,
                              char2_name: str, char2_text: str, color2: tuple):
        """绘制角色对话（用于镜头3和5）"""
        # 第一角色对话
        self._draw_character_bubble(
            char1_name, char1_text, color1,
            C.WINDOW_WIDTH * 0.3, C.WINDOW_HEIGHT * 0.7
        )
        # 第二角色对话
        self._draw_character_bubble(
            char2_name, char2_text, color2,
            C.WINDOW_WIDTH * 0.7, C.WINDOW_HEIGHT * 0.3
        )
    
    def _draw_character_bubble(self, name: str, text: str, color: tuple, x: float, y: float):
        """绘制单个角色对话气泡"""
        bubble_width = 450  # 300 * 1.5
        bubble_height = 180  # 120 * 1.5
        padding = 22         # 15 * 1.5
        
        # 气泡背景
        arcade.draw_lbwh_rectangle_filled(
            int(x - bubble_width // 2), int(y - bubble_height // 2),
            bubble_width, bubble_height,
            (0, 0, 0, 220)
        )
        arcade.draw_lbwh_rectangle_outline(
            int(x - bubble_width // 2), int(y - bubble_height // 2),
            bubble_width, bubble_height,
            (*color, 255), 2
        )
        
        # 角色名字
        arcade.draw_text(
            name,
            x, y + bubble_height // 2 - padding,
            color, 24,  # 16 * 1.5
            anchor_x="center", anchor_y="top",
            font_name="Microsoft YaHei"
        )
        
        # 对话文本
        arcade.draw_text(
            text,
            x, y,
            (255, 255, 255), 21,  # 14 * 1.5
            width=bubble_width - 2 * padding,
            align="center",
            anchor_x="center", anchor_y="center",
            multiline=True,
            font_name="Microsoft YaHei"
        )
    
    def _draw_title_card(self):
        """绘制标题卡（最后一张幻灯片）"""
        # 游戏标题
        title = "Dragon's Tail"
        subtitle = "组装·射击·翱翔"
        
        arcade.draw_text(
            title,
            C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT * 0.6,
            (255, 220, 0), 72,  # 48 * 1.5
            anchor_x="center", anchor_y="center",
            font_name="Microsoft YaHei",
            bold=True
        )
        arcade.draw_text(
            subtitle,
            C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT * 0.5,
            (200, 200, 255), 36,  # 24 * 1.5
            anchor_x="center", anchor_y="center",
            font_name="Microsoft YaHei"
        )
        
        # 提示文字
        prompt = "点击任意键开始冒险"
        arcade.draw_text(
            prompt,
            C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT * 0.3,
            (180, 255, 180), 30,  # 20 * 1.5
            anchor_x="center", anchor_y="center",
            font_name="Microsoft YaHei"
        )
    
    def handle_key_press(self, key, modifiers):
        """处理按键事件"""
        if not self.is_active:
            return False
        
        # 只响应空格键
        if key == arcade.key.SPACE:
            if self.current_slide_index < len(self.slides) - 1:
                self.next_slide()
            else:
                self.stop()  # 最后一张则结束CG
            return True
        
        return False
    
    def handle_mouse_press(self, x, y, button, modifiers):
        """处理鼠标点击事件"""
        if not self.is_active:
            return False
        
        # 任意位置点击触发下一张或跳过
        if self.current_slide_index < len(self.slides) - 1:
            self.next_slide()
        else:
            self.stop()
        
        return True