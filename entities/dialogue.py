from __future__ import annotations
import time
import math
import arcade
import arcade.gui
from typing import Callable, Optional
from dataclasses import dataclass, field
import copy
import os
from utils import config as C

# -*- coding: utf-8 -*-
"""
Dragon's Tail — NPC对话系统 升级版（立绘支持）
"""

# ============================================================
# 对话内容数据
# ============================================================

@dataclass
class DialogueLine:
    speaker: str       # 说话者名称
    text: str         # 对话内容
    color: tuple[int, int, int] = (255, 255, 255)  # 说话者名字颜色


# 对话序列
DIALOGUES: dict[str, list[DialogueLine]] = {

    "level_1_intro": [
        DialogueLine("地精工程师",   "终于来了！勇者大人，看看这宝贝——\"龙尾\"Mark III，纯手工打造，地精科技的巅峰！",       (120, 200, 80)),
        DialogueLine("勇者", "。。。。",       (100, 180, 255)),
        DialogueLine("地精工程师",   "别怕！虽然上周试飞炸了半个工坊……但那是因为我装了两把火球法杖。现在学乖了——左右分开！", (120, 200, 80)),
        DialogueLine("地精工程师",   "听好了：左侧插科技武器，右侧插魔法武器。比如左边装速射机枪，右边装闪电权杖，想怎么搭就怎么搭！",   (120, 200, 80)),
        DialogueLine("勇者", "好",   (100, 180, 255)),
        DialogueLine("地精工程师",   "每次击败怪物，都可以采集它们死后的能源，有了能源我们就可以为你进行升级，升级后可以获得一次强化改装。用来换新武器、升火力、加护甲——随你挑！肉鸽嘛，每次都是新搭配！",      (120, 200, 80)),
        DialogueLine("勇者", "\u2026能稳定飞行吗？",   (100, 180, 255)),
        DialogueLine("地精工程师",   "呃……这次用了人类咒语加固机身。90%概率不散架！另外10%……就当刺激一下嘛！",      (120, 200, 80)),
        DialogueLine("勇者", "哼！",   (100, 180, 255)),
        DialogueLine("地精工程师",   "等等！这个给你——紧急弹射钮。按下去飞机爆炸，你能弹出来……至于弹去哪里，看天命咯！",      (120, 200, 80)),
        DialogueLine("勇者", "回来再找你算账。",   (100, 180, 255)),
    ],

    "level_5_boss": [
        DialogueLine("虚空射手·卡奥斯", "又一个挑战者...你的灵魂将成为虚空的养料。", (160, 80, 200)),
        DialogueLine("勇者", "你才是挑战者！公主被你们带到哪里去了？", (100, 180, 255)),
        DialogueLine("虚空射手·卡奥斯", "公主？哈哈哈...她已经被献祭给虚空了！", (160, 80, 200)),
        DialogueLine("勇者", "胡说！", (100, 180, 255)),
    ],

    "level_10_boss": [
        DialogueLine("钢铁野兽·洛格", "入侵者，警告无效，执行歼灭程序。", (200, 100, 60)),
        DialogueLine("勇者", "一台会说话的机器？恶龙给了你什么好处？", (100, 180, 255)),
        DialogueLine("钢铁野兽·洛格", "好处？它给了我自由...自由地摧毁一切！", (200, 100, 60)),
        DialogueLine("地精工程师", "它的核心在胸腔！打那里！", (120, 200, 80)),
        DialogueLine("钢铁野兽·洛格", "闭嘴，小虫子！", (200, 100, 60)),
    ],

    "level_15_boss": [
        DialogueLine("龙魂·德拉贡尼斯", "生者...也敢踏入亡者的领域？", (180, 60, 60)),
        DialogueLine("勇者", "恶龙躲在哪里？说出来我可以饶你一命。", (100, 180, 255)),
        DialogueLine("龙魂·德拉贡尼斯", "饶我？我是它抛弃的旧躯壳，只余仇恨。既然你来了，就成为我的新容器吧！", (180, 60, 60)),
        DialogueLine("地精工程师", "小心它的激光！注意躲避！", (120, 200, 80)),
    ],

    "level_20_boss": [
        DialogueLine("护盾Boss", "终于来了，勇者。但你来得太晚了。", (220, 80, 40)),
        DialogueLine("勇者", "公主在哪？", (100, 180, 255)),
        DialogueLine("护盾Boss", "就在王座后面的笼子里。但你无法通过我——我是恶龙最强大的战士，被你杀死的那些废物无法比拟。", (220, 80, 40)),
        DialogueLine("护盾Boss", "来吧，让我看看你的飞机会不会变成棺材。", (220, 80, 40)),
        DialogueLine("勇者", "我会打碎你的盾牌，然后砸烂你的头盔。", (100, 180, 255)),
    ],


    "level_5_defeat": [
        DialogueLine("虚空射手·卡奥斯", "虚空...吞噬...一切...", (160, 80, 200)),
        DialogueLine("勇者", "公主呢？", (100, 180, 255)),
        DialogueLine("地精工程师", "别信它，公主的生命信号还在前方。", (120, 200, 80)),
    ],

    "level_10_defeat": [
        DialogueLine("钢铁野兽·洛格", "系统...崩溃...但...恶龙...永恒...", (200, 100, 60)),
        DialogueLine("地精工程师", "啪啪啪！炸得真漂亮！它的核心碎片很有研究价值，我捡了！", (120, 200, 80)),
    ],

    "level_15_defeat": [
        DialogueLine("龙魂·德拉贡尼斯", "不...我还不想...消散...", (180, 60, 60)),
        DialogueLine("勇者", "再见了，过去的龙。", (100, 180, 255)),
        DialogueLine("地精工程师", "这里的温度下降了，它真的死了。", (120, 200, 80)),
    ],

    "level_20_defeat": [
        DialogueLine("护盾Boss", "不可能...我的盾...连龙息都能挡...", (220, 80, 40)),
        DialogueLine("勇者", "因为我要救公主。", (100, 180, 255)),
        DialogueLine("护盾Boss", "去吧...她确实在后面...我输了...", (220, 80, 40)),
        DialogueLine("地精工程师", "任务完成。勇士，你是王国的骄傲。", (120, 200, 80)),
    ],

    "victory": [
        DialogueLine("伊琳娜公主", "你……你真的来救我了！",                   (255, 220, 200)),
        DialogueLine("勇士",       "任务完成，公主。我们回家。",                (255, 220, 100)),
    ],
}

