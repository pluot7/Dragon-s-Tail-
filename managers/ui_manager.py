"""
UI管理器 - 支持强化面板显示
"""
import arcade
from utils import config as C
from utils.enums import GameState

class UIManager:
    """UI管理器 - 支持强化面板显示"""
    
    def __init__(self, game):
        self.game = game
        self.upgrade_options = []
        self.showing_upgrade = False
        self.widgets = []  # 存储UI组件
        print("[UI] UI管理器初始化")
    
    def enable(self):
        """启用UI管理器 - 兼容arcade.gui.UIManager接口"""
        print("[UI] UI管理器已启用")
    
    def disable(self):
        """禁用UI管理器 - 兼容arcade.gui.UIManager接口"""
        print("[UI] UI管理器已禁用")
    
    def add(self, widget):
        """添加UI组件 - 兼容arcade.gui.UIManager接口"""
        self.widgets.append(widget)
        print(f"[UI] 添加UI组件: {type(widget).__name__}")
    
    def on_update(self, delta_time):
        """更新UI状态 - 兼容arcade.gui.UIManager接口"""
        pass
    
    def on_mouse_press(self, x, y, button, modifiers):
        """处理鼠标按下 - 兼容arcade.gui.UIManager接口"""
        # 先处理强化面板
        if self.showing_upgrade and self.upgrade_options:
            return self._handle_upgrade_panel_click(x, y, button, modifiers)
        return False
    
    def on_mouse_release(self, x, y, button, modifiers):
        """处理鼠标释放 - 兼容arcade.gui.UIManager接口"""
        return False
    
    def draw(self):
        """绘制UI"""
        # 如果显示强化面板
        if self.showing_upgrade and self.upgrade_options:
            self._draw_upgrade_panel()
    
    def _handle_upgrade_panel_click(self, x, y, button, modifiers):
        """处理强化面板点击"""
        if button != arcade.MOUSE_BUTTON_LEFT:
            return False
            
        # 检查是否点击了强化选项
        option_count = min(len(self.upgrade_options), 3)
        start_y = C.WINDOW_HEIGHT - 200
        option_height = 80
        option_width = 400
        
        for i in range(option_count):
            option_y = start_y - i * option_height
            option_top = option_y + option_height // 2
            option_bottom = option_y - option_height // 2
            option_left = C.WINDOW_WIDTH // 2 - option_width // 2
            option_right = C.WINDOW_WIDTH // 2 + option_width // 2
            
            if (option_left <= x <= option_right and 
                option_bottom <= y <= option_top):
                # 选择了选项
                selected_option = self.upgrade_options[i]
                print(f"[UI] 选择了强化: {selected_option.name}")
                
                # 应用强化
                self._apply_upgrade(selected_option)
                
                # 隐藏面板
                self.showing_upgrade = False
                self.game.state = GameState.PLAYING
                self.game._next_level()
                return True
        
        return False
    
    def _draw_upgrade_panel(self):
        """绘制强化面板"""
        # 绘制半透明背景
        arcade.draw_lrbt_rectangle_filled(
            0, C.WINDOW_WIDTH,
            0, C.WINDOW_HEIGHT,
            (0, 0, 0, 180)  # 半透明黑色
        )
        
        # 绘制标题
        title = "选择强化"
        arcade.draw_text(
            title,
            C.WINDOW_WIDTH // 2,
            C.WINDOW_HEIGHT - 100,
            arcade.color.WHITE,
            32,
            anchor_x="center", anchor_y="center"
        )
        
        # 绘制强化选项
        option_count = len(self.upgrade_options)
        if option_count > 0:
            # 计算选项位置
            start_y = C.WINDOW_HEIGHT - 200
            option_height = 80
            option_width = 400
            
            for i, option in enumerate(self.upgrade_options[:3]):  # 最多显示3个选项
                y = start_y - i * option_height
                
                # 绘制选项背景
                arcade.draw_lrbt_rectangle_filled(
                    C.WINDOW_WIDTH // 2 - option_width // 2,
                    C.WINDOW_WIDTH // 2 + option_width // 2,
                    y - option_height // 2,
                    y + option_height // 2,
                    (50, 50, 50, 200)
                )
                
                # 绘制选项名称
                arcade.draw_text(
                    option.name,
                    C.WINDOW_WIDTH // 2,
                    y + 10,
                    arcade.color.WHITE,
                    20,
                    anchor_x="center", anchor_y="center"
                )
                
                # 绘制选项描述
                arcade.draw_text(
                    option.description,
                    C.WINDOW_WIDTH // 2,
                    y - 10,
                    arcade.color.LIGHT_GRAY,
                    14,
                    anchor_x="center", anchor_y="center"
                )
        
        # 绘制提示
        arcade.draw_text(
            "点击选项选择强化",
            C.WINDOW_WIDTH // 2,
            100,
            arcade.color.YELLOW,
            20,
            anchor_x="center", anchor_y="center"
        )
    

    
    def _apply_upgrade(self, option):
        """应用强化"""
        # 这里应该调用游戏的强化应用逻辑
        print(f"[UI] 应用强化: {option.name}")
        # 实际应用中，这里应该调用游戏的方法来应用强化
    
    def show_upgrade_panel(self, options):
        """显示强化面板"""
        self.upgrade_options = options
        self.showing_upgrade = True
        print(f"[UI] 显示强化面板，有{len(options)}个选项")