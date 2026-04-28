# -*- coding: utf-8 -*-
"""
游戏配置和常量定义
"""

import os
import pygame

# 游戏版本
GAME_TITLE = "地牢冒险"
GAME_VERSION = "1.0"

# 路径配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
TILES_DIR = os.path.join(ASSETS_DIR, "tiles")
SPRITES_DIR = os.path.join(ASSETS_DIR, "sprites")
ITEMS_DIR = os.path.join(ASSETS_DIR, "items")
UI_DIR = os.path.join(ASSETS_DIR, "ui")

# 屏幕配置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 地牢配置
TILE_SIZE = 32
MAP_WIDTH = 25
MAP_HEIGHT = 19
ROOM_MIN_SIZE = 4
ROOM_MAX_SIZE = 8
MAX_ROOMS = 10
MAX_ITEMS_PER_ROOM = 2
MAX_MONSTERS_PER_ROOM = 3

# 颜色定义 (R, G, B)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
RED = (255, 0, 0)
DARK_RED = (128, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 128, 0)
BLUE = (0, 0, 255)
DARK_BLUE = (0, 0, 128)
YELLOW = (255, 255, 0)
GOLD = (255, 215, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
PINK = (255, 192, 203)

# UI颜色
UI_BG_COLOR = (30, 30, 40)
UI_BORDER_COLOR = (100, 100, 120)
UI_TEXT_COLOR = WHITE
UI_HIGHLIGHT_COLOR = (100, 150, 255)
UI_DISABLED_COLOR = (80, 80, 100)

# 健康条颜色
HEALTH_BAR_FULL = (255, 60, 60)
HEALTH_BAR_EMPTY = (80, 40, 40)
HEALTH_BAR_BORDER = (150, 80, 80)
MANA_BAR_FULL = (60, 150, 255)
MANA_BAR_EMPTY = (40, 60, 80)
MANA_BAR_BORDER = (80, 120, 160)
EXP_BAR_FULL = (100, 220, 100)
EXP_BAR_EMPTY = (40, 80, 40)
EXP_BAR_BORDER = (80, 140, 80)

# 字体配置
FONT_SMALL = 16
FONT_NORMAL = 20
FONT_LARGE = 28
FONT_HUGE = 48

# 玩家默认属性
PLAYER_MAX_HP = 100
PLAYER_MAX_MP = 50
PLAYER_BASE_ATK = 10
PLAYER_BASE_DEF = 5
PLAYER_BASE_SPEED = 5
PLAYER_STARTING_GOLD = 0
PLAYER_STARTING_XP = 0
PLAYER_STARTING_LEVEL = 1
PLAYER_XP_TO_NEXT_LEVEL = 100

# 战斗配置
MAX_TURNS_PER_BATTLE = 50
CRITICAL_HIT_CHANCE = 0.1  # 10% 暴击几率
CRITICAL_HIT_MULTIPLIER = 2.0
DODGE_CHANCE_BASE = 0.05  # 5% 基础闪避几率

# 怪物属性模板
MONSTER_TEMPLATES = {
    "slime": {
        "name": "史莱姆",
        "hp": 20,
        "mp": 0,
        "atk": 3,
        "def": 1,
        "speed": 2,
        "xp": 15,
        "gold": (5, 10),
        "sprite": "slime.png",
        "ai_type": "basic",
        "description": "一只黏糊糊的史莱姆"
    },
    "bat": {
        "name": "蝙蝠",
        "hp": 15,
        "mp": 0,
        "atk": 4,
        "def": 1,
        "speed": 6,
        "xp": 12,
        "gold": (3, 8),
        "sprite": "bat.png",
        "ai_type": "aggressive",
        "description": "一只会飞的蝙蝠，动作敏捷"
    },
    "goblin": {
        "name": "哥布林",
        "hp": 30,
        "mp": 0,
        "atk": 6,
        "def": 2,
        "speed": 4,
        "xp": 25,
        "gold": (10, 20),
        "sprite": "goblin.png",
        "ai_type": "basic",
        "description": "一只绿皮哥布林，喜欢收集金币"
    },
    "skeleton": {
        "name": "骷髅战士",
        "hp": 40,
        "mp": 0,
        "atk": 8,
        "def": 4,
        "speed": 3,
        "xp": 35,
        "gold": (15, 30),
        "sprite": "skeleton.png",
        "ai_type": "aggressive",
        "description": "一具复活的骷髅，挥舞着骨刀"
    }
}

# 道具模板
ITEM_TEMPLATES = {
    "health_potion": {
        "name": "生命药水",
        "type": "consumable",
        "subtype": "potion",
        "description": "恢复30点生命值",
        "value": 20,
        "sprite": "health_potion.png",
        "effects": {
            "heal_hp": 30
        },
        "stackable": True,
        "max_stack": 10
    },
    "mana_potion": {
        "name": "魔力药水",
        "type": "consumable",
        "subtype": "potion",
        "description": "恢复20点魔力值",
        "value": 25,
        "sprite": "mana_potion.png",
        "effects": {
            "heal_mp": 20
        },
        "stackable": True,
        "max_stack": 10
    },
    "key": {
        "name": "钥匙",
        "type": "key",
        "description": "可以打开锁住的门",
        "value": 5,
        "sprite": "key.png",
        "effects": {},
        "stackable": True,
        "max_stack": 99
    }
}

# 宝箱掉落配置
CHEST_DROP_RATES = {
    "health_potion": 0.4,
    "mana_potion": 0.3,
    "key": 0.2,
    "gold": 0.8
}

# 地牢瓷砖类型
TILE_TYPES = {
    "floor": 0,
    "wall": 1,
    "stairs_down": 2,
    "stairs_up": 3,
    "door": 4,
    "door_open": 5,
    "door_locked": 6
}

# 游戏状态
GAME_STATES = {
    "MENU": "menu",
    "PLAYING": "playing",
    "BATTLE": "battle",
    "INVENTORY": "inventory",
    "GAME_OVER": "game_over",
    "VICTORY": "victory",
    "PAUSED": "paused"
}

# 消息系统配置
MAX_MESSAGES = 50
MESSAGE_DISPLAY_TIME = 3000  # 毫秒

# 方向定义
DIRECTIONS = {
    "UP": (0, -1),
    "DOWN": (0, 1),
    "LEFT": (-1, 0),
    "RIGHT": (1, 0),
    "UP_LEFT": (-1, -1),
    "UP_RIGHT": (1, -1),
    "DOWN_LEFT": (-1, 1),
    "DOWN_RIGHT": (1, 1)
}

# 资源缓存
_loaded_images = {}
_loaded_fonts = {}


def get_image(path, size=None):
    """
    获取加载的图像（带缓存）
    """
    global _loaded_images
    
    if path not in _loaded_images:
        try:
            image = pygame.image.load(path).convert_alpha()
            _loaded_images[path] = image
        except pygame.error as e:
            print(f"无法加载图像: {path} - {e}")
            # 创建一个占位图像
            placeholder = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            placeholder.fill((255, 0, 255, 128))
            _loaded_images[path] = placeholder
    
    image = _loaded_images[path]
    
    if size:
        # 调整大小
        cache_key = f"{path}_resized_{size[0]}x{size[1]}"
        if cache_key not in _loaded_images:
            _loaded_images[cache_key] = pygame.transform.scale(image, size)
        return _loaded_images[cache_key]
    
    return image


def get_font(size):
    """
    获取字体（带缓存）
    """
    global _loaded_fonts
    
    if size not in _loaded_fonts:
        try:
            # 尝试使用系统中文字体
            font = pygame.font.SysFont("simhei", size)
            # 测试是否能渲染中文
            test_surface = font.render("测试", True, WHITE)
            if test_surface.get_width() < 10:
                # 无法渲染中文，使用默认字体
                font = pygame.font.Font(None, size)
        except:
            font = pygame.font.Font(None, size)
        _loaded_fonts[size] = font
    
    return _loaded_fonts[size]


def clear_cache():
    """
    清除资源缓存
    """
    global _loaded_images, _loaded_fonts
    _loaded_images.clear()
    _loaded_fonts.clear()
