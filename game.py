import arcade

import random

import math

import time

import os

from typing import List, Tuple, Optional, Dict, Any

from enum import Enum

# ??????
from utils import config as C

from utils.enums import GameState, Rarity, WeaponType, BaseUpgradeType, SpecialUpgradeType, ItemType

from upgrade_system_new import UpgradeOptionGenerator, get_upgrade_option_generator, UpgradeOption

# ????????????

# from entities.player import Player

from entities.new_player import NewPlayer as Player

from entities.enemy import (
    Enemy, DragonSoulBoss, ShieldBoss, ShooterEnemy, RangedEnemy,
    SpreadShooterEnemy, RapidFireEnemy, BurstShooterEnemy, VoidShooterBoss,
    HealerEnemy, IronBeastBoss, MinionBoss, Boss, NovaEnemy,
    AuraBeaconEnemy, BomberEnemy, SwarmEnemy, ShieldEnemy, TeleportEnemy
)

from managers.spawner import EnemySpawner

from entities.bullet import Bullet

from entities.exp_orb import ExpOrb

# ?????????????

# from entities.upgrade import Upgrade, UPGRADE_POOL  # ??????????

from entities.dialogue import DialogueManager, DIALOGUES

from managers.intro_cg import IntroCGManager

from managers.audio_manager import AudioManager

from entities.backpack_manager import BackpackManager

# UI??

# ???????????

# # ????????????

# from managers.upgrade_ui import UpgradeUI

# ?????????????

from utils.enums import WeaponType, BaseUpgradeType, SpecialUpgradeType, ItemType

from managers.weapon_definitions import get_weapon_definition

from managers.backpack_manager import BackpackManager, BackpackItem

from managers.new_upgrade_ui import NewUpgradeUI, UpgradeOption

# from managers.backpack_ui import BackpackUI

# ============================================================