# ============================================================
# 对话框样式配置
# ============================================================

DLG_BOX_X      = 0.5       # 对话框中心X（屏幕比例）
DLG_BOX_Y      = 0.18      # 对话框底边Y（屏幕比例）
DLG_BOX_W      = 0.88      # 对话框宽度（屏幕比例）
DLG_BOX_H      = 0.22      # 对话框高度（屏幕比例）

SPEED_CHARS    = 28        # 每秒显示字符数
SKIP_THRESHOLD = 0.08      # 打字完成判定（秒后自动完成）

COLOR_BG       = (15, 10, 35, 230)    # 对话框背景
COLOR_BORDER   = (80, 60, 180, 255)   # 对话框边框
COLOR_NAME     = (255, 240, 120)      # 说话者名字颜色
COLOR_TEXT     = (235, 230, 210)      # 正文颜色
COLOR_CONTINUE = (180, 180, 180, 200)# 继续提示颜色
COLOR_SHADOW   = (0, 0, 0, 180)      # 文字阴影

# 角色立绘配置（名字 → 立绘文件）
PORTRAITS = {
    "勇士": "link.png",        # 主角
    "勇者": "link.png",        # 主角（异名）
    "地精工匠": "gcs.png",    # 地精工匠NPC
    "地精工程师": "gcs.png",  # 人类工程师NPC
    "伊琳娜公主": "link.png", # 公主（暂时用主角立绘）
}

