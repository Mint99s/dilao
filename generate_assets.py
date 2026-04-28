# -*- coding: utf-8 -*-
"""
游戏素材生成脚本
使用Pillow库生成PNG格式的游戏素材
"""

from PIL import Image, ImageDraw, ImageFont
import os

# 素材尺寸（像素）
TILE_SIZE = 32
SPRITE_SIZE = 32
ITEM_SIZE = 24

# 颜色定义
COLORS = {
    # 地砖颜色
    'floor_dark': (40, 40, 50),
    'floor_light': (60, 60, 75),
    'wall_dark': (80, 60, 40),
    'wall_light': (120, 90, 60),
    'wall_highlight': (150, 120, 90),
    
    # 角色颜色
    'player_body': (100, 150, 255),
    'player_hair': (139, 69, 19),
    'player_skin': (255, 220, 180),
    
    # 怪物颜色
    'slime_green': (80, 200, 100),
    'slime_dark': (50, 150, 70),
    'skeleton_white': (240, 240, 220),
    'skeleton_dark': (180, 180, 160),
    'bat_purple': (120, 80, 150),
    'bat_dark': (80, 50, 120),
    'goblin_green': (100, 180, 80),
    'goblin_dark': (70, 140, 50),
    
    # 道具颜色
    'potion_red': (255, 80, 80),
    'potion_blue': (80, 150, 255),
    'gold': (255, 215, 0),
    'gold_dark': (200, 160, 0),
    'key_silver': (192, 192, 192),
    'key_dark': (150, 150, 150),
    
    # 宝箱颜色
    'chest_brown': (139, 90, 43),
    'chest_dark': (100, 60, 30),
    'chest_gold': (255, 200, 50),
    
    # 楼梯颜色
    'stairs_down': (100, 100, 120),
    'stairs_up': (150, 150, 170),
    
    # UI颜色
    'health_full': (255, 60, 60),
    'health_empty': (80, 40, 40),
    'mana_full': (60, 150, 255),
    'mana_empty': (40, 60, 80),
}


def draw_floor_tile(size=TILE_SIZE):
    """生成地板地砖"""
    img = Image.new('RGBA', (size, size), COLORS['floor_dark'])
    draw = ImageDraw.Draw(img)
    
    # 绘制地板纹理
    for i in range(0, size, 8):
        for j in range(0, size, 8):
            if (i + j) % 16 == 0:
                color = COLORS['floor_light']
            else:
                color = COLORS['floor_dark']
            draw.rectangle([i, j, i + 7, j + 7], fill=color)
    
    # 随机添加一些地砖纹理
    for _ in range(3):
        x = 4 + (8 * (int.from_bytes(os.urandom(1), 'big') % 3))
        y = 4 + (8 * (int.from_bytes(os.urandom(1), 'big') % 3))
        draw.point([x, y], fill=(70, 70, 85))
    
    return img


