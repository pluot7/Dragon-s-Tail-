# ============================================================
# 经验球
# ============================================================
import math
import arcade
from utils import config as C


class ExpOrb:
    def __init__(self, x: float, y: float, value: int = C.ORB_EXP_VALUE):
        self.center_x = x
        self.center_y = y
        self.value    = value
        self._dead    = False
        self._pulse   = 0.0

    def update(self, dt: float):
        self._pulse += dt * 3

    def draw(self):
        p = math.sin(self._pulse) * 0.15 + 1.0
        arcade.draw_circle_filled(self.center_x, self.center_y,
                                  C.ORB_RADIUS * p, (80, 255, 150))
        arcade.draw_circle_filled(self.center_x, self.center_y,
                                  C.ORB_RADIUS * p * 0.55, (200, 255, 220))