# Boss立绘颜色配置（说话者名字 → 主色调，用于程序化绘制Boss立绘）
# Boss立绘图片配置（说话者名字 → 图片文件名）
# Boss立绘图片配置（说话者名字 → 图片文件名）
BOSS_PORTRAITS = {
    "虚空射手·卡奥斯": "boss_void.png",
    "钢铁野兽·洛格":   "boss_iron.png",
    "龙魂·德拉贡尼斯": "boss_dragon.png",
    "护盾Boss":   "boss_shield.png",
}

# Boss颜色配置（说话者名字 → 主色调，用于程序化绘制Boss立绘）
BOSS_COLORS = {
    "虚空射手·卡奥斯": (160, 80, 200),
    "钢铁野兽·洛格":   (200, 100, 60),
    "龙魂·德拉贡尼斯": (180, 60, 60),
    "护盾Boss":   (220, 80, 40),
}


# 立绘资源路径
PORTRAIT_PATH = C.get_asset_path('assets/enemies')

# 预加载的立绘精灵
_loaded_portraits: dict[str, arcade.Sprite] = {}

def _load_portrait(filename: str) -> Optional[arcade.Sprite]:
    """加载单个立绘PNG，返回精灵对象"""
    path = os.path.join(PORTRAIT_PATH, filename)
    if not os.path.exists(path):
        return None
    if filename not in _loaded_portraits:
        _loaded_portraits[filename] = arcade.Sprite(path)
    return _loaded_portraits[filename]


# ============================================================
# DialogueManager
# ============================================================

