#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频管理器 - 简化版本
只处理BGM播放
"""

import os
import arcade
from utils import config as C

class AudioManager:
    """音频管理器"""
    
    def __init__(self, window):
        self.window = window
        self.current_sound = None  # Sound object
        self.current_music_player = None  # Player object
        self.current_music_file = None  # Track current music filename to avoid reloading
        self.music_volume = 0.5
        
        # 统一使用 get_asset_path
        self.audio_dir = C.get_asset_path("assets/audio/music")
        
        print(f"[AUDIO] 音频管理器初始化")
        print(f"[AUDIO] 音频目录: {self.audio_dir}")
        print(f"[AUDIO] 目录存在: {os.path.exists(self.audio_dir)}")
    
    def play_bgm_for_level(self, level_index):
        """根据关卡播放BGM"""
        import math
        print(f"[AUDIO] play_bgm_for_level: level={level_index}")
        
        # 确定使用哪个MP3文件
        if level_index >= 16:
            filename = "4.mp3"
        elif level_index >= 11:
            filename = "3.mp3"
        elif level_index >= 6:
            filename = "2.mp3"
        else:
            filename = "1.mp3"
        
        # 如果正在播放同一首BGM，不需要重新加载
        if self.current_music_file == filename:
            # 额外检查：player 是否真的在播放
            if self.current_music_player and hasattr(self.current_music_player, 'playing'):
                if self.current_music_player.playing:
                    print(f"[AUDIO] BGM {filename} 已在播放中，跳过")
                    return True
                else:
                    print(f"[AUDIO] BGM {filename} player存在但未播放，重新启动")
            else:
                print(f"[AUDIO] BGM {filename} 已加载，跳过重新播放")
                return True
        
        filepath = os.path.join(self.audio_dir, filename)
        print(f"[AUDIO] 切换BGM: {self.current_music_file or '(无)'} -> {filename}")

        print(f"[AUDIO] 完整路径: {filepath}")
        print(f"[AUDIO] 文件存在: {os.path.exists(filepath)}")
        
        # 停止当前音乐
        self.stop_music()
        
        # 加载并播放新音乐（loop=True 循环播放）
        if os.path.exists(filepath):
            try:
                self.current_sound = arcade.load_sound(filepath)
                self.current_music_player = self.current_sound.play(volume=self.music_volume, loop=True)
                self.current_music_file = filename
                print(f"[AUDIO] 播放成功: {filename}, loop={True}, player={self.current_music_player}")
                return True
            except Exception as e:
                print(f"[AUDIO] 播放失败: {filename}, error={e}")
                import traceback
                traceback.print_exc()
                return False
        else:
            print(f"[AUDIO] 文件不存在: {filepath}")
            return False
    
    def stop_music(self):
        """停止音乐"""
        print(f"[AUDIO] stop_music called, sound={self.current_sound}, player={self.current_music_player}")
        # 使用 Sound.stop(player) 停止
        if self.current_sound and self.current_music_player is not None:
            try:
                self.current_sound.stop(self.current_music_player)
                print(f"[AUDIO] BGM stopped via sound.stop(player)")
            except Exception as e:
                print(f"[AUDIO] stop(player) failed: {e}")
                # 尝试另一种方式：直接停止 player
                try:
                    if hasattr(self.current_music_player, 'stop'):
                        self.current_music_player.stop()
                        print(f"[AUDIO] BGM stopped via player.stop()")
                except Exception as e2:
                    print(f"[AUDIO] player.stop() also failed: {e2}")
        else:
            print(f"[AUDIO] No active BGM to stop")
        
        self.current_sound = None
        self.current_music_player = None
        self.current_music_file = None
    
    def is_music_playing(self):
        """检查是否正在播放音乐"""
        if self.current_music_player:
            try:
                return self.current_music_player.playing
            except:
                return False
        return False
    
    def get_music_volume(self):
        """获取音量"""
        return self.music_volume

# 测试代码
if __name__ == "__main__":
    print("=== 音频管理器测试 ===")
    
    class MockWindow:
        pass
    
    window = MockWindow()
    manager = AudioManager(window)
    
    # 测试播放
    print("\n测试播放关卡1音乐...")
    success = manager.play_bgm_for_level(1)
    print(f"播放结果: {'成功' if success else '失败'}")
    
    if success:
        print(f"正在播放: {manager.is_music_playing()}")
        
        import time
        time.sleep(2)
        
        print("停止音乐...")
        manager.stop_music()
    
    print("\n测试完成")
