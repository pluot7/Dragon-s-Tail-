# ============================================================
# 敌人刷怪管理 — 支持多种敌人类型、Boss、生存模式
# ============================================================
import random
import arcade
from utils import config as C
from entities.enemy import (
    Enemy, Boss,
    create_enemy, create_boss,
    NormalEnemy, FastEnemy, TankEnemy, HeavyHitterEnemy,
    ShooterEnemy, SwarmEnemy, RangedEnemy, ShieldEnemy,
    SpreadShooterEnemy, RapidFireEnemy, BurstShooterEnemy,
    NovaEnemy, AuraBeaconEnemy, BomberEnemy,
    HealerEnemy, TeleportEnemy, MinionBoss,
)


class EnemySpawner:
    def __init__(self, on_spawn_enemy):
        self._spawn_cd      = 0.0
        self._level         = 1
        self._enemies_left  = C.ENEMIES_PER_LEVEL
        self._enemies_killed = 0
        self._boss_spawned  = False
        self._on_spawn      = on_spawn_enemy   # callback: (enemy_or_boss) -> None
        self._has_boss      = False            # 本关是否有 Boss
        self._survival_mode = False            # 无 Boss 生存模式
        self._survival_timer = 0.0
        self._enemy_pool    = []               # 当前关卡的敌种列表

    @property
    def enemies_left(self) -> int:
        return self._enemies_left

    @property
    def enemies_killed(self) -> int:
        return self._enemies_killed

    @property
    def boss_spawned(self) -> bool:
        return self._boss_spawned

    @property
    def has_boss(self) -> bool:
        return self._has_boss

    @property
    def survival_mode(self) -> bool:
        return self._survival_mode

    @property
    def survival_timer(self) -> float:
        return self._survival_timer

    def reset(self, level: int):
        self._level         = level
        self._enemies_killed = 0
        self._boss_spawned  = False
        self._spawn_cd      = 1.5
        self._survival_timer = 0.0

        # 判断是否为 Boss 关
        self._has_boss = (level in (5, 10, 15, 20))
        self._survival_mode = not self._has_boss

        if self._has_boss:
            self._enemies_left = C.ENEMIES_PER_LEVEL
            self._build_enemy_pool(level)
        else:
            # 生存模式：敌人数量更多
            self._enemies_left = C.ENEMIES_PER_LEVEL + level * 2
            self._build_enemy_pool(level)

    def _build_enemy_pool(self, level: int):
        """
        重构后的怪物分布：
        - 近战怪（接触伤害）大幅削减
        - 远程射击怪显著增加
        - 每关第1波保底有1个射击怪
        """
        pool = []

        def add(e_type, min_lv, base, mult=1):
            nonlocal pool
            if level >= min_lv:
                count = base + mult * (level - min_lv + 1) // 2
                pool += [e_type] * max(count, 1)  # 至少1个

        # ---- 近战怪（接触伤害）-- 数量大幅削减 ----
        add('normal', 1, 2)                          # normal：基础2个
        add('fast',   2, 1)                          # fast：第2关开始
        add('tank',   3, 1)                          # tank：第3关开始
        add('heavy',  5, 1)                          # heavy_hitter：第5关出现
        add('bomber', 5, 1)                          # bomber：第5关出现
        add('swarm',  6, 1)                          # swarm：第6关开始
        add('shield', 7, 1)                          # shield：第7关开始
        add('healer', 8, 1)                          # healer：第8关开始
        add('teleport',10,1)                         # teleport：第10关开始

        # ---- 远程射击怪（必须充足）----
        add('spread',      1, 3)                     # spread：第1关就有，基础3个
        add('rapid',       2, 2)                     # rapid：第2关开始
        add('shooter',     3, 2)                     # shooter：第3关开始
        add('nova',        4, 1)                     # nova：第4关开始
        add('aura',        5, 1)                     # aura：第5关开始
        add('burst',       6, 1)                     # burst：第6关开始
        add('ranged_pro',  8, 1)                     # ranged_pro：第8关开始

        self._enemy_pool = pool if pool else ['normal', 'spread']


    def enemy_killed(self):
        """敌人死亡时调用"""
        self._enemies_killed += 1
        if self._enemies_left > 0:
            self._enemies_left = max(0, self._enemies_left - 1)

    def spawn_boss(self):
        """手动召唤 Boss（仅 Boss 关）"""
        if not self._has_boss:
            return None
        bx = C.WINDOW_WIDTH / 2
        by = C.WINDOW_HEIGHT + C.BOSS_RADIUS + 10
        boss = create_boss(self._level, bx, by)
        self._boss_spawned = True
        self._enemies_left = 0
        self._on_spawn(boss)
        return boss

    def update(self, dt: float, active_enemies: list,
               player_x: float, player_y: float):
        """返回刷出的敌人列表"""
        spawned = []

        # 生存模式：累加倒计时
        if self._survival_mode:
            self._survival_timer += dt
            # 倒计时结束，停止刷怪
            if self._survival_timer >= C.SURVIVAL_TIME:
                return spawned

        # Boss 战后不再刷小怪
        if self._boss_spawned:
            return spawned

        # Boss关：检查 _enemies_left
        if not self._survival_mode and self._enemies_left <= 0:
            return spawned

        self._spawn_cd -= dt
        max_on_screen = 8 if self._level < 5 else 12
        if self._spawn_cd <= 0 and len(active_enemies) < max_on_screen:
            etype = random.choice(self._enemy_pool) if self._enemy_pool else 'normal'
            ex, ey = self._random_spawn_pos(player_x, player_y)
            e = create_enemy(ex, ey, self._level, etype)
            self._on_spawn(e)
            spawned.append(e)
            # 生存模式：固定刷新间隔，不递减 _enemies_left
            if self._survival_mode:
                self._spawn_cd = max(0.5, C.ENEMY_SPAWN_RATE - self._level * 0.05)
            else:
                self._spawn_cd = max(0.6, C.ENEMY_SPAWN_RATE - self._level * 0.06)
                self._enemies_left -= 1

        return spawned

    def _random_spawn_pos(self, px: float, py: float) -> tuple:
        """在屏幕边缘随机生成位置"""
        side = random.choice(["top", "bottom", "left", "right"])
        attempts = 0
        x = y = 0
        while attempts < 30:
            if side == "top":
                x = random.uniform(50, C.WINDOW_WIDTH - 50)
                y = C.WINDOW_HEIGHT + 20
            elif side == "bottom":
                x = random.uniform(50, C.WINDOW_WIDTH - 50)
                y = -20
            elif side == "left":
                x = -20
                y = random.uniform(50, C.WINDOW_HEIGHT - 50)
            else:
                x = C.WINDOW_WIDTH + 20
                y = random.uniform(50, C.WINDOW_HEIGHT - 50)
            dx, dy = x - px, y - py
            if (dx*dx + dy*dy) > 200*200:
                return x, y
            attempts += 1
        return x, y

def create_enemy(x, y, level, enemy_type='normal'):
    et = enemy_type.lower()
    if et in ('normal','standard'): return NormalEnemy(x,y,level)
    if et in ('fast','chaser'): return FastEnemy(x,y,level)
    if et in ('tank','brute'): return TankEnemy(x,y,level)
    if et == 'spread': return SpreadShooterEnemy(x,y,level)
    if et == 'rapid': return RapidFireEnemy(x,y,level)
    if et == 'burst': return BurstShooterEnemy(x,y,level)
    if et in ('shooter','ranged'): return ShooterEnemy(x,y,level)
    if et in ('swarm','small'): return SwarmEnemy(x,y,level)
    if et == 'ranged_pro': return RangedEnemy(x,y,level)
    if et == 'shield': return ShieldEnemy(x,y,level)
    if et == 'heavy': return HeavyHitterEnemy(x,y,level)
    if et == 'healer': return HealerEnemy(x,y,level)
    if et == 'teleport': return TeleportEnemy(x,y,level)
    if et == 'nova': return NovaEnemy(x,y,level)
    if et == 'aura': return AuraBeaconEnemy(x,y,level)
    if et == 'bomber': return BomberEnemy(x,y,level)
    return NormalEnemy(x,y,level)

