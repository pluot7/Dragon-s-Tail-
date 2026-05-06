# 🐉 Dragon's Tail — 龙之尾

> 竖版射击 × Roguelike | Python Arcade 3.x

扮演无名战士，踏上危机四伏的塔顶之路。每隔 5 层迎战强大的 Boss，收集强化打造独一无二的战斗流派，在 20 层巅峰之战中终结混沌。

![demo](https://img.shields.io/badge/Platform-Windows-blue)
![python](https://img.shields.io/badge/Python-3.12%2B-green)
![arcade](https://img.shields.io/badge/Arcade-3.3.3-yellow)
![license](https://img.shields.io/badge/License-MIT-orange)

---

## ✨ 游戏特色

- **16 种武器** — 科技 / 魔法双系，每种机制不同
- **4 大 Boss** — 每 5 层一场史诗战斗，各有独特技能
- **12 种普通敌人** — 近战、射击、特殊能力，搭配随关卡演进
- **升级系统** — 基础强化（可堆叠）+ 特殊强化（唯一被动）
- **剧情对话** — 8 段剧情事件，立绘 + 逐字动画
- **BGM 系统** — 不同关卡/局势自动切换背景音乐
- **成就系统** — 内置作弊面板（仅供调试）

## 🎮 截图

| 战斗场景 | 升级选择 | Boss 战 |
|---------|---------|--------|
| *(待添加)* | *(待添加)* | *(待添加)* |

## 🕹️ 操作说明

| 按键 | 功能 |
|------|------|
| `W/A/S/D` | 移动 |
| `鼠标左键` | 开火 |
| `Q/E` | 切换武器 |
| `1~5` | 数字键切换武器 |
| `空格 / ESC` | 暂停 |
| `R` | 游戏结束后重新开始 |
| `Enter` | 对话推进 |
| `TAB` | 切换作弊面板（需在暂停菜单开启） |

## 🗺️ 关卡结构

| 关卡 | 类型 | 内容 |
|------|------|------|
| 1-4 | 普通关 | 生存模式，清理敌人即可进入升级 |
| **5** | **Boss 关** | **虚灵射手·虚空使徒** — 远程弹幕 Boss |
| 6-9 | 普通关 | 敌人种类逐渐丰富 |
| **10** | **Boss 关** | **钢铁巨兽·铁心** — 三段突进 + 星爆 + 分身 |
| 11-14 | 普通关 | 高难度混合波次 |
| **15** | **Boss 关** | **龙魂·焚翼者·德拉贡** — 激光扫射 |
| 16-19 | 普通关 | 终极挑战波次 |
| **20** | **最终 Boss** | **护盾 Boss** — 烈焰护盾 + 大范围爆炸 |

## 🔫 武器系统

### 科技侧（8 种）

| 武器 | 描述 |
|------|------|
| **速射机枪** | 高射速连射，基础输出 |
| **霰弹炮** | 扇面 5 发散弹，近身爆发 |
| **激光步枪** | 瞬间命中，持续伤害 |
| **导弹发射器** | 追踪导弹，自动制导 |
| **电磁炮** | 蓄力攻击，按住越久伤害越高 |
| **火焰喷射器** | 近距离火焰灼烧，持续伤害 |
| **高斯步枪** | 高精度单发，高暴击 |
| **特斯拉线圈** | 弹射电弧，连锁打击 |

### 魔法侧（8 种）

| 武器 | 描述 |
|------|------|
| **奥术飞弹** | 自动追踪的飞弹群 |
| **火球法杖** | 大范围爆炸火球 |
| **冰霜新星** | 环形扩散冰霜攻击 |
| **闪电权杖** | 高伤害单点闪电 |
| **圣光之锤** | 召唤圣锤从天而降 |
| **毒雾法杖** | 持续毒雾区域 |
| **时空法球** | 减速场控 |
| **吸血镰刀** | 造成伤害时回复生命 |

> 开局随机获得 2 种武器，升级时可再获得 1 种。上限 5 种武器。

## ⚡ 强化系统

### 基础强化（10 种 · 可堆叠）

| 强化 | 效果 |
|------|------|
| 火力 | 子弹伤害 +10% |
| 射速 | 攻击间隔 -8% |
| 暴击率 | 暴击概率 +5% |
| 暴击伤害 | 暴击倍率 +20% |
| 生命上限 | 最大生命 +15 |
| 护甲 | 受到伤害 -1 |
| 移动速度 | 移速 +8% |
| 生命恢复 | 每秒回复 0.5 HP |
| 经验获取 | 经验收益 +10% |
| 击杀回血 | 击杀敌人回复 2 HP |

### 特殊强化（8 种 · 唯一被动）

| 强化 | 效果 |
|------|------|
| 穿透弹 | 子弹穿透 2 个敌人 |
| 追踪弹 | 子弹获得微弱追踪 |
| 闪电链 | 15% 概率触发连锁闪电 |
| 吸血 | 造成伤害的 2% 转化为生命 |
| 弹幕护体 | 每 10 秒清除周围子弹 |
| 精英猎手 | 对 Boss 伤害 +25% |
| 残血狂暴 | 生命 <30% 时伤害 +30%、移速 +15% |
| 经验磁铁 | 自动拾取全屏经验球 |

> 每次升级出现 3 张牌，可刷新一次。特殊强化每种只能拿一次。

## 👾 敌人图鉴

### 普通敌人（碰撞伤害型）

| 敌人 | 特点 |
|------|------|
| **Normal** | 标准敌人，均衡属性 |
| **Fast** | 高速直冲，低血量 |
| **Tank** | 高血量缓慢推进 |
| **HeavyHitter** | 高伤害低攻速 |
| **Swarm** | 集群出现，碰撞施加毒液 DoT |
| **Bomber** | 死亡时爆炸造成范围伤害 |

### 射击敌人

| 敌人 | 特点 |
|------|------|
| **Shooter** | 基础远程射击 |
| **SpreadShooter** | 散弹射击 |
| **RapidFire** | 快速连射 |
| **BurstShooter** | 三连发 burst |
| **NovaEnemy** | 脉冲范围爆炸，1.5 秒冷却 |
| **AuraBeacon** | 蓄力 1 秒 → 激光光束 1 秒，不动时发射 |

### 特殊敌人

| 敌人 | 特点 |
|------|------|
| **ShieldEnemy** | 450px 范围护盾，替友军挡伤害，破盾 2 秒后再生 |
| **HealerEnemy** | 225px 持续治疗光环，每秒回复 10% HP |
| **TeleportEnemy** | 瞬移到玩家附近 → 蓄力 1 秒 → 150px 冲刺攻击 |

### Boss

| Boss | 关数 | 技能 |
|------|------|------|
| **虚灵射手·虚空使徒** | 第 5 关 | 多重弹幕散射 |
| **钢铁巨兽·铁心** | 第 10 关 | 三段突进 + 星爆 + 召唤分身（40% 属性） |
| **龙魂·焚翼者·德拉贡** | 第 15 关 | 激光扫射 |
| **护盾 Boss** | 第 20 关 | 烈焰护盾 + 大范围爆炸 |

## 📦 安装与运行

### 前置要求

- Python 3.12+
- pip

### 快速启动

```bash
# 克隆仓库
git clone https://github.com/your-username/Dragons-Tail.git
cd Dragons-Tail

# 安装依赖
pip install arcade==3.3.3 pyglet pillow pymunk

# 运行游戏
python main.py
```

### 打包成可执行文件

需要安装 PyInstaller：

```bash
pip install pyinstaller
pyinstaller DragonsTail.spec --noconfirm
```

生成的 exe 位于 `dist/DragonsTail/`。

也可用 NSIS 打包安装包（需要 NSIS 3.x）：

```bash
makensis installer.nsi
```

生成 `dist/DragonsTail_Setup.exe`。

## 📁 项目结构

```
Dragons-Tail/
├── main.py                    # 入口文件
├── game.py                    # 主游戏窗口 / 游戏循环 / 渲染
├── upgrade_system_new.py      # 升级系统（生成/池管理/稀有度）
│
├── entities/
│   ├── enemy.py               # 所有敌人和 Boss 类定义
│   ├── enemy_draw.py          # 敌人特效渲染（护盾 / 治疗 / 激光等）
│   ├── new_player.py          # 玩家类（属性/经验/武器/强化）
│   ├── player.py              # 旧版玩家（兼容）
│   ├── dialogue.py            # 对话系统（剧情 / Boss 战前/后）
│   ├── bullet.py              # 子弹系统
│   ├── exp_orb.py             # 经验球
│   ├── upgrade.py             # 旧版升级（兼容）
│   └── new_upgrade_system.py  # 旧版升级（兼容）
│
├── managers/
│   ├── spawner.py                 # 刷怪管理（关卡分配/波次/Boss召唤）
│   ├── texture_manager.py         # 纹理缓存管理
│   ├── audio_manager.py           # BGM 管理（按场景自动切换）
│   ├── backpack_manager.py        # 武器背包管理
│   ├── ui_manager.py              # HUD 管理
│   ├── cheat_panel.py             # 调试作弊面板
│   ├── new_upgrade_ui.py          # 升级 UI 面板
│   ├── new_upgrade_system.py      # 升级系统（管理器层）
│   ├── intro_cg.py                # 开场 CG
│   ├── weapon_definitions.py      # 武器参数定义
│   └── weapon_implementations.py  # 武器射击逻辑实现
│
├── utils/
│   ├── config.py              # 全局配置常量 / get_asset_path()
│   ├── enums.py               # 枚举（武器/强化/稀有度/状态）
│   └── weapon_definitions.py  # 武器定义（兼容层）
│
├── assets/
│   ├── enemies/               # 敌人/Boss 贴图 (24 个 .png)
│   ├── intro/                 # 开场 CG 图片
│   ├── maps/                  # 地图背景贴图
│   ├── wuqi/                  # 武器特效贴图
│   └── music/                 # BGM (.mp3)
│
├── DragonsTail.spec           # PyInstaller 打包配置
├── installer.nsi              # NSIS 安装包脚本
└── README.md                  # 本文件
```

## ⚙️ 配置

核心参数在 `utils/config.py` 中调整：

- 窗口尺寸、玩家属性、敌人属性
- 经验曲线、升级冷却
- 武器射程、弹幕参数
- 颜色方案

敌人出现规则在 `managers/spawner.py` 的 `_build_enemy_pool()` 中配置。

## 🛠️ 技术栈

- **引擎**: [Arcade](https://api.arcade.academy/) 3.3.3 (OpenGL 3.3+)
- **音效**: pyglet + arcade.sound
- **物理**: pymunk (未深度使用，预留)
- **打包**: PyInstaller 6.x + NSIS 3.x

## 📜 开源协议

MIT License

## 🙏 致谢

- Arcade 项目组提供优雅的 Python 游戏框架
- 所有贡献者和测试者

---

> **Dragon's Tail** — 龙之尾，传说中龙被打倒后会留下最危险的部位，现在你站在了它面前。