class GameWindow(arcade.Window):

    # ============================================================

    # ?

    # ============================================================

    def __init__(self):

        super().__init__(C.WINDOW_WIDTH, C.WINDOW_HEIGHT, C.WINDOW_TITLE)

        self.set_location(200, 100)

        # ?

            # ?????????4????5???????

        self.bg_textures = []
        # ?????????
        self.mouse_left_pressed = False
        self.mouse_position = (0, 0)
        # ???????????????????
        self.mouse_left_pressed = False
        # self.mouse_position = (0, 0)

        for i in range(1, 5):
            try:
                tex = arcade.load_texture(C.get_asset_path(f"assets/maps/{i}.png"))
                self.bg_textures.append(tex)
            except Exception:
                self.bg_textures.append(None)

        # ?????????CG??????

            from managers.intro_cg import IntroCGManager

        self.intro_cg_manager = IntroCGManager(self)

        # Dialogue system

        self.dialogue = DialogueManager()

        self._dialogue_done = set()

        # ??????????????????

        self.backpack = BackpackManager()

        self.new_upgrade_ui = NewUpgradeUI(self)

        # ??????????????

        self.equipped_weapons = []  # ??WeaponDefinition????

        # ????????????

        self.weapon_cooldowns = {}

        # ????????????

        self.special_effect_timers = {

            'bullet_shield': 0.0,

            'exp_magnet': 0.0,

        }

        # ???????

        self.has_rebirth = False

        self.rebirth_used = False  # ?????????

        self.audio = AudioManager(self)

        # ?????????????????????????????????????????

        # self.backpack = BackpackManager()

        # ????????INTRO?????????CG

        self.state = GameState.INTRO

        self.intro_cg_manager.start()

        # ??????????CG??????????????????????????

        # self.state = GameState.PLAYING

        # self._start_game()

        # UI??????

        self.ui_manager = None

        self.upgrade_ui = None

        self.backpack_ui = None

        self.is_paused = False  # 暂停状态
        self.cheat_enabled = False  # 作弊模式开关
        self._boss_spawn_protection = 0  # Boss spawn protection timer

        #

        self.player: Player = None

        # ????o????????
        self.upgrade_option_generator = get_upgrade_option_generator()

        if hasattr(
        self,
        'upgrade_option_generator') and self.upgrade_option_generator:
            self.upgrade_option_generator.clear_selections()
            print("[DEBUG] ???o????")

        #

        self.bullets: list[Bullet] = []

        self.lasers: list = []    # ?

        self.knives: list = []    #

        self.novas: list = []    #

        self.enemies: list = []   # Enemy | Boss

        self.orbs: list[ExpOrb] = []

        self.damage_numbers = []  #
        self.enemy_bullets = []  # ???????
        self.enemy_novas = []     # 敌人Nova（IronBeastBoss/ShieldBoss）
        self.tesla_towers = []    # 特斯拉塔
        self.poison_clouds = []   # 毒雾
        self.enemy_lasers = []    # DragonSoulBoss的激光

        # ?

        self.spawner: EnemySpawner = None

        #

        self.level = 1

        self.level_timer = 0.0

        # UI ?
        # ????????UI??????
        from managers.ui_manager import UIManager
        self.ui_manager = UIManager(self)
        self.ui_manager.enable()

        self.upgrade_choices: list = []

        # UI?

        self.pause_ui_manager = arcade.gui.UIManager()

        self.pause_ui_manager.enable()

        self.pause_panel = None
        self._pause_buttons = []

        self.skill_points = 0  # ?

        self.acquired_tiers: dict = {}  # ?

        self._setup_ui()

        #

        self._bg_dirty = True

        self._bg_texture = None

        # ============================================================

        # UI ?

        # ============================================================

    def _setup_ui(self):

        # ---- ?----

        menu_box = arcade.gui.UIBoxLayout(vertical=True, align='center')

        title = arcade.gui.UILabel(

            text="?? Dragon's Tail ??",

            font_size=48, font_name="Arial",

            text_color=(100, 220, 255),

        )

        subtitle = arcade.gui.UILabel(

            text="????????????...???????????????????????????????",

            font_size=13, font_name="Arial",

            text_color=(140, 140, 200),

        )

        start_btn = arcade.gui.UIFlatButton(

            text="???????????",

            width=220, height=60

        )

        start_btn.on_click = lambda _: self._start_game()

        menu_box.add(title)

        menu_box.add(arcade.gui.UISpace(height=15))

        instructions = arcade.gui.UILabel(

            text="WASD ??????  |  ?????????  |  ?????????????????",

            font_size=14, font_name="Arial",

            text_color=(150, 150, 150),  # ???

        )

        menu_box.add(subtitle)

        menu_box.add(arcade.gui.UISpace(height=8))

        menu_box.add(instructions)

        menu_box.add(arcade.gui.UISpace(height=40))

        menu_box.add(start_btn)

        # ?UIAnchorLayout ?

        menu_anchor = arcade.gui.UIAnchorLayout(

            width=C.WINDOW_WIDTH, height=C.WINDOW_HEIGHT

        )

        menu_anchor.add(menu_box, anchor_x="center", anchor_y="center")

        self.ui_manager.add(menu_anchor)

        self._menu_box = menu_box

        # ---- ----

        upgrade_box = arcade.gui.UIBoxLayout(vertical=True, align='center')

        upgrade_anchor = arcade.gui.UIAnchorLayout(

            width=C.WINDOW_WIDTH, height=C.WINDOW_HEIGHT

        )

        upgrade_anchor.add(
        upgrade_box,
        anchor_x="center",
        anchor_y="center")

        self.ui_manager.add(upgrade_anchor)

        self._upgrade_box = upgrade_box

        self._upgrade_box.visible = False

        #  player on_draw ?player ?

        # ============================================================

        # ?/

        # ============================================================

    def _start_game(self):

        print(
        f"[DEBUG] _start_game called, level: {self.level}, _dialogue_done: {self._dialogue_done}")

        # ?????????

        self.state = GameState.PLAYING

        self.level = 1

        # ????player????

        self.player = Player(
        self.width // 2,
        self.height // 2,
        self.backpack)

        # ??????????????????????????????????
        self.player._game_ref = self

        # 初始武器：调用统一初始化方法
        self._init_default_weapon()

        # ????spawner???????????
        if self.spawner is None:
            self.spawner = EnemySpawner(self._register_enemy)

        # ??1??????????????????????????
        if "level_1_intro" not in self._dialogue_done:

            self._dialogue_done.add("level_1_intro")

            self.dialogue.start(

            DIALOGUES["level_1_intro"],

            callback=self._continue_after_level_1_dialogue

            )

            return  # ?????????????

        # 如果第1关开场对话已完成，直接开始游戏
        self.level_timer = 0.0
        self.current_bg_index = 0  # 设置初始背景
        if hasattr(self, "audio") and self.audio:
            self.audio.play_bgm_for_level(1)  # 播放第1关BGM
        
        self.bullets.clear()
        self.lasers.clear()
        self.knives.clear()
        self.novas.clear()
        self.enemies.clear()
        self.enemy_bullets.clear()
        self.enemy_novas.clear()
        self.enemy_lasers.clear()

        # ????spawner

        self.spawner.reset(self.level)
        eq_nl = [w.name if w else '??' for w in self.player.equipped_weapons]
        _eq3 = [w.name if w else '??' for w in self.player.equipped_weapons]

        # ?????????

        self.player.center_x = self.width // 2
        self.player.center_y = self.height // 2
        self.player._swarm_poison = 0.0
        self.player._swarm_poison_dps = 0.0
        self.player.hp = self.player.max_hp

        # ??????????????
        if hasattr(self.player, 'weapon_cooldowns'):
            for weapon_type in self.player.weapon_cooldowns:
                self.player.weapon_cooldowns[weapon_type] = 0

        # ???????????????????30??

        self.level_timer = 0.0

    def _continue_after_level_1_dialogue(self):
        """Level 1 intro dialogue finished - start game proper"""
        self.level_timer = 0.0
        # Set initial background and BGM for level 1
        self.current_bg_index = 0
        if hasattr(self, "audio") and self.audio:
            self.audio.play_bgm_for_level(1)
        # Reset spawner to ensure clean start after dialogue
        if hasattr(self, 'spawner') and self.spawner:
            self.spawner.reset(self.level)

    def add_damage_number(self, x, y, damage, is_crit=False):
        """??????????????"""
        import random

        # ??????
        dx = random.uniform(-10, 10)
        dy = random.uniform(-5, 5)

        self.damage_numbers.append({

            'x': x + dx,

            'y': y + dy,

            'text': str(int(damage)),

            'timer': 0.2,  # 0.2?

            'velocity_y': 50.0,  #

            'color': (255, 50, 50) if is_crit else (255, 255, 100),  # ?

            'scale': 1.2 if is_crit else 0.9

        })

    def _check_laser_hit_player(self, laser_info):
        """检测DragonSoulBoss激光是否击中玩家"""
        if not self.player:
            return
        x1, y1 = laser_info['x1'], laser_info['y1']
        x2, y2 = laser_info['x2'], laser_info['y2']
        px, py = self.player.center_x, self.player.center_y
        player_radius = C.PLAYER_SIZE
        # 点到线段距离公式
        dx = x2 - x1
        dy = y2 - y1
        length_sq = dx * dx + dy * dy
        if length_sq == 0:
            dist = math.hypot(px - x1, py - y1)
        else:
            t = ((px - x1) * dx + (py - y1) * dy) / length_sq
            t = max(0.0, min(1.0, t))
            near_x = x1 + t * dx
            near_y = y1 + t * dy
            dist = math.hypot(px - near_x, py - near_y)
        if dist < player_radius + laser_info.get('width', 15) * 0.5:
            # 找DragonSoulBoss实例，用它的can_deal_laser_damage控制频率
            boss = None
            for e in self.enemies:
                if isinstance(e, DragonSoulBoss):
                    boss = e
                    break
            if boss and boss.can_deal_laser_damage():
                actual = self.player.take_damage(laser_info['damage'], trigger_invincible=True)
                if actual > 0:
                    self.add_damage_number(px, py, actual)

    def _restart_game(self):
        """完全重置游戏，清空所有玩家强化和进度"""
        # 重置玩家对象（完全新建，清空所有强化、武器、等级）
        # 创建全新背包，清空所有强化和武器
        from managers.backpack_manager import BackpackManager
        self.backpack = BackpackManager()

        # 创建全新的玩家对象
        self.player = Player(
            self.width // 2,
            self.height // 2,
            self.backpack)

        self.player._game_ref = self

        from managers.weapon_definitions import get_weapon_definition
        from managers.backpack_manager import BackpackItem
        from utils.enums import ItemType

        # 初始武器：速射机枪放入武器槽0
        self._init_default_weapon()

        # 保留"level_1_intro"标记，避免死亡/胜利重开时再次播放第一关对话
        # 只清理其他对话标记（Boss对话等）
        keep = {"level_1_intro"}
        self._dialogue_done = {k for k in self._dialogue_done if k in keep}

        # 重置升级系统选择记录
        from upgrade_system_new import get_upgrade_option_generator
        generator = get_upgrade_option_generator()
        generator.clear_selections()

        # 重置spawner
        if self.spawner:
            self.spawner.reset(1)

        # 开始游戏
        self._start_game()

        self._upgrade_box.visible = False

        # ============================================================

    def _init_default_weapon(self):
        """初始化默认武器（速射机枪）"""
        try:
            from managers.weapon_definitions import get_weapon_definition
            from managers.backpack_manager import BackpackItem
            from utils.enums import ItemType
            from entities.new_player import PlayerWeapon

            mg_def = get_weapon_definition(WeaponType.TECH_MACHINE_GUN)
            if mg_def:
                if hasattr(self.player, 'backpack') and self.player.backpack:
                    bp_item = BackpackItem(ItemType.WEAPON, mg_def)
                    self.player.backpack.add_item(bp_item)
                    for i in range(len(self.player.backpack.backpack_items)):
                        if self.player.backpack.backpack_items[i] is not None:
                            item_ref = self.player.backpack.backpack_items[i]
                            if hasattr(item_ref, 'data') and hasattr(item_ref.data, 'weapon_type') and item_ref.data.weapon_type == WeaponType.TECH_MACHINE_GUN:
                                self.player.backpack.move_to_weapon_slot(i, 0)
                                print(f'[INIT] Default weapon: {mg_def.name} -> weapon slot 0')
                                break
                else:
                    self.player.equipped_weapons[0] = PlayerWeapon(mg_def)
                    print(f'[INIT] Default weapon (fallback): {mg_def.name} -> slot 0')
            else:
                print('[INIT] WARNING: Machine gun definition not found!')
        except Exception as e:
            import traceback
            print(f'[INIT] ERROR equipping default weapon: {e}')
            traceback.print_exc()

    def _register_enemy(self, enemy):
        # NOTE: enemies are also added via self.enemies.extend(spawned) in on_update
        # We keep this callback for any other side effects but skip the append
        # to avoid double-adding. spawner.update -> _on_spawn -> _register_enemy
        # is called BEFORE the spawned list is returned, so the enemy is already
        # in the spawned list that gets extend'd.
        pass

        # ============================================================

        #

    def on_update(self, dt: float):

        # ============================================================

        #

        if self.is_paused:
            return

        if self.state in (GameState.MENU, GameState.GAME_OVER,
                            GameState.LEVEL_CLEAR, GameState.GAME_WIN,
                            GameState.INTRO,
                            GameState.UPGRADING):
            self.ui_manager.on_update(dt)
            return

        # === 弹幕护体（仅在 playing 时生效） ===
        if self.player and hasattr(self.player, 'bullet_shield_enabled') and self.player.bullet_shield_enabled:
            if not hasattr(self.player, 'bullet_shield_timer'):
                self.player.bullet_shield_timer = 0.0
            self.player.bullet_shield_timer += dt
            if self.player.bullet_shield_timer >= 10.0:
                self.player.bullet_shield_timer = 0.0
                px, py = self.player.center_x, self.player.center_y
                for eb in list(self.enemy_bullets):
                    dx = eb.get('x', 0) - px
                    dy = eb.get('y', 0) - py
                    if dx*dx + dy*dy < 150*150:
                        self.enemy_bullets.remove(eb)

        # === 经验磁铁（仅在 playing 时生效） ===
        if self.player and hasattr(self.player, 'exp_magnet_enabled') and self.player.exp_magnet_enabled:
            if not hasattr(self.player, 'exp_magnet_timer'):
                self.player.exp_magnet_timer = 0.0
            self.player.exp_magnet_timer += dt
            if self.player.exp_magnet_timer >= 5.0:
                self.player.exp_magnet_timer = 0.0
                for orb in list(self.orbs):
                    if not orb._dead:
                        orb._dead = True
                        leveled = self.player.add_exp(orb.value)
                        if leveled:
                            print('[EXP] 经验磁铁拾取，升级')

        self.ui_manager.on_update(dt)

        # Dialogue active: pause game logic (enemies, bullets, spawner)
        if hasattr(self, 'dialogue') and self.dialogue.active:
            return

        self.level_timer += dt
        if self._boss_spawn_protection > 0:
            self._boss_spawn_protection -= 1

        # --- ?---
        if self.player:
            self.player.update(dt)

            # ?????????????????????????????????
            if hasattr(self.player, 'update_special_effects'):
                self.player.update_special_effects(dt, self)

        # ---
        if self.player and self.player.hp <= 0:
            self.state = GameState.GAME_OVER
            self._show_game_over()
            return

        # === 残血狂暴 ===
        if (self.player and hasattr(self.player, 'low_hp_fury_enabled')
            and self.player.low_hp_fury_enabled):
            hp_pct = self.player.hp / self.player.max_hp
            if hp_pct <= 0.3 and not getattr(self.player, '_low_hp_fury_active', False):
                self.player._low_hp_fury_active = True
                print('[FURY] 残血狂暴激活！伤害+30%，移速+15%')
            elif hp_pct > 0.3 and getattr(self.player, '_low_hp_fury_active', False):
                self.player._low_hp_fury_active = False
                print('[FURY] 血量恢复，狂暴解除')

        # ---  ---

        self._update_player_movement(dt)

        # ---  ---

        # ????????????Shooter????????????????

        self._auto_fire(dt)
        # ?????????????
        if (self.state == GameState.PLAYING and
            self.mouse_left_pressed and
            self.player and
            not self.is_paused):

            # ?????????
            mouse_x, mouse_y = self.mouse_position

            # ??????????
            attack_result = self.player.fire_weapons(
                mouse_x, mouse_y, self)

            # ???????????
            if attack_result:
                # ???
                for bullet_data in attack_result.get('bullets', []):
                    self._create_bullet_from_data(bullet_data)

                # ????
                for laser_data in attack_result.get('lasers', []):
                    self._create_laser_from_data(laser_data)

                # ???????
                for effect_data in attack_result.get('effects', []):
                    self._create_effect_from_data(effect_data)

            # ????????????????????
            for tower_data in attack_result.get('towers', []):
                if tower_data.get('type') == 'tesla_tower':
                    self.tesla_towers.append(tower_data)

            # ????????????????
            for cloud_data in attack_result.get('clouds', []):
                if cloud_data.get('type') == 'poison_cloud':
                    self.poison_clouds.append(cloud_data)
        # --- ?---
        if self.spawner:
            spawned = self.spawner.update(dt, self.enemies,
                                    self.player and self.player.center_x, self.player and self.player.center_y)
            if spawned:
                self.enemies.extend(spawned)

        # --- ---

        self._update_enemies(dt)

        # ---  ---

        self._update_bullets(dt)

        # ---  ---

        self._update_enemy_bullets(dt)

        # --- fire dots (燃烧地面) ---
        # Swarm中毒持续伤害
        if hasattr(self.player, '_swarm_poison') and self.player._swarm_poison > 0:
            self.player._swarm_poison -= dt
            poison_dps = getattr(self.player, '_swarm_poison_dps', 0)
            if poison_dps > 0:
                actual = self.player.take_damage(poison_dps * dt, trigger_invincible=True)
                if actual > 0:
                    self.add_damage_number(self.player.center_x, self.player.center_y, actual)

        self._update_fire_dots(dt)

        # --- poison clouds ---
        self._update_poison_clouds(dt)

        # --- ?&  ---

        self._update_orbs(dt)

        # --- ?---

        self._check_collisions()

        # --- ?---

        self._check_level_clear()

        # ---  ---

        for d in list(self.damage_numbers):

            d['timer'] -= dt

            if d['timer'] <= 0:

                self.damage_numbers.remove(d)

            else:

                d['y'] += d['velocity_y'] * dt

        # === 弹幕护体 ===
        if (hasattr(self.player, 'bullet_shield_enabled') and self.player.bullet_shield_enabled
            and hasattr(self.player, 'bullet_shield_timer')):
            self.player.bullet_shield_timer += dt
            if self.player.bullet_shield_timer >= 10.0:
                self.player.bullet_shield_timer = 0.0
                # 清除周围敌人子弹
                px, py = self.player.center_x, self.player.center_y
                for eb in list(self.enemy_bullets):
                    dx = eb.get('x', 0) - px
                    dy = eb.get('y', 0) - py
                    if dx*dx + dy*dy < 150*150:
                        self.enemy_bullets.remove(eb)

        # === 经验磁铁 ===
        if (hasattr(self.player, 'exp_magnet_enabled') and self.player.exp_magnet_enabled
            and hasattr(self.player, 'exp_magnet_timer')):
            self.player.exp_magnet_timer += dt
            if self.player.exp_magnet_timer >= 5.0:
                self.player.exp_magnet_timer = 0.0
                for orb in list(self.orbs):
                    if not orb._dead:
                        orb._dead = True
                        leveled = self.player.add_exp(orb.value)
                        if leveled:
                            print('[EXP] 经验磁铁拾取，升级')

        self.ui_manager.on_update(dt)

        # ============================================================

        #

        # ============================================================

    def _update_player_movement(self, dt: float):

        if not self.player:

            return


        if not self.player:

            return


        if not self.player:

            return


        if not self.player:

            return


        dx = dy = 0


    # arcade 3.x ?

        if self.keyboard[arcade.key.A] or self.keyboard[arcade.key.LEFT]: dx -= 1

        if self.keyboard[arcade.key.D] or self.keyboard[arcade.key.RIGHT]: dx += 1

        if self.keyboard[arcade.key.W] or self.keyboard[arcade.key.UP]: dy += 1

        if self.keyboard[arcade.key.S] or self.keyboard[arcade.key.DOWN]: dy -= 1

        if dx or dy:

            length = math.sqrt(dx * dx + dy * dy)

            dx, dy = dx / length, dy / length

            # 残血狂暴移速加成
            fury_spd_mult = 1.15 if (hasattr(self.player, '_low_hp_fury_active') and self.player._low_hp_fury_active) else 1.0
            self.player.center_x += dx * self.player.speed * fury_spd_mult
            self.player.center_y += dy * self.player.speed


        r = C.PLAYER_SIZE

        self.player.center_x = max(

            r, min(C.WINDOW_WIDTH - r, self.player.center_x))

        self.player.center_y = max(

            r, min(C.WINDOW_HEIGHT - r, self.player.center_y))


    # ============================================================

    #  &

    # ============================================================

    def _update_enemies(self, dt: float):
        if not self.player:
            return

        # ??????????????????????
        px, py = self.player.center_x, self.player.center_y

        # 每帧先清空上次敌人激光，再重新填充
        self.enemy_lasers.clear()

        for e in self.enemies:
            e.update_attributes(dt, px, py)

            # 减速效果（冰霜新星）
            if hasattr(e, '_slow_timer') and e._slow_timer > 0:
                e._slow_timer -= dt
                if e._slow_timer <= 0:
                    e._slow_timer = 0
                    if hasattr(e, '_speed_mult'):
                        e._speed_mult = 1.0

            # _shoot_cd 在 update_attributes 中已递减，此处不再重复

            if isinstance(e, DragonSoulBoss) and e._attack_active:
                for laser_info in e.get_laser_info(px, py):
                    if laser_info:
                        self.enemy_lasers.append(laser_info)

            elif isinstance(e, ShieldBoss):
                # ShieldBoss ?????????????????????????????????????
                if not (e._attack_mode == 0 and e._bomb_ready and e._bomb_warning_timer < e._bomb_warning_duration):
                    e.move_toward(px, py, dt * 60)

                # ShieldBoss nova????????
                for nova in e.get_nova_info(px, py):
                    if nova:
                        self.enemy_novas.append(nova)

            # ???Boss????????update_boss
            if hasattr(e, 'update_boss'):
                for bd in e.update_boss(dt, px, py):
                    if bd:
                        self.enemy_bullets.append(bd)

            # ??ShieldBoss??????????????????????????????????????
            # ???Boss????????get_minions
            if hasattr(e, 'get_minions'):
                for minion in e.get_minions():
                    if not getattr(minion, '_dead', False) and minion not in self.enemies:
                        self.enemies.append(minion)

            else:

                e.move_toward(px, py, dt * 60)

            # Minion????? ?

            if hasattr(e, "should_explode") and e.should_explode():

                e._dead = True

            #

            # 远程射击敌人
            _shooter_types = (ShooterEnemy, RangedEnemy, SpreadShooterEnemy,
                            RapidFireEnemy, BurstShooterEnemy, VoidShooterBoss)
            if isinstance(e, _shooter_types):
                for bd in e.update_shooting(dt, px, py):
                    if bd:
                        self.enemy_bullets.append(bd)

            # HealerEnemy: 持续治疗光环
            if isinstance(e, HealerEnemy):
                e.do_heal(self.enemies)

            # IronBeastBoss?????????
            if isinstance(e, IronBeastBoss):
                # ???????????
                for bd in e.update_shooting(dt, px, py):
                    if bd and isinstance(bd, dict) and bd.get("nova"):
                        self.enemy_novas.append(bd)

            # ???????????????
            # ?????update_minion_spawn????????????
            if hasattr(e, 'update_minion_spawn'):
                spawn = e.update_minion_spawn(dt, self.player.center_x, self.player.center_y)
                if spawn:
                    self.enemies.append(spawn)

            elif isinstance(e, MinionBoss):
                for bd in e.update_boss(dt, px, py):
                    if bd and isinstance(bd, dict) and bd.get("nova"):
                        self.enemy_novas.append(bd)

            # NovaEnemy: 周期性爆炸
            if isinstance(e, NovaEnemy):
                nova_dmg = e.do_pulse_damage(px, py)
                if nova_dmg > 0:
                    # 创建nova特效字典
                    self.enemy_novas.append({
                        'x': e.center_x, 'y': e.center_y,
                        'timer': 0.3, 'radius': 0,
                        'max_radius': 200, 'damage': nova_dmg,
                        'hit_enemies': set(),
                    })
                    # 直接对玩家造成伤害
                    actual = self.player.take_damage(nova_dmg, trigger_invincible=True)
                    if actual > 0:
                        self.add_damage_number(px, py, actual)

            # AuraBeaconEnemy: 激光伤害
            if isinstance(e, AuraBeaconEnemy):
                laser_dmg = e.do_laser_damage(px, py)
                if laser_dmg > 0:
                    actual = self.player.take_damage(laser_dmg, trigger_invincible=True)
                    if actual > 0:
                        self.add_damage_number(px, py, actual)

            # TeleportEnemy: 冲刺伤害检测(在碰撞检测时处理)
            # (碰撞检测在_check_collisions中处理)

            # DragonSoulBoss????????????get_laser_info?????????????

        # ?????????????

        self.enemies = [
        e for e in self.enemies if not getattr(
        e, '_dead', False)]

        # ============================================================

        # ?

        # ============================================================

    def _update_enemy_bullets(self, dt: float):
        if not self.player:
            return

        bullets_to_remove = []
        for b in list(self.enemy_bullets):
            # 移动子弹
            b['x'] += b.get('vx', 0) * 60 * dt
            b['y'] += b.get('vy', 0) * 60 * dt

            # 追踪弹逻辑
            if b.get('homing', 0) > 0 and self.player:
                dx = self.player.center_x - b['x']
                dy = self.player.center_y - b['y']
                dist = (dx*dx + dy*dy) ** 0.5
                if dist > 0:
                    b['vx'] += (dx/dist) * b['homing'] * 60
                    b['vy'] += (dy/dist) * b['homing'] * 60
                    spd = (b['vx']**2 + b['vy']**2) ** 0.5
                    if spd > 8:
                        b['vx'] = b['vx']/spd*8
                        b['vy'] = b['vy']/spd*8

            # 边界检测 - 超出屏幕移除
            if not (0 <= b['x'] <= C.WINDOW_WIDTH and 0 <= b['y'] <= C.WINDOW_HEIGHT):
                bullets_to_remove.append(b)
                continue

            # 碰撞检测 - 命中玩家 (use visual radius for consistency)
            dx = self.player.center_x - b['x']
            dy = self.player.center_y - b['y']
            player_hit_r = min(C.PLAYER_SIZE, 24)  # visual hitbox smaller than PLAYER_SIZE
            bullet_r = b.get('radius', 5)
            pr = player_hit_r + bullet_r
            if dx*dx + dy*dy < pr*pr:
                dmg = self.player.take_damage(b['damage'], trigger_invincible=True)
                if dmg > 0:
                    self.add_damage_number(self.player.center_x, self.player.center_y, dmg)
                bullets_to_remove.append(b)
                continue

        # 批量移除
        for b in bullets_to_remove:
            if b in self.enemy_bullets:
                self.enemy_bullets.remove(b)

    def _update_fire_dots(self, dt: float):
        """Update fire/burn ground damage areas"""
        if not hasattr(self, 'fire_dots') or not self.fire_dots:
            return
        to_remove = []
        for dot in self.fire_dots:
            dot['duration'] -= dt
            if dot['duration'] <= 0:
                to_remove.append(dot)
                continue
            dps = dot.get('damage_per_second', 0)
            if dps > 0:
                dmg_frame = dps * dt
                r = dot.get('radius', 40)
                cx, cy = dot['x'], dot['y']
                for enemy in list(self.enemies):
                    dx = enemy.center_x - cx
                    dy = enemy.center_y - cy
                    if dx*dx + dy*dy < r*r:
                        enemy.hp -= dmg_frame
        for dot in to_remove:
            if dot in self.fire_dots:
                self.fire_dots.remove(dot)

    def _update_poison_clouds(self, dt: float):
        """Update poison clouds: duration, damage, removal"""
        if not self.player:
            return
        clouds_to_remove = []
        for cloud in self.poison_clouds:
            cloud['duration'] -= dt
            if cloud['duration'] <= 0:
                clouds_to_remove.append(cloud)
                continue
            # Apply damage to enemies inside the cloud
            dps = cloud.get('damage_per_second', 0)
            if dps > 0:
                damage_this_frame = dps * dt
                cr = cloud.get('radius', 100)
                cx, cy = cloud['x'], cloud['y']
                for enemy in self.enemies:
                    dx = enemy.center_x - cx
                    dy = enemy.center_y - cy
                    if dx*dx + dy*dy < cr*cr:
                        enemy.hp -= damage_this_frame
                        if hasattr(enemy, 'is_boss') and enemy.is_boss:
                            pass  # Boss takes full damage
        for cloud in clouds_to_remove:
            if cloud in self.poison_clouds:
                self.poison_clouds.remove(cloud)

    def _check_laser_player_collision(self, laser):
        if not self.player:
            return False

        x1, y1 = laser['x1'], laser['y1']
        x2, y2 = laser['x2'], laser['y2']
        px, py = self.player.center_x, self.player.center_y

        dx = x2 - x1
        dy = y2 - y1

        # 如果激光是点（起终点相同）
        if dx == 0 and dy == 0:
            dist = math.sqrt((px - x1)**2 + (py - y1)**2)
            return dist < C.PLAYER_SIZE + laser.get('width', 5) / 2

        # 线段碰撞检测
        segment_length_sq = dx*dx + dy*dy
        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / segment_length_sq))
        closest_x = x1 + t * dx
        closest_y = y1 + t * dy
        dist = math.sqrt((px - closest_x)**2 + (py - closest_y)**2)
        laser_width = laser.get('width', 5)
        return dist < C.PLAYER_SIZE + laser_width / 2


    # ============================================================

    #

    # ============================================================

    def _auto_fire(self, dt: float):
        """?????????????????Shooter??????0.5????????"""

        if not self.player:
            return

        # ??????????????? on_mouse_press ????????????
        if hasattr(self.player, 'equipped_weapons') and self.player.equipped_weapons:
            for w in self.player.equipped_weapons:
                if w is not None:
                    return  # ??????????????????

        # ???????????????

            if not hasattr(self.player, '_auto_fire_cd'):

                self.player._auto_fire_cd = 0.0

                self.player._auto_fire_cd = max(0, self.player._auto_fire_cd - dt)

            if self.player._auto_fire_cd > 0:

                return

        # ????????0.5??

            self.player._auto_fire_cd = 0.5

        # ?????????

        # ?????????

            mx, my = self._mouse_x, self._mouse_y

            p = self.player

            dx = mx - p.center_x

            dy = my - p.center_y

            # ?????????????

            angle = math.degrees(math.atan2(dy, dx))


    def _update_shooting(self, dt: float):

        if not self.mouse[arcade.MOUSE_BUTTON_LEFT]:

            return


        p = self.player

        mx, my = self._mouse_x, self._mouse_y

        base_angle = math.degrees(math.atan2(my - p.center_y, mx - p.center_x))

        #

        p._w_cd[WeaponType.NORMAL] = max(0, p._w_cd[WeaponType.NORMAL] - dt)


    # ---- ?+  ----

        if p._w_cd[WeaponType.NORMAL] <= 0:

            p._w_cd[WeaponType.NORMAL] = p.fire_rate

            is_crit = random.random() < p.crit_chance

            base_dmg = p.damage * (2.0 if is_crit else 1.0)


        # ?

        total = p.bullet_count

        if total == 1:

            #

            self._spawn_bullet(p.center_x, p.center_y, base_angle,

                        base_dmg, p.bullet_speed, is_crit, p.pierce, p.homing)


        else:

            rad = math.radians(base_angle)


        dx = math.cos(rad)

        dy = math.sin(rad)

        #

        perp_x = -dy

        perp_y = dx

        #

        spacing = 20.0

        # ?

        total_width = spacing * (total - 1)

        start_offset = -total_width / 2

        for i in range(total):

            offset_x = perp_x * (start_offset + i * spacing)

            offset_y = perp_y * (start_offset + i * spacing)

            # ?

            spawn_x = p.center_x + offset_x

            spawn_y = p.center_y + offset_y

            self._spawn_bullet(spawn_x, spawn_y, base_angle,

                            base_dmg, p.bullet_speed, is_crit, p.pierce, p.homing)


    # ---- ?----

        if p.laser_damage > 0:

            p._w_cd[WeaponType.LASER] = max(0, p._w_cd[WeaponType.LASER] - dt)


        if p._w_cd[WeaponType.LASER] <= 0:

            p._w_cd[WeaponType.LASER] = 0.15  # ?.15?


        self._fire_laser(p.center_x, p.center_y, base_angle, p.laser_damage)


    # ----  ----

    # ---- ??????? SPREAD ----

        if p.spread_damage > 0:

            p._w_cd[WeaponType.SPREAD] = max(0, p._w_cd[WeaponType.SPREAD] - dt)


        if p._w_cd[WeaponType.SPREAD] <= 0:

            p._w_cd[WeaponType.SPREAD] = p.fire_rate  # ????????????????


        is_crit = random.random() < p.crit_chance

        base_dmg = p.spread_damage * (2.0 if is_crit else 1.0)

        # ???????????spread_angle????bullet_count????

        total = p.bullet_count

        if total == 1:

            # ?????????????????????????0??

            self._spawn_bullet(p.center_x, p.center_y, base_angle,

                            base_dmg, p.bullet_speed, is_crit, p.pierce, p.homing)


        else:

            # ?????????spread_angle????????????

            spread_rad = math.radians(p.spread_angle)

            start_angle = base_angle - spread_rad / 2

            if total > 1:

                angle_step = spread_rad / (total - 1) if total > 1 else 0


            else:

                angle_step = 0


            for j in range(total):

                angle = start_angle + angle_step * j

                self._spawn_bullet(p.center_x, p.center_y, angle,

                                base_dmg, p.bullet_speed, is_crit, p.pierce, p.homing)


        if p.knife_damage > 0:

            p._w_cd[WeaponType.KNIFE] = max(0, p._w_cd[WeaponType.KNIFE] - dt)


        if p._w_cd[WeaponType.KNIFE] <= 0:

            p._w_cd[WeaponType.KNIFE] = 0.6


        self._spawn_knife(p.center_x, p.center_y, base_angle,

                        p.knife_damage, p.bullet_speed * 1.5)


    # ---- Nova ----

        if p.nova_damage > 0:

            p.nova_cd = max(0, p.nova_cd - dt)


        if p.nova_cd <= 0:

            p.nova_cd = getattr(p, 'nova_rate', 2.0)


        self.novas.append({

            'x': p.center_x,

            'y': p.center_y,

            'radius': 0.0,

            'max_radius': getattr(p, 'nova_range', 150) * p.range_mult,

            'damage': p.nova_damage,

            'hit_enemies': set(),  # id

            'timer': 0.3,


        })


    # ============================================================

    #

    # ============================================================

    def _spawn_bullet(self, x: float, y: float, angle: float,
                damage: float, speed: float, is_crit: bool,
                pierce: int, homing: float):
        b = Bullet(x, y, angle, damage, speed,
            is_crit=is_crit, pierce=pierce, homing=homing)
        self.bullets.append(b)

            # ???????????? - ???????????????

        if self.player and hasattr(self.player, 'equipped_weapons'):

            from managers.weapon_implementations import execute_weapon_attack

            for weapon in self.player.equipped_weapons:

                if weapon.cooldown <= 0:

                    result = execute_weapon_attack(weapon.weapon_type, self.player, x, y, self)

                # ???????

                for bullet in result.bullets:

                    self.bullets.append(bullet)

                # ???????

                for laser in result.lasers:

                    self.lasers.append(laser)

                # ???????

                for effect in result.effects:
                    # 确保nova效果包含必需字段
                    if effect.get('type') in ('explosion', 'aoe_effect', 'frost_nova'):
                        if 'hit_enemies' not in effect:
                            effect['hit_enemies'] = set()
                        if 'max_radius' not in effect:
                            effect['max_radius'] = effect.get('radius', 100)
                        self.novas.append(effect)

                    elif effect.get('type') == 'lightning':

                        self.lasers.append(effect)

                # ?????????

                for tower in result.towers:

                    if not hasattr(self, 'tesla_towers'):

                        self.tesla_towers = []

                    self.tesla_towers.append(tower)

                # ???????????

                for cloud in result.clouds:

                    if not hasattr(self, 'poison_clouds'):

                        self.poison_clouds = []

                    self.poison_clouds.append(cloud)

                weapon.cooldown = weapon.attack_interval

    def _fire_laser(self, x: float, y: float, angle: float, damage: float):

        if not self.player:

            return


    # ?range_mult ?

        length = 500 * self.player.range_mult

        rad = math.radians(angle)

        x2 = x + math.cos(rad) * length

        y2 = y + math.sin(rad) * length

        self.lasers.append({

        'x1': x, 'y1': y,

        'x2': x2, 'y2': y2,

        'damage': damage,

        'timer': 0.15  # ?


    })

    def _spawn_knife(self, x: float, y: float, angle: float,

                damage: float, speed: float):

        # ?

        b = Bullet(x, y, angle, damage, speed,

            color=(255, 150, 0),  #

            radius=12,

            pierce=99)  # ?

        self.knives.append(b)

    def _update_bullets(self, dt: float):

            if not self.player:

                return


            if not self.player:

                return


            if not self.player:

                return


        # ??

            for b in self.bullets:

                #

                # 时空法球减速光环
                slow_aura = getattr(b, 'slow_aura_radius', 0)
                if slow_aura > 0:
                    for e in self.enemies:
                        dx = e.center_x - b.center_x
                        dy = e.center_y - b.center_y
                        if dx*dx + dy*dy < slow_aura*slow_aura:
                            e._slow_timer = 0.5
                            if not hasattr(e, '_speed_mult'):
                                e._speed_mult = 1.0
                            e._speed_mult = 0.5

                # 圣光之锤：飞到最远距离后飞回，造成两次伤害（去程+回程）
                # 通过 b.extras 访问特殊属性
                if b.extras.get('holy_hammer'):
                    if b.extras.get('returning', False):
                        # 回程：飞向玩家
                        dx = self.player.center_x - b.center_x
                        dy = self.player.center_y - b.center_y
                        dist = math.hypot(dx, dy)
                        if dist < 20:
                            b._dead = True  # 回到玩家手中，消失
                            self.player._holy_hammer_active = False  # 允许发射下一个
                        else:
                            b.change_x = (dx / dist) * b.speed
                            b.change_y = (dy / dist) * b.speed
                    else:
                        max_range = b.extras.get('max_range', 0)
                        traveled = b.extras.get('distance_traveled', 0) + math.hypot(b.change_x / 60, b.change_y / 60)
                        b.extras['distance_traveled'] = traveled
                        if traveled >= max_range:
                            b.extras['returning'] = True

                if b.homing > 0 and self.enemies:

                        # ??????????????????????????????


                    min_dist_sq = float('inf')

                    nearest = None

                    for e in self.enemies:

                        dx = e.center_x - b.center_x

                        dy = e.center_y - b.center_y

                        dist_sq = dx*dx + dy*dy

                        if dist_sq < min_dist_sq:

                            min_dist_sq = dist_sq

                            nearest = e


                    if nearest:

                        target_angle = math.degrees(math.atan2(nearest.center_y - b.center_y,

                                                        nearest.center_x - b.center_x))


                    cur_angle = math.atan2(b.change_y, b.change_x)

                    tgt_rad = math.radians(target_angle)

                    turn = min(b.homing * dt * 8, abs(tgt_rad - cur_angle))

                    new_angle = cur_angle + turn * (1 if tgt_rad >= cur_angle else -1)

                    b.change_x = math.cos(new_angle) * b.speed

                    b.change_y = math.sin(new_angle) * b.speed


                b.update()

                if b._dead:
                    # 圣光之锤消失时重置状态，允许发射下一个
                    if hasattr(self, 'player') and self.player and b.extras.get('holy_hammer'):
                        self.player._holy_hammer_active = False
                    self.bullets.remove(b)


        #

            for k in self.knives:

                k.update()


            #

                for e in self.enemies:

                    # ???AABB????????????????

                    knife_radius = k.width / 2

                    k_left = k.center_x - knife_radius

                    k_right = k.center_x + knife_radius

                    k_top = k.center_y + knife_radius

                    k_bottom = k.center_y - knife_radius

                    e_radius = C.BOSS_RADIUS if isinstance(e, Boss) else C.ENEMY_RADIUS

                    e_left = e.center_x - e_radius

                    e_right = e.center_x + e_radius

                    e_top = e.center_y + e_radius

                    e_bottom = e.center_y - e_radius

                    # AABB??????

                    if (k_left < e_right and k_right > e_left and

                        k_bottom < e_top and k_top > e_bottom):

                        dead = e.take_damage(k.damage, False)

                        k.pierce -= 1

                        if dead:

                            self._kill_enemy(e)


                        if k.pierce <= 0:
                            k._dead = True
                            break
                if k._dead:
                    self.knives.remove(k)

            # 分离处理 Laser 对象（激光步枪）和 dict（闪电效果）
            for laser in list(self.lasers):
                if isinstance(laser, dict):
                    laser['timer'] -= dt
                    for enemy in list(self.enemies):
                        x1, y1 = laser['x1'], laser['y1']
                        x2, y2 = laser['x2'], laser['y2']
                        ex, ey = enemy.center_x, enemy.center_y
                        line_len_sq = (x2 - x1)**2 + (y2 - y1)**2
                        if line_len_sq == 0:
                            dist_sq = (ex - x1)**2 + (ey - y1)**2
                        else:
                            t = max(0, min(1, ((ex - x1)*(x2 - x1) + (ey - y1)*(y2 - y1)) / line_len_sq))
                            proj_x = x1 + t * (x2 - x1)
                            proj_y = y1 + t * (y2 - y1)
                            dist_sq = (ex - proj_x)**2 + (ey - proj_y)**2
                        enemy_radius = C.BOSS_RADIUS if isinstance(enemy, Boss) else C.ENEMY_RADIUS
                        if dist_sq < enemy_radius**2:
                            # 精英猎手：对Boss额外伤害
                            laser_dmg = laser['damage']
                            if hasattr(self.player, 'boss_damage_bonus') and self.player.boss_damage_bonus > 0:
                                if getattr(enemy, '_boss', False) or isinstance(enemy, Boss):
                                    laser_dmg *= (1 + self.player.boss_damage_bonus)
                            dead = enemy.take_damage(laser_dmg, False)
                            if dead:
                                self._kill_enemy(enemy)
                    # 闪电权杖 aoe 伤害
                    aoe_r = laser.get('aoe_radius', 0)
                    if aoe_r > 0:
                        # 兼容 x1/x2 格式和 segments 格式
                        if 'x1' in laser:
                            cx = (laser['x1'] + laser['x2']) / 2
                            cy = (laser['y1'] + laser['y2']) / 2
                        elif 'segments' in laser:
                            seg = laser['segments']
                            cx = (seg[0][0] + seg[-1][0]) / 2
                            cy = (seg[0][1] + seg[-1][1]) / 2
                        else:
                            cx, cy = 0, 0
                        for enemy in list(self.enemies):
                            dx = enemy.center_x - cx
                            dy = enemy.center_y - cy
                            if dx*dx + dy*dy < aoe_r*aoe_r:
                                enemy.take_damage(laser['damage'], False)

                    if laser['timer'] <= 0:
                        self.lasers.remove(laser)
                else:
                    # Laser 类实例
                    laser.update(dt)
                    if laser._dead:
                        self.lasers.remove(laser)


        # Nova?
            for nova in list(self.novas):
                # 兼容缺少必填字段的nova
                if 'timer' not in nova:
                    nova['timer'] = nova.get('max_duration', 0.3)
                if 'hit_enemies' not in nova:
                    nova['hit_enemies'] = set()
                if 'max_radius' not in nova:
                    nova['max_radius'] = nova.get('radius', 100)
                if 'damage' not in nova:
                    nova['damage'] = 10.0  # 默认伤害
                nova['timer'] -= dt
                expand_speed = nova['max_radius'] / 0.2
                nova['radius'] = min(nova['radius'] + expand_speed * dt, nova['max_radius'])
                for enemy in list(self.enemies):
                    eid = id(enemy)
                    if eid in nova['hit_enemies']:
                        continue
                    dist = math.hypot(enemy.center_x - nova['x'], enemy.center_y - nova['y'])
                    if dist < nova['radius']:
                        nova['hit_enemies'].add(eid)
                        dead = enemy.take_damage(nova['damage'] * self.player.get_damage_multiplier(), False)
                        # 冰霜新星减速效果
                        slow_percent = nova.get('slow_percent', 0)
                        if slow_percent > 0:
                            slow_dur = nova.get('slow_duration', 2.0)
                            enemy._slow_timer = slow_dur
                            if not hasattr(enemy, '_speed_mult'):
                                enemy._speed_mult = 1.0
                            enemy._speed_mult = 1.0 - slow_percent / 100.0
                        if dead:
                            self._kill_enemy(enemy)


                if nova['timer'] <= 0:
                    self.novas.remove(nova)


        # ????Nova??????IronBeastBoss?????MinionBoss?????

            for nova in list(self.enemy_novas):
                # 兼容缺少必填字段
                if 'damage' not in nova:
                    nova['damage'] = 10.0
                nova['timer'] -= dt
                expand_speed = nova['max_radius'] / 0.3
                nova['radius'] = min(nova['radius'] + expand_speed * dt, nova['max_radius'])
                dist = math.hypot(self.player.center_x - nova['x'], self.player.center_y - nova['y'])
                if dist < nova['radius'] + C.PLAYER_SIZE and 'hit_player' not in nova:
                    nova['hit_player'] = True
                    actual = self.player.take_damage(nova['damage'], trigger_invincible=True)
                    if actual > 0:
                        self.add_damage_number(self.player and self.player.center_x, self.player and self.player.center_y, actual)
                if nova['timer'] <= 0:
                    self.enemy_novas.remove(nova)

            # DragonSoulBoss激光伤害
            for laser_info in self.enemy_lasers:
                # 检查玩家是否在激光路径上
                self._check_laser_hit_player(laser_info)

        # Tesla Tower ????????????????????



            if hasattr(self, 'tesla_towers') and self.tesla_towers:
                for tower in list(self.tesla_towers):
                    tower['duration'] -= dt
                    tower['attack_timer'] = tower.get('attack_timer', 0) + dt
                    if tower['duration'] <= 0:
                        self.tesla_towers.remove(tower)
                        continue
                    interval = tower.get('attack_interval', 1.0)
                    if tower['attack_timer'] >= interval:
                        tower['attack_timer'] = 0
                        self._tesla_tower_attack(tower)

        # ============================================================

        # ?

        # ============================================================


    def _tesla_tower_attack(self, tower: dict):
        import math

        tx, ty = tower['x'], tower['y']

        radius = tower['range']

        damage = tower['damage']

        chain = tower.get('chain_count', 3)

        targets = []

        for enemy in list(self.enemies):

            dx = enemy.center_x - tx

            dy = enemy.center_y - ty

            dist = math.sqrt(dx*dx + dy*dy)

            if dist <= radius and enemy.hp > 0:

                targets.append((enemy, dist))

        if not targets:

            return

        targets.sort(key=lambda x: x[1])

        primary = targets[0][0]

        primary.take_damage(damage)

        lightning = {'type': 'lightning',

            'x1': tx, 'y1': ty,

            'x2': primary.center_x, 'y2': primary.center_y,

            'damage': 0,  # 碰撞已由 take_damage 处理，视觉用

            'timer': 0.25, 'max_duration': 0.25}

        if not hasattr(self, 'lasers'):

            self.lasers = []

        self.lasers.append(lightning)

        # Chain lightning

        if chain > 1:

            already_hit = {id(primary)}

            current = primary

            for _ in range(chain - 1):

                nearest, nearest_dist = None, float('inf')

                for enemy, dist in targets:

                    if id(enemy) not in already_hit:

                        dx = enemy.center_x - current.center_x

                        dy = enemy.center_y - current.center_y

                        d = math.sqrt(dx*dx + dy*dy)

                        if d < nearest_dist:

                            nearest, nearest_dist = enemy, d

                if nearest and nearest_dist <= radius * 1.5:

                    current = nearest

                    current.take_damage(damage * 0.6)

                    already_hit.add(id(nearest))

                    self.lasers.append({'type': 'lightning',

                                'x1': current.center_x, 'y1': current.center_y,

                                'x2': nearest.center_x, 'y2': nearest.center_y,

                                'damage': damage,

                                'timer': 0.2, 'max_duration': 0.2})

                else:

                    break

    def _update_orbs(self, dt: float):

        #         print(f"[DEBUG] ?????????: {len(self.orbs)} ????????")

            for orb in list(self.orbs):
                orb.update(dt)
                if orb._dead:
                    self.orbs.remove(orb)

        # ============================================================

        # ?

        # ============================================================

    def _check_collisions(self):
        p = self.player

        # --- ??? vs ???? ---
        for b in list(self.bullets):
            if b._dead:
                continue
            dead = False
            for e in list(self.enemies):
                if b._dead:
                    break
                b_left = b.center_x - C.BULLET_RADIUS
                b_right = b.center_x + C.BULLET_RADIUS
                b_top = b.center_y + C.BULLET_RADIUS
                b_bottom = b.center_y - C.BULLET_RADIUS
                e_radius = C.BOSS_RADIUS if isinstance(e, Boss) else C.ENEMY_RADIUS
                e_left = e.center_x - e_radius
                e_right = e.center_x + e_radius
                e_top = e.center_y + e_radius
                e_bottom = e.center_y - e_radius
                if (b_left < e_right and b_right > e_left and
                    b_bottom < e_top and b_top > e_bottom):
                    # 精英猎手：对Boss额外伤害
                    bullet_dmg = b.damage
                    if hasattr(p, 'boss_damage_bonus') and p.boss_damage_bonus > 0:
                        if getattr(e, '_boss', False) or isinstance(e, Boss):
                            bullet_dmg *= (1 + p.boss_damage_bonus)
                    # ShieldEnemy友军护盾吸收
                    for protector in list(self.enemies):
                        if isinstance(protector, ShieldEnemy) and protector is not e:
                            bullet_dmg = protector.take_damage_to_ally(e, bullet_dmg)
                            if bullet_dmg <= 0:
                                break
                    if bullet_dmg > 0:
                        dead = e.take_damage(bullet_dmg, b.is_crit)
                    else:
                        dead = False
                    self.add_damage_number(e.center_x, e.center_y, bullet_dmg, b.is_crit)
                    # 穿透弹特殊强化：增加穿透次数
                    base_pierce = b.pierce
                    if hasattr(p, 'piercing_count') and p.piercing_count > 0:
                        base_pierce = max(base_pierce, p.piercing_count)
                    base_pierce -= 1
                    b.pierce = base_pierce
                    if b.pierce <= 0:
                        b._dead = True
                        # 圣光之锤消失时重置状态
                        if b.extras.get('holy_hammer') and p:
                            p._holy_hammer_active = False

                    # 闪电链特殊强化
                    if hasattr(p, 'lightning_chain_enabled') and p.lightning_chain_enabled:
                        import random as _rnd
                        if _rnd.random() < getattr(p, 'lightning_chain_prob', 0.15):
                            self._trigger_lightning_chain(p, e, b.damage)

                    # 子弹自带吸血（吸血镰刀）
                    bullet_life_steal = getattr(b, 'life_steal', 0.0)
                    if bullet_life_steal > 0:
                        p.heal(b.damage * bullet_life_steal)
                    # 玩家强化吸血
                    player_life_steal = getattr(p, 'life_steal_rate', 0)
                    if player_life_steal > 0 and dead:
                        p.heal(b.damage * player_life_steal)

                    # 自带爆炸（导弹、火球）
                    explosion_radius = getattr(b, 'explosion_radius', 0)
                    if explosion_radius > 0:
                        for ee in list(self.enemies):
                            if ee is not e:
                                dist = math.hypot(ee.center_x - e.center_x, ee.center_y - e.center_y)
                                if dist <= explosion_radius:
                                    ee_dead = ee.take_damage(b.damage * 0.5)
                                    if ee_dead:
                                        self._kill_enemy(ee)

                    # 燃烧地面（火球法杖）- 命中位置生成燃烧区域
                    burn_ground = getattr(b, 'burn_ground', 0.0)
                    if burn_ground > 0:
                        burn_dps = getattr(b, 'burn_dps', 8.0)
                        if not hasattr(self, 'fire_dots'):
                            self.fire_dots = []
                        self.fire_dots.append({
                            'type': 'burn_ground',
                            'x': e.center_x, 'y': e.center_y,
                            'damage_per_second': burn_dps,
                            'duration': burn_ground,
                            'max_duration': burn_ground,
                            'radius': 40,
                        })
                    if dead:
                        self._kill_enemy(e)
                    break

        # --- ?????? vs ??? ---
        for orb in list(self.orbs):
            if orb._dead:
                continue
            dx = p.center_x - orb.center_x
            dy = p.center_y - orb.center_y
            if dx*dx + dy*dy < (C.PLAYER_SIZE + C.ORB_RADIUS) ** 2:
                orb._dead = True
                leveled = p.add_exp(orb.value)
                if leveled:
                    print(f"[DEBUG] ???????????? {p.level}???????????????")

        # --- enemies vs player ---

        for e in list(self.enemies):
            px_c = p.center_x
            py_c = p.center_y
            if isinstance(e, BomberEnemy):
                dx = px_c - e.center_x
                dy = py_c - e.center_y
                dist = math.hypot(dx, dy) or 1
                e.center_x += (dx / dist) * e._speed
                e.center_y += (dy / dist) * e._speed
                new_dist = math.hypot(px_c - e.center_x, py_c - e.center_y)
                if new_dist < 30 and not e._exploded:
                    e._exploded = True
                    e._explosion_timer = 0.0
                    e._explosion_radius = 1
                    actual = p.take_damage(e._boom_damage, trigger_invincible=True)
                    if actual > 0:
                        self.add_damage_number(px_c, py_c, actual)
                elif e._exploded:
                    e._explosion_timer += 1/60
                    e._explosion_radius += 8
                    if e._explosion_timer > 0.4:
                        e._dead = True
                        self._kill_enemy(e)
                continue
            elif isinstance(e, SwarmEnemy):
                dx = px_c - e.center_x
                dy = py_c - e.center_y
                rs = C.PLAYER_SIZE + C.ENEMY_RADIUS
                if dx*dx + dy*dy < rs*rs:
                    actual = p.take_damage(e.damage, trigger_invincible=True)
                    if actual > 0:
                        self.add_damage_number(px_c, py_c, actual)
                    if not hasattr(p, '_swarm_poison'):
                        p._swarm_poison = 0.0
                    p._swarm_poison = max(p._swarm_poison, e._poison_duration)
                    p._swarm_poison_dps = max(getattr(p, '_swarm_poison_dps', 0), e._poison_damage)
                continue
            elif isinstance(e, TeleportEnemy):
                dash_dmg = e.do_dash_damage(px_c, py_c)
                if dash_dmg > 0:
                    actual = p.take_damage(dash_dmg, trigger_invincible=True)
                    if actual > 0:
                        self.add_damage_number(px_c, py_c, actual)
                if e._tp_state == 2:
                    continue
            elif isinstance(e, AuraBeaconEnemy):
                # 无碰撞伤害，只有激光伤害
                continue
            # normal enemy collision
            dx = px_c - e.center_x
            dy = py_c - e.center_y
            radius_sum = C.PLAYER_SIZE + (C.BOSS_RADIUS if isinstance(e, Boss) else C.ENEMY_RADIUS)
            if dx*dx + dy*dy < radius_sum * radius_sum:
                actual = p.take_damage(e.damage, trigger_invincible=True)
                if actual > 0:
                    self.add_damage_number(px_c, py_c, actual, is_crit=False)

    def _kill_enemy(self, e):
        p = self.player
        
        # 击杀爆炸特殊强化
        if p and hasattr(p, 'kill_explosion_enabled') and p.kill_explosion_enabled:
            import math as _m
            for ee in list(self.enemies):
                if ee is not e:
                    dist = _m.hypot(ee.center_x - e.center_x, ee.center_y - e.center_y)
                    if dist <= 100:
                        ee.take_damage(e.hp * 0.5, False)
        
        # 击杀回血（基础强化）
        if p and hasattr(p, 'base_upgrade_multipliers'):
            kill_heal = p.base_upgrade_multipliers.get(BaseUpgradeType.KILL_HEAL, 0)
            if kill_heal > 0:
                p.heal(kill_heal)
        # 吸血（特殊强化2%）
        if p and hasattr(p, 'life_steal_rate') and p.life_steal_rate > 0:
            p.heal(2.0)  # 基础
        
        self.enemies.remove(e)
        self.spawner.enemy_killed()

        # ?

        orb_count = random.randint(1, 3)

        for _ in range(orb_count):

            # ??????????????????????????????????

            ox = e.center_x + random.uniform(-30, 30)

            oy = e.center_y + random.uniform(-30, 30)

            # ???????????????????

            from utils import config as C

            ox = max(20, min(ox, C.WINDOW_WIDTH - 20))

            oy = max(20, min(oy, C.WINDOW_HEIGHT - 20))

            val = C.ORB_EXP_VALUE * (2 if isinstance(e, Boss) else 1)

        #             print(f"[DEBUG] ?????????: ???({ox:.1f}, {oy:.1f}), ?={val}")

            self.orbs.append(ExpOrb(ox, oy, val))

        # ??????????????????????????????????
            if hasattr(self.player, 'on_enemy_killed_at'):
                self.player.on_enemy_killed_at(e.center_x, e.center_y)


    def _collect_all_exp_orbs(self):
        """???????????????????????"""

        p = self.player

        for orb in list(self.orbs):
            if orb._dead:
                continue
            orb._dead = True
            leveled = p.add_exp(orb.value)
            if leveled:
                print(f"[DEBUG] ???????????? {p.level}")

    def _check_level_clear(self):
        """???????????

        ????
        - ??????????5????????????30???????
        - Boss?????5,10,15,20???????????Boss???????
        """

        # ???????????????????????????????????
        if self.state in [GameState.UPGRADING, GameState.GAME_WIN, GameState.LEVEL_CLEAR]:
            return

        # ????????Boss?????5???????
        is_boss_level = self.level % 5 == 0

        if is_boss_level:
            # Boss level: check if boss was spawned and defeated
            # Don't clear if boss is still pending spawn
            if getattr(self, '_boss_spawn_pending', False):
                return
            if self._boss_spawn_protection > 0:
                return  # Boss protection active

            boss_alive = False
            boss_was_spawned = False
            for enemy in self.enemies:
                if getattr(enemy, '_boss', False) or isinstance(enemy, Boss):
                    boss_alive = True
                    boss_was_spawned = True
                    break
            # Also check spawner if boss was spawned
            if hasattr(self, 'spawner') and self.spawner and self.spawner.boss_spawned:
                boss_was_spawned = True
            # Boss defeated only if boss was spawned and is now dead
            boss_defeated = boss_was_spawned and not boss_alive

            if boss_defeated:
                print(f"[DEBUG] Boss defeated at level {self.level}")
                # Boss击败后对话（如果有的话），结束后进入关前->强化流程
                defeat_dlg_key = {5: "level_5_defeat", 10: "level_10_defeat", 15: "level_15_defeat", 20: "level_20_defeat"}.get(self.level)
                if defeat_dlg_key and defeat_dlg_key not in self._dialogue_done:
                    self._dialogue_done.add(defeat_dlg_key)
                    self.dialogue.start(DIALOGUES[defeat_dlg_key], callback=self._on_boss_defeated)
                    self.state = GameState.PLAYING  # 对话中保持 PLAYING 以避免重复检测
                    return
                self._on_boss_defeated()
        else:
            # Normal level completed after 30 seconds
            if self.level_timer >= 30.0:  # 30s
                print(f"[DEBUG] Level {self.level} cleared, timer={self.level_timer:.1f}s")
                self.state = GameState.LEVEL_CLEAR
                self._show_upgrade_panel()

    def _end_level_now(self):
        """暂停面板：立刻结束本关，弹出强化面板"""
        self.level_timer = 0.0
        self.enemies.clear()
        self.bullets.clear()
        self.orbs.clear()
        self.state = GameState.LEVEL_CLEAR
        self._show_upgrade_panel()


    def _on_boss_defeated(self):
        """Boss击败后：直接弹强化面板"""
        self.state = GameState.LEVEL_CLEAR
        self._show_upgrade_panel()

    def _next_level(self):
        # Close upgrade panel and switch to PLAYING state
        if hasattr(self, 'new_upgrade_ui') and self.new_upgrade_ui:
            try:
                self.new_upgrade_ui.hide()
            except Exception:
                pass
        self.state = GameState.PLAYING
        self.level += 1
        self._enter_next_level()

    def _enter_next_level(self):
        """进入下一关的公共逻辑（升级关卡号、清屏、重置spawner、播放BGM）"""
        # Set background map index (4 maps, each covers 5 levels)
        self.current_bg_index = (self.level - 1) // 5 % 4
        print(f"[SCENE] Level {self.level} -> background map {self.current_bg_index + 1}")

        # Play BGM for current level group
        if hasattr(self, "audio") and self.audio:
            print(f"[BGM] Calling play_bgm_for_level({self.level}) from _enter_next_level")
            self.audio.play_bgm_for_level(self.level)

        self.level_timer = 0.0
        self.enemies.clear()
        self.bullets.clear()
        self.orbs.clear()

        # Reset spawner for new level
        if hasattr(self, 'spawner') and self.spawner:
            self.spawner.reset(self.level)
            print(f'[SPAWNER] Reset for level {self.level}')

        self._next_level_continue()

    def _next_level_continue(self):
        """进入下一关后，处理Boss对话或直接开始战斗"""
        dialogue_map = {
            5:  "level_5_boss",
            10: "level_10_boss",
            15: "level_15_boss",
            20: "level_20_boss",
        }

        dlg_key = dialogue_map.get(self.level)

        if dlg_key and dlg_key not in self._dialogue_done:
            self._dialogue_done.add(dlg_key)
            # Boss开场对话
            self.dialogue.start(DIALOGUES[dlg_key], callback=self._do_boss_continue)
            return

        # 没有Boss对话，直接开始战斗
        self._do_boss_continue()

    def _do_boss_continue(self, dlg_key=None):
        """After boss dialogue (or non-boss level init) - start the level properly"""
        is_boss_level = self.level % 5 == 0
        if is_boss_level:
            print(f"[DEBUG] Boss dialogue finished, level {self.level} (BOSS level)")
        else:
            print(f"[DEBUG] Level {self.level} starting (normal level)")

        if self.level > 20:
            self.state = GameState.GAME_WIN
            self._show_win()
            return

        if hasattr(self, 'new_upgrade_ui') and self.new_upgrade_ui:
            self.new_upgrade_ui.hide()

        self.state = GameState.PLAYING

        if is_boss_level:
            # Boss关：重置spawner并生成Boss
            self._boss_spawn_pending = True
            if hasattr(self, 'spawner') and self.spawner:
                self.spawner.reset(self.level)
                boss = self.spawner.spawn_boss()
                if boss:
                    self.enemies.append(boss)
                    self._boss_spawn_pending = False
                    self._boss_spawn_protection = 180  # 3 seconds at 60fps
                    print(f'[BOSS] Spawned boss for level {self.level}: {type(boss).__name__}')
                else:
                    print(f'[BOSS] WARNING: spawn_boss returned None for level {self.level}')
                    self._boss_spawn_pending = False
            else:
                print(f'[BOSS] WARNING: No spawner available for level {self.level}')
                self._boss_spawn_pending = False
        else:
            # 非Boss关：spawner已经在_next_level中reset过了，直接开始
            # 不需要再reset，也不需要spawn_boss
            pass


    # ============================================================
    # 作弊面板处理
    # ============================================================

    def _handle_cheat_selection(self, data):
        """处理作弊面板的选择 - 直接获得武器或强化，不受技能点限制"""
        if not data or len(data) != 2:
            return
        
        item_type, item_data = data
        
        if item_type == 'weapon':
            # 直接获得武器
            from managers.weapon_definitions import get_weapon_definition
            from managers.backpack_manager import BackpackItem
            from utils.enums import ItemType
            
            defn = get_weapon_definition(item_data)
            if defn:
                item = BackpackItem(ItemType.WEAPON, defn)
                if hasattr(self.player, 'backpack') and self.player.backpack:
                    success = self.player.backpack.add_item(item)
                    if success:
                        print(f"[CHEAT] 获得武器: {defn.name}")
                    else:
                        print(f"[CHEAT] 背包已满，无法添加武器 {defn.name}")
        
        elif item_type == 'base_upgrade':
            # 直接应用基础强化
            if hasattr(self.player, 'apply_base_upgrade'):
                self.player.apply_base_upgrade(item_data)
                print(f"[CHEAT] 获得基础强化: {item_data}")
        
        elif item_type == 'special_upgrade':
            # 直接应用特殊强化
            if hasattr(self.player, 'apply_special_upgrade'):
                self.player.apply_special_upgrade(item_data)
                print(f"[CHEAT] 获得特殊强化: {item_data}")

    # ============================================================

    #

    # ============================================================

    def _apply_upgrade_option(self, option):
        """Apply player selected upgrade (weapon or enhancement)."""

        # ??? tuple ????????? UI ?? (action, option) ?????? UpgradeOption??
        if isinstance(option, tuple):
            _, option = option

        # ?????o???o??
        if hasattr(self, 'upgrade_option_generator') and self.upgrade_option_generator:
            self.upgrade_option_generator.record_selection(option)

        print(f"[DEBUG] ???o??: {option}")

        if not option:
            return

        option_type = getattr(option, "item_type", None)
        if option_type is None:
            return

        if option_type == ItemType.WEAPON:
            weapon_type = getattr(option, "weapon_type", None)
            if weapon_type is None:
                return

            from managers.weapon_definitions import get_weapon_definition

            defn = get_weapon_definition(weapon_type)

            if defn:
                # 武器放入背包，而非直接装备
                from managers.backpack_manager import BackpackItem
                
                item = BackpackItem(ItemType.WEAPON, defn)
                if hasattr(self.player, 'backpack') and self.player.backpack:
                    success = self.player.backpack.add_item(item)
                    if success:
                        print(f"[REWARD] 武器 {defn.name} 放入背包")
                    else:
                        print(f"[WARNING] 背包已满，无法添加武器 {defn.name}")
                else:
                    # 如果没有背包系统，降级为直接装备
                    from entities.new_player import PlayerWeapon
                    pw = PlayerWeapon(defn)
                    for i in range(len(self.player.equipped_weapons)):
                        if self.player.equipped_weapons[i] is None:
                            self.player.equipped_weapons[i] = pw
                            print(f"[REWARD] Weapon: {defn.name} -> slot {i}")
                            break

        elif option_type == ItemType.BASE_UPGRADE:

            upgrade_type = getattr(option, "upgrade_type", None)

            if upgrade_type is None:

                return

            # ????????? - ??? new_player ????????????

            if hasattr(self.player, 'apply_base_upgrade'):

                self.player.apply_base_upgrade(upgrade_type)

                print(f"[REWARD] BaseUpgrade: {upgrade_type.name} ?????")

            else:

                    print(f"[ERROR] Player ??? apply_base_upgrade ????")

        elif option_type == ItemType.SPECIAL_UPGRADE:

            upgrade_type = getattr(option, "upgrade_type", None)

            if upgrade_type is None:

                return

            # ?????????? - ??? new_player ????????????

            if hasattr(self.player, 'apply_special_upgrade'):

                self.player.apply_special_upgrade(upgrade_type)

                print(f"[REWARD] SpecialUpgrade: {upgrade_type.name} ?????")

            else:

                print(f"[ERROR] Player ??? apply_special_upgrade ????")

    def _spend_all_and_next(self):
        """Skip upgrade, go to next level."""

        self._upgrade_box.visible = False

        # Keep skill points (do not reset)

        self._start_next_level()


    def _start_next_level(self):

        """Start the next level after upgrade."""

        self._next_level()

        self.state = GameState.PLAYING

    def _get_available_upgrades(self, count: int):

        # ???????o????????

            if hasattr(self, "upgrade_option_generator"):

                return self.upgrade_option_generator.generate_random_options(count)

            else:
                print("[WARN] upgrade_option_generator ???????????????")

                return []

    def _make_upgrade_button(self, upg: UpgradeOption) -> arcade.gui.UIFlatButton:

        #

        icons = {

            'MAX_HP': '??',

            'MOVE_SPEED': '??',

            'FIRE_RATE': '?',

            'DAMAGE': '??',

            'BULLET_SPEED': '??',

            'CRIT_CHANCE': '??',

            'HP_REGEN': '??',

            'LIFE_STEAL': '??',

            'BULLET_COUNT': '??',

            'SPREAD_ANGLE': '??',

            'PIERCE': '??',

            'HOMING': '??',

            'SHIELD': '???',

            'LASER_DAMAGE': '??',

            'KNIFE_DAMAGE': '???',

            'NOVA_DAMAGE': '??',

        }

        icon = icons.get(upg.type.name, '')

        label = f"{icon} {upg.name}\n            {upg.desc}"

        btn = arcade.gui.UIFlatButton(

            text=label,

            width=320, height=70,

        )

        btn.on_click = lambda _, u=upg: self._apply_upgrade(u)

        return btn

    def _apply_upgrade(self, upg: UpgradeOption):
        if self.skill_points <= 0:
            return
        cost = getattr(upg, "cost", 1)
        self.skill_points -= cost
        print(f"[COMPAT] apply upgrade: {upg.type if hasattr(upg, 'type') else 'unknown'}")
        if hasattr(upg, 'type') and hasattr(self, 'acquired_tiers'):
            upg_type_str = str(upg.type)
            if upg_type_str in self.acquired_tiers:
                self.acquired_tiers[upg_type_str] += 1
            else:
                self.acquired_tiers[upg_type_str] = 1

    def _try_rebirth(self) -> bool:
        """尝试重生"""
        p = self.player
        if p and hasattr(p, 'rebirth_available') and p.rebirth_available:
            p.rebirth_available = False
            p.hp = p.max_hp * 0.5
            # 清空敌人
            self.enemies.clear()
            self.enemy_bullets.clear()
            return True
        return False

    def _show_game_over(self):

        self._upgrade_box.clear()

        box = arcade.gui.UIBoxLayout(vertical=True, align="center")

        lbl = arcade.gui.UILabel(

            text="?? ??????...",

            font_size=36, bold=True,

            text_color=(255, 80, 80), align="center"

        )

        score_lbl = arcade.gui.UILabel(

            text=f"?????? {self.level} ???????...??????????...",

            font_size=18,

            text_color=(180, 180, 220), align="center",

        )

        btn = arcade.gui.UIFlatButton(

            text="?? ????????", width=200, height=45,

        )

        btn.on_click = lambda _: self._restart_game()

        box.add(lbl)

        box.add(score_lbl)

        box.add(arcade.gui.UISpace(height=20))

        box.add(btn)

        self._upgrade_box.add(box)

        self._upgrade_box.visible = True

    def _show_win(self):
        """?????????????"""
        if hasattr(self, '_upgrade_box'):
            self._upgrade_box.clear()
        self.state = GameState.GAME_WIN

    def _generate_victory_upgrades(self):
        """?????????????o?? - ???????????"""
        return []


    def on_key_press(self, symbol, modifiers):
        # CG
        if self.state == GameState.INTRO and hasattr(self, 'intro_cg_manager'):
            self.intro_cg_manager.handle_key_press(symbol, modifiers)
            return

        # Dialogue
        if self.dialogue.active:
            self.dialogue.advance()
            return

        # Movement
        if symbol == arcade.key.W or symbol == arcade.key.UP:
            self.player.velocity_y = self.player.move_speed
        elif symbol == arcade.key.S or symbol == arcade.key.DOWN:
            self.player.velocity_y = -self.player.move_speed
        elif symbol == arcade.key.A or symbol == arcade.key.LEFT:
            self.player.velocity_x = -self.player.move_speed
        elif symbol == arcade.key.D or symbol == arcade.key.RIGHT:
            self.player.velocity_x = self.player.move_speed
        # Restart on R
        elif symbol == arcade.key.R:
            if self.state in (GameState.GAME_OVER, GameState.GAME_WIN):
                self._restart_game()
        # Pause
        elif symbol == arcade.key.SPACE or symbol == arcade.key.ESCAPE:
            if not self.is_paused and self.state == GameState.PLAYING:
                self.is_paused = True
            elif self.is_paused:
                self.is_paused = False

    def on_key_release(self, symbol, modifiers):
        # Movement releasewwww
        if hasattr(self, 'player') and self.player:
            if symbol == arcade.key.W or symbol == arcade.key.UP:
                if self.player.velocity_y > 0:
                    self.player.velocity_y = 0
            elif symbol == arcade.key.S or symbol == arcade.key.DOWN:
                if self.player.velocity_y < 0:
                    self.player.velocity_y = 0
            elif symbol == arcade.key.A or symbol == arcade.key.LEFT:
                if self.player.velocity_x < 0:
                    self.player.velocity_x = 0
            elif symbol == arcade.key.D or symbol == arcade.key.RIGHT:
                if self.player.velocity_x > 0:
                    self.player.velocity_x = 0

    def on_mouse_press(self, x, y, button, modifiers):
        # Dialogue - 点击推进对话
        if self.dialogue and self.dialogue.active:
            self.dialogue.advance()
            return

        # ---- 暂停面板按钮点击 ----
        if self.is_paused and button == arcade.MOUSE_BUTTON_LEFT:
            for btn in self._pause_buttons:
                if (abs(x - btn['x']) < btn['w'] // 2 and
                    abs(y - btn['y']) < btn['h'] // 2):
                    if btn['action'] == 'resume':
                        self.is_paused = False
                    elif btn['action'] == 'end_level':
                        self.is_paused = False
                        self._end_level_now()
                    elif btn['action'] == 'cheat_toggle':
                        self.cheat_enabled = not self.cheat_enabled
                        # 保存状态以便暂停面板刷新显示
                    elif btn['action'] == 'exit':
                        self.is_paused = False
                        arcade.exit()
                    return

        # ????CG
        if self.state == GameState.INTRO and hasattr(self, 'intro_cg_manager'):
            self.intro_cg_manager.handle_mouse_press(x, y, button, modifiers)
            return

        # ?????????
        self.mouse_position = (x, y)

        # ????????????????? on_update ??????
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.mouse_left_pressed = True

        # ??UI????
        if hasattr(self, 'ui_manager') and self.ui_manager:
            self.ui_manager.on_mouse_press(x, y, button, modifiers)

        # ???????
        if self.state in (GameState.LEVEL_CLEAR, GameState.UPGRADING) and hasattr(self, 'new_upgrade_ui') and self.new_upgrade_ui:
            result = self.new_upgrade_ui.on_mouse_press(x, y)
            if result:
                action, data = result
                if action == 'cheat':
                    # 作弊面板点击
                    self._handle_cheat_selection(data)
                elif action == 'select':
                    print(f'[DEBUG] o??o??: {data}')
                elif action == 'confirm':
                    from managers.new_upgrade_ui import UpgradeOption as UIUpgradeOption
                    from upgrade_system_new import UpgradeOption as SystemUpgradeOption
                    from utils.enums import ItemType
                    # Check skill points
                    # Check skill points before applying
                    cost = getattr(data, 'cost', 1)
                    if self.skill_points < cost:
                        print(f'[WARN] Not enough skill points! Have {self.skill_points}, need {cost}')
                        return
                    if isinstance(data, UIUpgradeOption):
                        actual_option = SystemUpgradeOption(
                            item_type=data.item_type,
                            rarity=getattr(data, 'rarity', None),
                            name=getattr(data, 'name', ''),
                            description=getattr(data, 'description', ''),
                            weapon_type=data.item_id if data.item_type == ItemType.WEAPON else None,
                            upgrade_type=data.item_id if data.item_type != ItemType.WEAPON else None,
                        )
                    else:
                        actual_option = data
                    # Deduct from player (source of truth)
                    if hasattr(self.player, 'skill_points'):
                        self.player.skill_points -= cost
                        self.skill_points = self.player.skill_points
                    else:
                        self.skill_points -= cost
                    self._apply_upgrade_option(actual_option)
                    # Check if still have skill points
                    if self.skill_points > 0:
                        # Refresh with new random options
                        options = self._get_available_upgrades(5)
                        if hasattr(self, 'new_upgrade_ui') and self.new_upgrade_ui:
                            self.new_upgrade_ui.show(options, self.skill_points)
                    else:
                        # No more points - refresh panel to show "next level" button
                        # Don't auto-advance; let player click "next level"
                        if hasattr(self, 'new_upgrade_ui') and self.new_upgrade_ui:
                            self.new_upgrade_ui.show_no_more_upgrades()
                        else:
                            self._next_level()
                elif action in ('next_level', 'skip'):
                    self._next_level()
        return False


    def on_mouse_motion(self, x, y, dx, dy):
        """Handle mouse motion"""
        self.mouse_position = (x, y)
        
        # Upgrade panel hover
        if self.state in (GameState.LEVEL_CLEAR, GameState.UPGRADING):
            if hasattr(self, 'new_upgrade_ui') and self.new_upgrade_ui:
                self.new_upgrade_ui.on_mouse_motion(x, y)

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        """Handle mouse scroll"""
        # 作弊面板滚动
        if self.state in (GameState.LEVEL_CLEAR, GameState.UPGRADING):
            if hasattr(self, 'new_upgrade_ui') and self.new_upgrade_ui:
                if hasattr(self.new_upgrade_ui, 'cheat_panel') and self.new_upgrade_ui.cheat_panel:
                    self.new_upgrade_ui.cheat_panel.on_mouse_scroll(x, y, scroll_y)

    def on_mouse_release(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.mouse_left_pressed = False
            # 重置电磁炮蓄力
            if self.player and hasattr(self.player, '_railgun_charging'):
                self.player._railgun_charging = False
                self.player._railgun_charge_time = 0.0
        
        # 传递给升级UI处理拖拽放置
        if self.state == GameState.UPGRADING and self.new_upgrade_ui:
            if hasattr(self.new_upgrade_ui, 'on_mouse_release'):
                self.new_upgrade_ui.on_mouse_release(x, y)


    def _show_upgrade_panel(self):
        """???????????"""
        print("[DEBUG] ??????")
        self.state = GameState.UPGRADING
        # Use skill_points from player level-up (set in new_player.py)
        
        # ?????
        if hasattr(self.player, 'skill_points'):
            self.skill_points = self.player.skill_points
        
        # ??????
        options = self._get_available_upgrades(5)
        # 构建已拥有强化数据
        if self.player:
            upgrade_levels = getattr(self.player, 'upgrade_levels', {})
            special_upgrades = getattr(self.player, 'special_upgrades', set())
            owned = {
                'base': upgrade_levels,
                'special': special_upgrades,
            }
        else:
            owned = {'base': {}, 'special': set()}
        
        self.new_upgrade_ui.show(
            options, self.skill_points,
            equipped_weapons=self.player.equipped_weapons if self.player else [],
            backpack_weapons=[w for w in (self.player.backpack.backpack_items if self.player and hasattr(self.player, 'backpack') and self.player.backpack else [])],
            owned_upgrades=owned
        )

    def _create_bullet_from_data(self, bullet_data):
        """从数据创建子弹并添加到场景"""
        from entities.bullet import Bullet, create_bullet_from_data
        # 如果已经是 Bullet 对象，直接添加
        if isinstance(bullet_data, Bullet):
            self.bullets.append(bullet_data)
            return True
        # 否则从 dict 创建
        bullet = create_bullet_from_data(bullet_data)
        if bullet:
            self.bullets.append(bullet)
            return True
        return False

    def _create_laser_from_data(self, laser_data: dict):
        """创建激光并添加到场景"""
        from entities.bullet import Laser
        try:
            # 兼容多种格式：
            # 1) start_x/start_y/end_x/end_y
            # 2) x1/y1/x2/y2
            # 3) x/y/angle/length (new_player.py 中的激光步枪)
            x1 = laser_data.get('start_x', laser_data.get('x1', None))
            y1 = laser_data.get('start_y', laser_data.get('y1', None))
            x2 = laser_data.get('end_x', laser_data.get('x2', None))
            y2 = laser_data.get('end_y', laser_data.get('y2', None))

            # 如果是 x/y/angle/length 格式，计算端点
            if x1 is None and 'x' in laser_data and 'angle' in laser_data:
                import math
                cx, cy = laser_data['x'], laser_data['y']
                angle_rad = math.radians(laser_data['angle'])
                ln = laser_data.get('length', 500)
                x1 = cx
                y1 = cy
                x2 = cx + math.cos(angle_rad) * ln
                y2 = cy + math.sin(angle_rad) * ln

            if x1 is None:
                x1, y1, x2, y2 = 0, 0, 0, 0

            laser = Laser(
                x1, y1, x2, y2,
                laser_data.get('damage', 1),
                laser_data.get('duration', 0.5),
                laser_data.get('width', 10),
                laser_data.get('color', None)
            )
            self.lasers.append(laser)
        except Exception as e:
            print(f"[LASER] Error creating laser: {e}")

    def _create_effect_from_data(self, effect_data: dict):
        """????????????"""
        effect_type = effect_data.get('type', '')
        if effect_type == 'poison_cloud':
            if not hasattr(self, 'poison_clouds'):
                self.poison_clouds = []
            self.poison_clouds.append(effect_data)
        elif effect_type in ('aoe_effect', 'explosion', 'frost_nova'):
            if not hasattr(self, 'novas'):
                self.novas = []
            # Ensure required fields exist
            if 'timer' not in effect_data:
                effect_data['timer'] = effect_data.get('max_duration', 0.5)
            if 'max_radius' not in effect_data:
                effect_data['max_radius'] = effect_data.get('radius', 100)
            if 'hit_enemies' not in effect_data:
                effect_data['hit_enemies'] = set()
            self.novas.append(effect_data)
        elif effect_type == 'lightning':
            # Lightning should go to self.lasers for rendering and collision
            if not hasattr(self, 'lasers'):
                self.lasers = []
            if 'timer' not in effect_data:
                effect_data['timer'] = effect_data.get('duration', 0.25)
            if 'hit_enemies' not in effect_data:
                effect_data['hit_enemies'] = set()
            # 将 segments 格式转为 x1/y1/x2/y2（兼容两种格式）
            if 'x1' not in effect_data and 'segments' in effect_data:
                segs = effect_data['segments']
                if segs and len(segs) >= 2:
                    effect_data['x1'], effect_data['y1'] = segs[0]
                    effect_data['x2'], effect_data['y2'] = segs[1]
                else:
                    effect_data['x1'] = effect_data['y1'] = 0
                    effect_data['x2'] = effect_data['y2'] = 0
            self.lasers.append(effect_data)
        else:
            print(f"[EFFECT] Unknown effect type: {effect_type}")



    def on_draw(self):
        """??????"""
        self.clear()
        
        if self.state == GameState.INTRO:
            # ??CG
            if hasattr(self, 'intro_cg_manager'):
                self.intro_cg_manager.draw()
            return
        
        if self.state == GameState.MENU:
            # ????
            if hasattr(self, 'ui_manager') and self.ui_manager:
                self.ui_manager.draw()
            return
        
        # ????
        bg_index = getattr(self, 'current_bg_index', 0)
        if self.bg_textures and bg_index < len(self.bg_textures):
            bg = self.bg_textures[bg_index]
            if bg:
                arcade.draw_texture_rect(
                    bg,
                    arcade.rect.XYWH(
                        C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2,
                        C.WINDOW_WIDTH, C.WINDOW_HEIGHT
                    )
                )
        
        # ????????
        # self._draw_grid()
        
        # ?????
        for orb in self.orbs:
            orb.draw()
        
        # ????
        for enemy in self.enemies:
            enemy.draw()

        # DragonSoulBoss激光
        for laser_info in self.enemy_lasers:
            arcade.draw_line(
                laser_info['x1'], laser_info['y1'],
                laser_info['x2'], laser_info['y2'],
                laser_info['color'],
                laser_info['width']
            )
        
        # ????
        for bullet in self.bullets:
            bullet.draw()
        
        # ---- enemy bullets ----
        for b in self.enemy_bullets:
            if b.get('nova'):
                r = b.get('radius', 5)
                alpha_val = max(30, int(200 * b.get('timer', 0.3) / 0.3))
                arcade.draw_circle_filled(
                    b['x'], b['y'], r,
                    (255, 80, 80, alpha_val)
                )
                arcade.draw_circle_outline(
                    b['x'], b['y'], r,
                    (255, 200, 200, alpha_val), 2
                )
            else:
                r = b.get('radius', 5)
                homing = b.get('homing', 0)
                if homing > 0:
                    arcade.draw_circle_filled(b['x'], b['y'], r, (180, 50, 255))
                    arcade.draw_circle_outline(b['x'], b['y'], r, (220, 150, 255), 1)
                else:
                    arcade.draw_circle_filled(b['x'], b['y'], r, (255, 100, 50))
                    arcade.draw_circle_outline(b['x'], b['y'], r, (255, 200, 150), 1)
        
        # ---- player novas (冰霜新星/爆炸/星爆) ----
        for nova in self.novas:
            r = nova.get('radius', 0)
            if r > 0:
                alpha_val = max(30, int(200 * nova.get('timer', 0.3) / nova.get('max_duration', 0.3)))
                color = nova.get('color', (100, 200, 255))
                arcade.draw_circle_filled(
                    nova['x'], nova['y'], r,
                    color + (alpha_val,)
                )
                arcade.draw_circle_outline(
                    nova['x'], nova['y'], r,
                    (255, 255, 255, alpha_val), 2
                )
        
        # ---- enemy novas ----
        for nova in self.enemy_novas:
            r = nova.get('radius', 0)
            if r > 0:
                alpha_val = max(20, int(160 * nova.get('timer', 0.3) / 0.3))
                arcade.draw_circle_filled(
                    nova['x'], nova['y'], r,
                    (255, 60, 60, alpha_val)
                )
                arcade.draw_circle_outline(
                    nova['x'], nova['y'], r,
                    (255, 180, 180, alpha_val), 2
                )
        
        # ---- tesla towers ----
        if hasattr(self, 'tesla_towers'):
            for tower in self.tesla_towers:
                tx, ty = tower['x'], tower['y']
                tr = tower.get('range', 100)
                arcade.draw_circle_filled(tx, ty, 10, (50, 150, 255))
                arcade.draw_circle_outline(tx, ty, 10, (100, 200, 255), 2)
                arcade.draw_circle_outline(tx, ty, tr, (50, 150, 255, 60), 1)
        
        # ---- burn ground (燃烧地面) ----
        if hasattr(self, 'fire_dots'):
            for dot in self.fire_dots:
                cx, cy = dot['x'], dot['y']
                r = dot.get('radius', 40)
                dur = dot.get('duration', 1)
                max_dur = dot.get('max_duration', 2)
                alpha_val = max(20, int(100 * dur / max_dur))
                arcade.draw_circle_filled(cx, cy, r, (255, 100, 0, alpha_val))
                arcade.draw_circle_outline(cx, cy, r+3, (255, 200, 0, alpha_val), 1)

        # ---- poison clouds ----
        if hasattr(self, 'poison_clouds'):
            for cloud in self.poison_clouds:
                cx, cy = cloud['x'], cloud['y']
                cr = cloud.get('radius', 30)
                dur = cloud.get('duration', 1)
                max_dur = cloud.get('max_duration', 3)
                alpha_val = max(20, int(100 * dur / max_dur))
                arcade.draw_circle_filled(cx, cy, cr, (50, 200, 50, alpha_val))
                arcade.draw_circle_outline(cx, cy, cr, (100, 255, 100, alpha_val), 1)
        
        # ????
        for laser in self.lasers:
            if isinstance(laser, dict):
                # Lightning effect (dict format)
                alpha = int(255 * laser.get('timer', 0.25) / laser.get('max_duration', 0.25))
                arcade.draw_line(
                    laser['x1'], laser['y1'],
                    laser['x2'], laser['y2'],
                    (150, 200, 255, alpha),
                    3
                )
            else:
                # Laser object
                laser.draw()
        
        # ????
        if self.player:
            self.player.draw()
        
        # ??HUD
        self._draw_hud()
        
        # ??????
        for dn in self.damage_numbers:
            if isinstance(dn, dict):
                # dict format
                arcade.draw_text(
                    dn.get('text', ''),
                    dn.get('x', 0), dn.get('y', 0),
                    dn.get('color', arcade.color.WHITE),
                    dn.get('size', 14),
                    anchor_x="center"
                )
            else:
                # object format
                dn.draw()
        
        # ????
        if hasattr(self, 'dialogue') and self.dialogue.active:
            self.dialogue.draw()
        
        # ??????
        if self.state == GameState.UPGRADING or self.state == GameState.LEVEL_CLEAR:
            if hasattr(self, 'new_upgrade_ui') and self.new_upgrade_ui:
                self.new_upgrade_ui.draw()
        
        # ????????
        if self.state == GameState.GAME_OVER:
            arcade.draw_rect_filled(
                arcade.rect.XYWH(C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2, C.WINDOW_WIDTH, C.WINDOW_HEIGHT),
                (0, 0, 0, 180)
            )
            arcade.draw_text(
                "GAME OVER",
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2 + 50,
                arcade.color.RED, 48,
                anchor_x="center", anchor_y="center"
            )
            arcade.draw_text(
                f"Level: {self.level}",
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2 - 20,
                arcade.color.WHITE, 24,
                anchor_x="center", anchor_y="center"
            )
            arcade.draw_text(
                "按 R 重新开始",
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2 - 80,
                arcade.color.YELLOW, 20,
                anchor_x="center", anchor_y="center"
            )
        
        # ??????
        if self.state == GameState.GAME_WIN:
            arcade.draw_rect_filled(
                arcade.rect.XYWH(C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2, C.WINDOW_WIDTH, C.WINDOW_HEIGHT),
                (0, 0, 0, 180)
            )
            arcade.draw_text(
                "VICTORY!",
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2 + 50,
                arcade.color.GOLD, 48,
                anchor_x="center", anchor_y="center"
            )
            arcade.draw_text(
                "You have completed all levels!",
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2 - 20,
                arcade.color.WHITE, 24,
                anchor_x="center", anchor_y="center"
            )
            arcade.draw_text(
                "按 R 重新开始  |  按 ESC 返回菜单",
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT // 2 - 70,
                (200, 200, 200), 18,
                anchor_x="center", anchor_y="center"
            )

        # ---- 暂停面板 ----
        if self.is_paused and self.state == GameState.PLAYING:
            self._draw_pause_panel()

    def _draw_pause_panel(self):
        """绘制暂停面板 - 半透明遮罩 + 三个按钮"""
        cx = C.WINDOW_WIDTH // 2
        cy = C.WINDOW_HEIGHT // 2

        # 半透明遮罩
        arcade.draw_rect_filled(
            arcade.rect.XYWH(cx, cy, C.WINDOW_WIDTH, C.WINDOW_HEIGHT),
            (0, 0, 0, 160)
        )

        # 面板背景
        panel_w, panel_h = 360, 320
        panel_left = cx - panel_w // 2
        panel_bottom = cy - panel_h // 2

        arcade.draw_rect_filled(
            arcade.rect.XYWH(cx, cy, panel_w, panel_h),
            (30, 30, 50, 230)
        )
        arcade.draw_rect_outline(
            arcade.rect.XYWH(cx, cy, panel_w, panel_h),
            (100, 140, 220, 200), 3
        )

        # 标题
        arcade.draw_text(
            "⏸ 暂停",
            cx, cy + 120,
            arcade.color.WHITE, 32,
            anchor_x="center", anchor_y="center"
        )

        # 按钮尺寸
        btn_w, btn_h = 260, 50
        btn_x = cx
        btn_start_y = cy + 30
        btn_gap = 60

        # 四个按钮：继续游戏、进入下一关、作弊开关、退出游戏
        self._pause_buttons = []
        cheat_label = "🛠 作弊: ON" if self.cheat_enabled else "🛠 作弊: OFF"
        labels = ["▶ 继续游戏", "⏭ 结束本关", cheat_label, "✕ 退出游戏"]
        colors = [(40, 120, 60), (200, 120, 30), (80, 40, 40) if self.cheat_enabled else (40, 40, 80), (140, 40, 40)]
        hover_colors = [(60, 160, 80), (240, 150, 50), (120, 60, 60) if self.cheat_enabled else (60, 60, 120), (180, 60, 60)]
        actions = ["resume", "end_level", "cheat_toggle", "exit"]

        for i, (label, color, hover_color, action) in enumerate(zip(labels, colors, hover_colors, actions)):
            by = btn_start_y - i * btn_gap
            # 检测鼠标悬停
            is_hover = (abs(self.mouse_position[0] - btn_x) < btn_w // 2 and
                       abs(self.mouse_position[1] - by) < btn_h // 2)
            c = hover_color if is_hover else color

            arcade.draw_rect_filled(
                arcade.rect.XYWH(btn_x, by, btn_w, btn_h),
                (*c, 220)
            )
            arcade.draw_rect_outline(
                arcade.rect.XYWH(btn_x, by, btn_w, btn_h),
                (200, 200, 200, 180), 2
            )
            arcade.draw_text(
                label,
                btn_x, by,
                arcade.color.WHITE, 20,
                anchor_x="center", anchor_y="center"
            )
            self._pause_buttons.append({
                'action': action,
                'x': btn_x, 'y': by,
                'w': btn_w, 'h': btn_h
            })

    def _draw_hud(self):
        """绘制HUD（血条、经验条等）"""
        if not self.player:
            return
        
        # 获取玩家属性（兼容不同属性名）
        current_hp = getattr(self.player, 'hp', getattr(self.player, 'current_health', 100))
        max_hp = getattr(self.player, 'max_hp', getattr(self.player, 'max_health', 100))
        player_level = getattr(self.player, 'level', 1)
        
        # 绘制血条背景
        arcade.draw_rect_filled(
            arcade.rect.XYWH(110, C.WINDOW_HEIGHT - 30, 200, 20),
            arcade.color.DARK_GRAY
        )
        
        # 绘制血条
        health_percent = current_hp / max_hp if max_hp > 0 else 1
        health_width = 200 * health_percent
        arcade.draw_rect_filled(
            arcade.rect.XYWH(110 - (200 - health_width) / 2, C.WINDOW_HEIGHT - 30, health_width, 20),
            arcade.color.RED
        )
        
        # 绘制血条文字
        arcade.draw_text(
            f"{int(current_hp)}/{int(max_hp)}",
            110, C.WINDOW_HEIGHT - 30,
            arcade.color.WHITE, 12,
            anchor_x="center", anchor_y="center"
        )
        
        # 绘制等级
        arcade.draw_text(
            f"Level: {player_level}",
            10, C.WINDOW_HEIGHT - 60,
            arcade.color.WHITE, 16
        )
        
        # 绘制当前关卡
        arcade.draw_text(
            f"Stage: {self.level}",
            10, C.WINDOW_HEIGHT - 85,
            arcade.color.WHITE, 16
        )
        
        # 绘制经验条
        if hasattr(self.player, 'exp') and hasattr(self.player, 'exp_to_next'):
            exp_percent = self.player.exp / self.player.exp_to_next
            arcade.draw_rect_filled(
                arcade.rect.XYWH(110, C.WINDOW_HEIGHT - 110, 200, 10),
                arcade.color.DARK_GRAY
            )
            arcade.draw_rect_filled(
                arcade.rect.XYWH(110 - (200 - 200 * exp_percent) / 2, C.WINDOW_HEIGHT - 110, 200 * exp_percent, 10),
                arcade.color.YELLOW
            )


        # 绘制倒计时
        is_boss_level = self.level % 5 == 0
        if not is_boss_level and self.state == GameState.PLAYING:
            time_left = max(0, 30.0 - self.level_timer)
            timer_color = arcade.color.WHITE if time_left > 10 else arcade.color.RED
            arcade.draw_text(
                f"{time_left:.1f}s",
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT - 35,
                timer_color, 24,
                anchor_x="center", anchor_y="center"
            )
        elif is_boss_level and self.state == GameState.PLAYING:
            arcade.draw_text(
                "BOSS",
                C.WINDOW_WIDTH // 2, C.WINDOW_HEIGHT - 35,
                arcade.color.RED, 28,
                anchor_x="center", anchor_y="center"
            )
        
        # ===== 武器槽 HUD 显示 =====
        weapon_slot_start_x = 20
        weapon_slot_start_y = C.WINDOW_HEIGHT - 175
        slot_size = 48
        slot_gap = 8
        
        # 获取 weapon_slots
        has_backpack = hasattr(self.player, 'backpack') and self.player.backpack is not None
        weapon_slots = []
        if has_backpack:
            weapon_slots = getattr(self.player.backpack, 'weapon_slots', [])
        # 如果没有 backpack，尝试直接读 equipped_weapons
        if not weapon_slots and hasattr(self.player, 'equipped_weapons'):
            # 从 equipped_weapons 构建显示数据
            for w in self.player.equipped_weapons:
                if w is not None:
                    weapon_slots.append(w)
                else:
                    weapon_slots.append(None)
        
        from managers.texture_manager import texture_manager
        
        for i in range(4):
            sx = weapon_slot_start_x + i * (slot_size + slot_gap)
            sy = weapon_slot_start_y
            
            # 背景
            arcade.draw_lbwh_rectangle_filled(sx, sy, slot_size, slot_size, (30, 30, 50, 200))
            arcade.draw_lbwh_rectangle_outline(sx, sy, slot_size, slot_size, (80, 80, 120), 2)
            
            # 槽位编号
            arcade.draw_text(
                str(i + 1),
                sx + 4, sy + 4,
                arcade.color.GRAY, 10,
                anchor_x="left", anchor_y="bottom"
            )
            
            # 武器内容
            if i < len(weapon_slots) and weapon_slots[i] is not None:
                slot_item = weapon_slots[i]
                # 获取武器名——兼容 BackpackItem 和 PlayerWeapon 对象
                if hasattr(slot_item, 'item_type'):
                    # BackpackItem 对象
                    weapon_name = getattr(slot_item.data, 'name', getattr(slot_item, 'name', ''))
                elif hasattr(slot_item, 'definition'):
                    # PlayerWeapon / PlayerWeaponInstance 对象
                    weapon_name = getattr(slot_item.definition, 'name', getattr(slot_item, 'name', ''))
                else:
                    weapon_name = getattr(slot_item, 'name', '')
                
                tex = texture_manager.get_weapon_texture(weapon_name)
                if tex:
                    arcade.draw_texture_rect(
                        tex,
                        arcade.rect.XYWH(sx + slot_size / 2, sy + slot_size / 2,
                                       slot_size - 8, slot_size - 8)
                    )
                else:
                    # 文字降级
                    arcade.Text(
                        weapon_name[:3],
                        sx + slot_size / 2, sy + slot_size / 2,
                        arcade.color.WHITE, 10,
                        anchor_x='center', anchor_y='center'
                    ).draw()