class DialogueManager:
    """管理对话框的显示、逐字动画和输入响应。"""

    def __init__(self):
        self.active: bool = False
        self.lines: list[DialogueLine] = []
        self.index: int = 0
        self.full_text: str = ""
        self.displayed_chars: int = 0
        self.char_timer: float = 0.0
        self.is_done: bool = False
        self._callback: Optional[Callable] = None
        self._current_portrait: Optional[arcade.Sprite] = None  # 当前立绘精灵

    # ── 公开 API ──────────────────────────────────────────

    def start(self, lines: list[DialogueLine], callback: Optional[Callable] = None):
        if not lines:
            return
        self.lines = list(lines)
        self.index = 0
        self.active = True
        self.is_done = False
        self._callback = callback
        self._current_portrait = None
        self._show_line(0)

    def on_update(self, dt: float):
        if not self.active:
            return
        self.char_timer += dt
        target = int(self.char_timer * SPEED_CHARS)
        self.displayed_chars = min(target, len(self.full_text))
        if self.displayed_chars >= len(self.full_text) and not self.is_done:
            self.is_done = True

    def advance(self):
        if not self.active:
            return
        if not self.is_done:
            self.displayed_chars = len(self.full_text)
            self.is_done = True
            return
        self.index += 1
        if self.index >= len(self.lines):
            self._close()
            return
        self._show_line(self.index)

    def draw(self):
        if not self.active:
            return
        self._draw_dialogue_box()

    # ── 内部方法 ─────────────────────────────────────────

    def _show_line(self, idx: int):
        line = self.lines[idx]
        self.full_text = line.text
        self.displayed_chars = 0
        self.char_timer = 0.0
        self.is_done = False
        # 加载立绘
        self._current_portrait = None
        portrait_file = PORTRAITS.get(line.speaker)
        if portrait_file:
            self._current_portrait = _load_portrait(portrait_file)

    def _close(self):
        self.active = False
        self.lines = []
        self.index = 0
        self.is_done = False
        self._current_portrait = None
        if self._callback:
            self._callback()
            self._callback = None

    def _draw_dialogue_box(self):
        W = arcade.get_window()
        sw, sh = W.width, W.height

        cx = sw * DLG_BOX_X
        by = sh * DLG_BOX_Y
        bw = sw * DLG_BOX_W
        bh = sh * DLG_BOX_H

        lx = cx - bw / 2
        ly = by

        # ── 背景 ──────────────────────────────────────────
        arcade.draw_lrbt_rectangle_filled(
            lx - 4, lx + bw + 4,
            ly - 4, ly + bh + 4,
            COLOR_BORDER
        )
        arcade.draw_lrbt_rectangle_filled(
            lx, lx + bw, ly, ly + bh, COLOR_BG
        )

        # ── 立绘区域 ──────────────────────────────────────
        # 头像区域尺寸
        portrait_size = sh * 0.18
        portrait_cx = lx + portrait_size * 0.6
        portrait_cy = ly + bh * 0.5

        speaker = self.lines[self.index].speaker if self.index < len(self.lines) else ""
        is_boss = speaker in BOSS_PORTRAITS

        if is_boss:
            # Boss立绘：使用PNG图片
            portrait_file = BOSS_PORTRAITS[speaker]
            portrait_path = os.path.join(PORTRAIT_PATH, portrait_file)
            try:
                boss_texture = arcade.load_texture(portrait_path)
                scale = portrait_size / max(boss_texture.width, boss_texture.height)
                arcade.draw_texture_rect(boss_texture, arcade.rect.XYWH(portrait_cx, portrait_cy, boss_texture.width * scale, boss_texture.height * scale), angle=0)
            except:
                # 如果图片加载失败，使用程序化绘制作为备选
                boss_color = BOSS_COLORS.get(speaker, (100, 100, 100))
                arcade.draw_circle_filled(portrait_cx, portrait_cy, int(portrait_size * 0.52), (*boss_color[:3], 80))
                arcade.draw_circle_filled(portrait_cx, portrait_cy, int(portrait_size * 0.48), (*boss_color[:3], 120))
                arcade.draw_circle_filled(portrait_cx, portrait_cy, int(portrait_size * 0.44), (*boss_color[:3], 255))
                # 内层眼睛（两个亮点）
                eye_r = int(portrait_size * 0.08)
                eye_off = int(portrait_size * 0.12)
                arcade.draw_circle_filled(portrait_cx - eye_off, portrait_cy + int(portrait_size * 0.05), eye_r, (255, 255, 255))
                arcade.draw_circle_filled(portrait_cx + eye_off, portrait_cy + int(portrait_size * 0.05), eye_r, (255, 255, 255))
                arcade.draw_circle_filled(portrait_cx - eye_off, portrait_cy + int(portrait_size * 0.05), int(eye_r * 0.5), (0, 0, 0))
                arcade.draw_circle_filled(portrait_cx + eye_off, portrait_cy + int(portrait_size * 0.05), int(eye_r * 0.5), (0, 0, 0))
                # 名字标签底
                name_bg_cx = portrait_cx
                name_bg_cy = ly + bh + int(portrait_size * 0.15)
                name_bg_w = portrait_size * 0.95
                name_bg_h = portrait_size * 0.22
                arcade.draw_lbwh_rectangle_filled(
                    int(name_bg_cx - name_bg_w / 2), int(name_bg_cy - name_bg_h / 2),
                    int(name_bg_w), int(name_bg_h),
                    (*boss_color[:3], 200)
                )
        else:
            # 非Boss：尝试使用角色立绘
            spr = self._current_portrait
            if spr is not None:
                # 角色立绘：用PNG精灵
                scale = (portrait_size * 2) / max(spr.width, spr.height)
                w = spr.width * scale
                h = spr.height * scale
                arcade.draw_texture_rect(spr.texture, arcade.rect.XYWH(portrait_cx, portrait_cy, w, h), angle=0)
                # 名字标签底
                name_bg_cx = portrait_cx
                name_bg_cy = ly + bh + int(portrait_size * 0.15)
                name_bg_w = portrait_size * 0.95
                name_bg_h = portrait_size * 0.22
                arcade.draw_lbwh_rectangle_filled(
                    int(name_bg_cx - name_bg_w / 2), int(name_bg_cy - name_bg_h / 2),
                    int(name_bg_w), int(name_bg_h),
                    (80, 60, 180, 220)
                )
            else:
                # 默认：紫色占位圆
                arcade.draw_circle_filled(portrait_cx, portrait_cy, int(portrait_size * 0.44), (80, 60, 180))
                arcade.draw_circle_filled(portrait_cx, portrait_cy, int(portrait_size * 0.38), (60, 40, 120))

        # ── 说话者名字 ────────────────────────────────────
        if self.index < len(self.lines):
            line = self.lines[self.index]
            name = line.speaker
            name_color = line.color

            # 名字放在立绘下方
            nx = portrait_cx
            ny = ly + bh + int(portrait_size * 0.28)

            arcade.Text(
                name,
                nx + 1, ny - 1,
                COLOR_SHADOW, 13,
                anchor_x="center", anchor_y="top",
                font_name="Microsoft YaHei"
            ).draw()
            arcade.Text(
                name,
                nx, ny,
                name_color, 13,
                anchor_x="center", anchor_y="top",
                font_name="Microsoft YaHei"
            ).draw()

        # ── 对话正文（自动换行，避免超出对话框）─────────────
        tx = lx + bw * 0.26
        ty = ly + bh * 0.58
        max_w = bw * 0.72
        line_height = 26

        visible = self.full_text[:self.displayed_chars]
        lines_text = _wrap_text(visible, max_w, 16)

        # 如果行数超出可用高度，优先显示最后几行
        available_height = bh * 0.55
        max_lines = int(available_height / line_height)
        if len(lines_text) > max_lines:
            lines_text = lines_text[-max_lines:]

        for i, tl in enumerate(lines_text):
            sy = ty - i * line_height
            arcade.Text(
                tl, tx + 1, sy - 1,
                COLOR_SHADOW, 16,
                anchor_x="left", anchor_y="top",
                font_name="Microsoft YaHei"
            ).draw()
            arcade.Text(
                tl, tx, sy,
                COLOR_TEXT, 16,
                anchor_x="left", anchor_y="top",
                font_name="Microsoft YaHei"
            ).draw()

        # ── 继续提示 ──────────────────────────────────────
        if self.is_done:
            continue_y = ly + 10
            continue_x = lx + bw - 30
            arcade.Text(
                "▼ 继续", continue_x + 1, continue_y - 1,
                COLOR_SHADOW, 14,
                anchor_x="right", anchor_y="bottom",
                font_name="Microsoft YaHei"
            ).draw()
            arcade.Text(
                "▼ 继续", continue_x, continue_y,
                COLOR_CONTINUE, 14,
                anchor_x="right", anchor_y="bottom",
                font_name="Microsoft YaHei"
            ).draw()