def draw_wall_tile(size=TILE_SIZE):
    """生成墙壁地砖"""
    img = Image.new('RGBA', (size, size), COLORS['wall_dark'])
    draw = ImageDraw.Draw(img)
    
    # 绘制砖块纹理
    brick_h = size // 2
    brick_w = size // 2
    
    # 第一行砖块
    draw.rectangle([0, 0, brick_w - 1, brick_h - 3], fill=COLORS['wall_light'], outline=COLORS['wall_dark'])
    draw.rectangle([brick_w, 0, size - 1, brick_h - 3], fill=COLORS['wall_light'], outline=COLORS['wall_dark'])
    
    # 第二行砖块（错开）
    draw.rectangle([brick_w // 2, brick_h, size - 1, size - 3], fill=COLORS['wall_light'], outline=COLORS['wall_dark'])
    draw.rectangle([0, brick_h, brick_w // 2 - 1, size - 3], fill=COLORS['wall_light'], outline=COLORS['wall_dark'])
    
    # 添加高光
    draw.rectangle([1, 1, brick_w - 2, 2], fill=COLORS['wall_highlight'])
    draw.rectangle([brick_w + 1, 1, size - 2, 2], fill=COLORS['wall_highlight'])
    
    return img


def draw_player(size=SPRITE_SIZE):
    """生成玩家角色"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 身体
    draw.ellipse([center - 8, center - 2, center + 8, center + 10], 
                 fill=COLORS['player_body'], outline=(60, 100, 200))
    
    # 头部
    draw.ellipse([center - 6, center - 12, center + 6, center - 2], 
                 fill=COLORS['player_skin'], outline=(200, 160, 130))
    
    # 头发
    draw.ellipse([center - 7, center - 14, center + 7, center - 8], 
                 fill=COLORS['player_hair'])
    
    # 眼睛
    draw.point([center - 3, center - 7], fill=(0, 0, 0))
    draw.point([center + 3, center - 7], fill=(0, 0, 0))
    draw.point([center - 2, center - 8], fill=(255, 255, 255))
    draw.point([center + 4, center - 8], fill=(255, 255, 255))
    
    # 腿部
    draw.rectangle([center - 6, center + 8, center - 2, center + 14], 
                   fill=COLORS['player_body'], outline=(60, 100, 200))
    draw.rectangle([center + 2, center + 8, center + 6, center + 14], 
                   fill=COLORS['player_body'], outline=(60, 100, 200))
    
    return img


def draw_slime(size=SPRITE_SIZE):
    """生成史莱姆怪物"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 主体（椭圆）
    draw.ellipse([center - 10, center - 6, center + 10, center + 8], 
                 fill=COLORS['slime_green'], outline=COLORS['slime_dark'])
    
    # 顶部高光
    draw.ellipse([center - 8, center - 10, center + 8, center - 2], 
                 fill=COLORS['slime_green'], outline=COLORS['slime_dark'])
    
    # 高光效果
    draw.ellipse([center - 6, center - 8, center - 2, center - 4], 
                 fill=(150, 255, 170))
    
    # 眼睛
    draw.ellipse([center - 5, center - 2, center - 1, center + 2], 
                 fill=(255, 255, 255))
    draw.ellipse([center + 1, center - 2, center + 5, center + 2], 
                 fill=(255, 255, 255))
    draw.point([center - 3, center], fill=(0, 0, 0))
    draw.point([center + 3, center], fill=(0, 0, 0))
    
    return img


def draw_skeleton(size=SPRITE_SIZE):
    """生成骷髅怪物"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 头骨
    draw.ellipse([center - 7, center - 12, center + 7, center - 2], 
                 fill=COLORS['skeleton_white'], outline=COLORS['skeleton_dark'])
    
    # 眼窝
    draw.ellipse([center - 6, center - 10, center - 2, center - 5], 
                 fill=(50, 50, 50))
    draw.ellipse([center + 2, center - 10, center + 6, center - 5], 
                 fill=(50, 50, 50))
    
    # 眼睛光点
    draw.point([center - 4, center - 8], fill=(255, 50, 50))
    draw.point([center + 4, center - 8], fill=(255, 50, 50))
    
    # 鼻子
    draw.polygon([(center, center - 4), (center - 2, center - 2), (center + 2, center - 2)], 
                 fill=(50, 50, 50))
    
    # 身体（肋骨）
    draw.rectangle([center - 6, center - 1, center + 6, center + 8], 
                   fill=COLORS['skeleton_white'], outline=COLORS['skeleton_dark'])
    
    # 肋骨纹理
    for i in range(3):
        y = center + 1 + i * 3
        draw.line([center - 5, y, center + 5, y], fill=COLORS['skeleton_dark'])
    
    # 腿部
    draw.rectangle([center - 5, center + 8, center - 1, center + 14], 
                   fill=COLORS['skeleton_white'], outline=COLORS['skeleton_dark'])
    draw.rectangle([center + 1, center + 8, center + 5, center + 14], 
                   fill=COLORS['skeleton_white'], outline=COLORS['skeleton_dark'])
    
    return img


def draw_bat(size=SPRITE_SIZE):
    """生成蝙蝠怪物"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 身体
    draw.ellipse([center - 4, center - 4, center + 4, center + 4], 
                 fill=COLORS['bat_purple'], outline=COLORS['bat_dark'])
    
    # 左翅膀
    draw.polygon([(center - 5, center - 2), (center - 14, center - 8), 
                   (center - 12, center + 4), (center - 5, center + 2)], 
                 fill=COLORS['bat_purple'], outline=COLORS['bat_dark'])
    
    # 右翅膀
    draw.polygon([(center + 5, center - 2), (center + 14, center - 8), 
                   (center + 12, center + 4), (center + 5, center + 2)], 
                 fill=COLORS['bat_purple'], outline=COLORS['bat_dark'])
    
    # 耳朵
    draw.polygon([(center - 3, center - 4), (center - 5, center - 10), (center - 1, center - 6)], 
                 fill=COLORS['bat_purple'], outline=COLORS['bat_dark'])
    draw.polygon([(center + 3, center - 4), (center + 5, center - 10), (center + 1, center - 6)], 
                 fill=COLORS['bat_purple'], outline=COLORS['bat_dark'])
    
    # 眼睛
    draw.point([center - 2, center - 2], fill=(255, 200, 50))
    draw.point([center + 2, center - 2], fill=(255, 200, 50))
    
    return img


def draw_goblin(size=SPRITE_SIZE):
    """生成哥布林怪物"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 身体
    draw.ellipse([center - 7, center, center + 7, center + 10], 
                 fill=COLORS['goblin_green'], outline=COLORS['goblin_dark'])
    
    # 头部
    draw.ellipse([center - 6, center - 10, center + 6, center], 
                 fill=COLORS['goblin_green'], outline=COLORS['goblin_dark'])
    
    # 耳朵
    draw.polygon([(center - 6, center - 6), (center - 12, center - 12), (center - 8, center - 2)], 
                 fill=COLORS['goblin_green'], outline=COLORS['goblin_dark'])
    draw.polygon([(center + 6, center - 6), (center + 12, center - 12), (center + 8, center - 2)], 
                 fill=COLORS['goblin_green'], outline=COLORS['goblin_dark'])
    
    # 眼睛
    draw.ellipse([center - 5, center - 7, center - 1, center - 3], 
                 fill=(255, 255, 150))
    draw.ellipse([center + 1, center - 7, center + 5, center - 3], 
                 fill=(255, 255, 150))
    draw.point([center - 3, center - 5], fill=(0, 0, 0))
    draw.point([center + 3, center - 5], fill=(0, 0, 0))
    
    # 嘴
    draw.line([center - 3, center - 1, center + 3, center - 1], fill=(150, 50, 50))
    
    return img


def draw_health_potion(size=ITEM_SIZE):
    """生成生命药水"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 瓶身
    draw.rectangle([center - 4, center - 6, center + 4, center + 8], 
                   fill=(200, 200, 220), outline=(150, 150, 170))
    
    # 药水
    draw.rectangle([center - 3, center, center + 3, center + 7], 
                   fill=COLORS['potion_red'])
    
    # 瓶口
    draw.rectangle([center - 3, center - 8, center + 3, center - 5], 
                   fill=(139, 90, 43), outline=(100, 60, 30))
    
    # 高光
    draw.rectangle([center - 2, center - 5, center - 1, center + 2], 
                   fill=(255, 255, 255, 100))
    
    return img


def draw_mana_potion(size=ITEM_SIZE):
    """生成魔力药水"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 瓶身
    draw.rectangle([center - 4, center - 6, center + 4, center + 8], 
                   fill=(200, 200, 220), outline=(150, 150, 170))
    
    # 药水
    draw.rectangle([center - 3, center, center + 3, center + 7], 
                   fill=COLORS['potion_blue'])
    
    # 瓶口
    draw.rectangle([center - 3, center - 8, center + 3, center - 5], 
                   fill=(139, 90, 43), outline=(100, 60, 30))
    
    # 高光
    draw.rectangle([center - 2, center - 5, center - 1, center + 2], 
                   fill=(255, 255, 255, 100))
    
    return img


def draw_gold_coin(size=ITEM_SIZE):
    """生成金币"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 金币主体
    draw.ellipse([center - 8, center - 8, center + 8, center + 8], 
                 fill=COLORS['gold'], outline=COLORS['gold_dark'])
    
    # 内部圆形
    draw.ellipse([center - 6, center - 6, center + 6, center + 6], 
                 fill=COLORS['gold'], outline=COLORS['gold_dark'])
    
    # 高光
    draw.ellipse([center - 5, center - 5, center - 2, center - 2], 
                 fill=(255, 240, 150))
    
    # $符号
    draw.line([center, center - 4, center, center + 4], fill=COLORS['gold_dark'], width=2)
    draw.arc([center - 3, center - 4, center + 3, center - 1], 180, 360, fill=COLORS['gold_dark'], width=2)
    draw.arc([center - 3, center + 1, center + 3, center + 4], 0, 180, fill=COLORS['gold_dark'], width=2)
    
    return img


def draw_key(size=ITEM_SIZE):
    """生成钥匙"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 钥匙环
    draw.ellipse([center - 6, center - 8, center + 2, center], 
                 fill=COLORS['key_silver'], outline=COLORS['key_dark'])
    draw.ellipse([center - 4, center - 6, center, center - 2], 
                 fill=(0, 0, 0, 0))
    
    # 钥匙杆
    draw.rectangle([center - 1, center - 2, center + 1, center + 8], 
                   fill=COLORS['key_silver'], outline=COLORS['key_dark'])
    
    # 钥匙齿
    draw.rectangle([center + 1, center + 4, center + 4, center + 6], 
                   fill=COLORS['key_silver'], outline=COLORS['key_dark'])
    draw.rectangle([center + 1, center + 7, center + 3, center + 9], 
                   fill=COLORS['key_silver'], outline=COLORS['key_dark'])
    
    return img


def draw_closed_chest(size=SPRITE_SIZE):
    """生成关闭的宝箱"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 宝箱底部
    draw.rectangle([center - 12, center - 2, center + 12, center + 10], 
                   fill=COLORS['chest_brown'], outline=COLORS['chest_dark'])
    
    # 宝箱顶部（盖子）
    draw.rectangle([center - 12, center - 8, center + 12, center], 
                   fill=COLORS['chest_brown'], outline=COLORS['chest_dark'])
    
    # 顶部弧度
    draw.ellipse([center - 12, center - 10, center + 12, center - 4], 
                 fill=COLORS['chest_brown'], outline=COLORS['chest_dark'])
    
    # 金属条
    draw.rectangle([center - 12, center - 1, center + 12, center + 1], 
                   fill=COLORS['chest_gold'])
    
    # 锁
    draw.rectangle([center - 3, center - 3, center + 3, center + 3], 
                   fill=COLORS['chest_gold'], outline=(200, 150, 0))
    draw.ellipse([center - 1, center - 1, center + 1, center + 1], 
                 fill=(50, 50, 50))
    
    # 高光
    draw.rectangle([center - 10, center - 9, center - 8, center - 5], 
                   fill=(160, 110, 63))
    
    return img


def draw_open_chest(size=SPRITE_SIZE):
    """生成打开的宝箱"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 宝箱底部
    draw.rectangle([center - 12, center - 2, center + 12, center + 10], 
                   fill=COLORS['chest_brown'], outline=COLORS['chest_dark'])
    
    # 内部（深色）
    draw.rectangle([center - 10, center, center + 10, center + 8], 
                   fill=(50, 30, 20))
    
    # 打开的盖子（倾斜）
    draw.polygon([(center - 12, center - 2), (center - 14, center - 12), 
                   (center + 14, center - 12), (center + 12, center - 2)], 
                 fill=COLORS['chest_brown'], outline=COLORS['chest_dark'])
    
    # 盖子高光
    draw.line([center - 10, center - 10, center + 10, center - 10], 
              fill=(160, 110, 63))
    
    # 里面的金币光芒
    draw.ellipse([center - 4, center + 2, center + 4, center + 6], 
                 fill=COLORS['gold'])
    draw.ellipse([center - 6, center + 4, center - 2, center + 7], 
                 fill=COLORS['gold_dark'])
    draw.ellipse([center + 2, center + 4, center + 6, center + 7], 
                 fill=COLORS['gold_dark'])
    
    return img


def draw_stairs_down(size=TILE_SIZE):
    """生成向下楼梯"""
    img = Image.new('RGBA', (size, size), COLORS['floor_dark'])
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 绘制楼梯
    for i in range(4):
        y = center - 8 + i * 5
        width = 20 - i * 4
        x1 = center - width // 2
        x2 = center + width // 2
        
        color = COLORS['stairs_down'] if i % 2 == 0 else COLORS['stairs_up']
        draw.rectangle([x1, y, x2, y + 4], fill=color, outline=(70, 70, 90))
    
    # 下箭头
    draw.polygon([(center, center + 10), (center - 4, center + 4), (center + 4, center + 4)], 
                 fill=(255, 200, 100))
    
    return img


def draw_stairs_up(size=TILE_SIZE):
    """生成向上楼梯"""
    img = Image.new('RGBA', (size, size), COLORS['floor_dark'])
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 绘制楼梯（反过来）
    for i in range(4):
        y = center + 8 - i * 5
        width = 20 - i * 4
        x1 = center - width // 2
        x2 = center + width // 2
        
        color = COLORS['stairs_up'] if i % 2 == 0 else COLORS['stairs_down']
        draw.rectangle([x1, y - 4, x2, y], fill=color, outline=(70, 70, 90))
    
    # 上箭头
    draw.polygon([(center, center - 10), (center - 4, center - 4), (center + 4, center - 4)], 
                 fill=(255, 200, 100))
    
    return img


def draw_door(size=TILE_SIZE):
    """生成门"""
    img = Image.new('RGBA', (size, size), COLORS['floor_dark'])
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 门框
    draw.rectangle([center - 10, center - 14, center + 10, center + 14], 
                   fill=COLORS['wall_dark'], outline=COLORS['wall_light'])
    
    # 门
    draw.rectangle([center - 8, center - 12, center + 8, center + 12], 
                   fill=(100, 70, 40), outline=(80, 50, 20))
    
    # 门把手
    draw.ellipse([center + 4, center - 1, center + 7, center + 2], 
                 fill=COLORS['chest_gold'])
    
    return img


def draw_door_open(size=TILE_SIZE):
    """生成打开的门"""
    img = Image.new('RGBA', (size, size), COLORS['floor_dark'])
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 门框
    draw.rectangle([center - 10, center - 14, center + 10, center + 14], 
                   fill=COLORS['wall_dark'], outline=COLORS['wall_light'])
    
    # 打开的门（左侧）
    draw.rectangle([center - 10, center - 12, center - 6, center + 12], 
                   fill=(100, 70, 40), outline=(80, 50, 20))
    
    # 门洞（显示地板）
    draw.rectangle([center - 6, center - 12, center + 10, center + 12], 
                   fill=COLORS['floor_light'])
    
    return img


def draw_door_locked(size=TILE_SIZE):
    """生成锁住的门"""
    img = Image.new('RGBA', (size, size), COLORS['floor_dark'])
    draw = ImageDraw.Draw(img)
    
    center = size // 2
    
    # 门框
    draw.rectangle([center - 10, center - 14, center + 10, center + 14], 
                   fill=COLORS['wall_dark'], outline=COLORS['wall_light'])
    
    # 门
    draw.rectangle([center - 8, center - 12, center + 8, center + 12], 
                   fill=(100, 70, 40), outline=(80, 50, 20))
    
    # 锁
    draw.rectangle([center - 3, center - 1, center + 3, center + 5], 
                   fill=COLORS['chest_gold'], outline=(200, 150, 0))
    draw.ellipse([center, center + 1, center + 2, center + 3], 
                 fill=(50, 50, 50))
    
    # X标记
    draw.line([center - 4, center - 6, center + 4, center - 2], fill=(255, 50, 50), width=2)
    draw.line([center - 4, center - 2, center + 4, center - 6], fill=(255, 50, 50), width=2)
    
    return img


def main():
    """主函数：生成所有游戏素材"""
    print("=" * 50)
    print("开始生成游戏素材...")
    print("=" * 50)
    
    # 确保目录存在
    directories = [
        'assets/tiles',
        'assets/sprites',
        'assets/items',
        'assets/ui'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    # 生成地砖
    print("\n生成地砖素材...")
    tiles = {
        'floor.png': draw_floor_tile(),
        'wall.png': draw_wall_tile(),
        'stairs_down.png': draw_stairs_down(),
        'stairs_up.png': draw_stairs_up(),
        'door.png': draw_door(),
        'door_open.png': draw_door_open(),
        'door_locked.png': draw_door_locked()
    }
    
    for name, img in tiles.items():
        path = os.path.join('assets/tiles', name)
        img.save(path)
        print(f"  已保存: {path}")
    
    # 生成角色和怪物精灵
    print("\n生成角色和怪物精灵...")
    sprites = {
        'player.png': draw_player(),
        'slime.png': draw_slime(),
        'skeleton.png': draw_skeleton(),
        'bat.png': draw_bat(),
        'goblin.png': draw_goblin(),
        'chest_closed.png': draw_closed_chest(),
        'chest_open.png': draw_open_chest()
    }
    
    for name, img in sprites.items():
        path = os.path.join('assets/sprites', name)
        img.save(path)
        print(f"  已保存: {path}")
    
    # 生成道具
    print("\n生成道具素材...")
    items = {
        'health_potion.png': draw_health_potion(),
        'mana_potion.png': draw_mana_potion(),
        'gold_coin.png': draw_gold_coin(),
        'key.png': draw_key()
    }
    
    for name, img in items.items():
        path = os.path.join('assets/items', name)
        img.save(path)
        print(f"  已保存: {path}")
    
    print("\n" + "=" * 50)
    print("所有素材生成完成！")
    print("=" * 50)
    
    # 统计
    total = len(tiles) + len(sprites) + len(items)
    print(f"\n共生成 {total} 个PNG文件:")
    print(f"  - 地砖: {len(tiles)} 个")
    print(f"  - 精灵: {len(sprites)} 个")
    print(f"  - 道具: {len(items)} 个")


if __name__ == '__main__':
    main()
