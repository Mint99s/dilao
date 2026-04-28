# -*- coding: utf-8 -*-
"""
地牢冒险游戏
主入口文件
"""

import sys
import os

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

os.environ['PYTHONIOENCODING'] = 'utf-8'

if __name__ == "__main__":
    print("=" * 50)
    print("地牢冒险游戏")
    print("=" * 50)
    print()
    
    try:
        import pygame
        print("Pygame 已安装 ✓")
    except ImportError:
        print("错误: 未安装 Pygame！")
        print("请运行: pip install pygame")
        sys.exit(1)
    
    try:
        from PIL import Image
        print("Pillow 已安装 ✓")
    except ImportError:
        print("警告: 未安装 Pillow")
        print("如果需要重新生成素材，请运行: pip install Pillow")
    
    print()
    print("检查游戏素材...")
    
    assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
    if os.path.exists(assets_dir):
        print("素材目录已存在 ✓")
    else:
        print("素材目录不存在，尝试生成...")
        try:
            from generate_assets import main as generate_assets
            generate_assets()
            print("素材生成成功 ✓")
        except Exception as e:
            print(f"素材生成失败: {e}")
            sys.exit(1)
    
    print()
    print("启动游戏...")
    print("=" * 50)
    print()
    
    from game.game import DungeonGame
    
    game = DungeonGame()
    game.run()