def _wrap_text(text, max_width, font_size=16):
    """按像素宽度自动换行，精确处理中文/英文/标点符号"""
    if not text:
        return [""]
    # 标点符号集合（常见中英文标点）
    punct_set = set("\u2010\u2011\u2012\u2013\u2014\u2015\u2018\u2019\u201a\u201b\u201c\u201d\u201e\u201f\u2020\u2021\u2022\u2023\u2024\u2025\u2026\u2027\u2028\u2030\u2031\u2032\u2033\u2039\u203a\u2043\u2044~!@#$%^&*()_+-={[}]|\\:;\"'\\'<,>.?/\u3000\u3001\u3002\u3008\u3009\u300a\u300b\u300c\u300d\u300e\u300f\u3010\u3011\u3014\u3015\ufe4f\ufe51\uff01\uff08\uff09\uff0c\uff0e\uff1a\uff1b\uff1f")
    lines = []
    para = ""
    for ch in text:
        if ch == "\n":
            lines.append(para)
            para = ""
            continue
        test_para = para + ch
        total_w = 8  # 安全边距
        for tc in test_para:
            if "\u4e00" <= tc <= "\u9fff":
                total_w += font_size          # 中文字符 = 16px
            elif tc in punct_set:
                total_w += font_size * 0.7    # 标点符号 = 11px
            elif tc == " ":
                total_w += font_size * 0.3    # 空格 = 5px
            else:
                total_w += font_size * 0.52   # 英文字母/数字 = 8px
        if total_w > max_width and para:
            lines.append(para)
            para = ch
        else:
            para = test_para
    if para:
        lines.append(para)
    return lines if lines else [""]
