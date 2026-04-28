# -*- coding: utf-8 -*-
"""
地牢地图类
管理地牢的地图数据和操作
"""

from typing import List, Tuple, Optional, Dict, Any, Set
import random
import os

from game.dungeon.room import Room
from game.config import (
    TILE_SIZE,
    MAP_WIDTH,
    MAP_HEIGHT,
    ROOM_MIN_SIZE,
    ROOM_MAX_SIZE,
    MAX_ROOMS,
    MAX_ITEMS_PER_ROOM,
    MAX_MONSTERS_PER_ROOM,
    TILE_TYPES,
    TILES_DIR,
    get_image
)


class GameMap:
    """
    游戏地图类
    """
    
    def __init__(self, width: int = MAP_WIDTH, height: int = MAP_HEIGHT, floor: int = 1):
        """
        初始化游戏地图
        
        Args:
            width: 地图宽度（格子数）
            height: 地图高度（格子数）
            floor: 楼层号
        """
        self.width = width
        self.height = height
        self.floor = floor
        
        self.tiles: List[List[int]] = []
        self.explored: List[List[bool]] = []
        self.visible: List[List[bool]] = []
        
        self.rooms: List[Room] = []
        self.corridors: List[List[Tuple[int, int]]] = []
        
        self.player_start_pos: Tuple[int, int] = (0, 0)
        self.stairs_down_pos: Optional[Tuple[int, int]] = None
        self.stairs_up_pos: Optional[Tuple[int, int]] = None
        
        self._initialize_tiles()
        
        self.tile_sprites: Dict[str, Any] = {}
        self._load_tile_sprites()
    
    def _initialize_tiles(self) -> None:
        """
        初始化地图数据
        """
        self.tiles = []
        for y in range(self.height):
            self.tiles.append([TILE_TYPES["wall"]] * self.width)
        
        self.explored = [[False for _ in range(self.width)] for _ in range(self.height)]
        self.visible = [[False for _ in range(self.width)] for _ in range(self.height)]
    
    def _load_tile_sprites(self) -> None:
        """
        加载地砖精灵
        """
        tile_files = {
            "floor": "floor.png",
            "wall": "wall.png",
            "stairs_down": "stairs_down.png",
            "stairs_up": "stairs_up.png",
            "door": "door.png",
            "door_open": "door_open.png",
            "door_locked": "door_locked.png"
        }
        
        for name, filename in tile_files.items():
            path = os.path.join(TILES_DIR, filename)
            if os.path.exists(path):
                self.tile_sprites[name] = get_image(path)
            else:
                print(f"警告: 无法找到地砖图像 {path}")
    
    def is_within_bounds(self, x: int, y: int) -> bool:
        """
        检查坐标是否在地图范围内
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            是否在范围内
        """
        return 0 <= x < self.width and 0 <= y < self.height
    
    def is_walkable(self, x: int, y: int) -> bool:
        """
        检查格子是否可以行走
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            是否可以行走
        """
        if not self.is_within_bounds(x, y):
            return False
        
        tile = self.tiles[y][x]
        
        walkable_types = [
            TILE_TYPES["floor"],
            TILE_TYPES["stairs_down"],
            TILE_TYPES["stairs_up"],
            TILE_TYPES["door_open"]
        ]
        
        return tile in walkable_types
    
    def is_blocked(self, x: int, y: int, entities: List[Any] = None) -> bool:
        """
        检查格子是否被阻挡
        
        Args:
            x: X坐标
            y: Y坐标
            entities: 实体列表
            
        Returns:
            是否被阻挡
        """
        if not self.is_walkable(x, y):
            return True
        
        if entities:
            for entity in entities:
                if entity.is_alive and entity.x == x and entity.y == y:
                    return True
        
        return False
    
    def get_tile(self, x: int, y: int) -> int:
        """
        获取指定位置的地砖类型
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            地砖类型ID
        """
        if self.is_within_bounds(x, y):
            return self.tiles[y][x]
        return TILE_TYPES["wall"]
    
    def set_tile(self, x: int, y: int, tile_type: int) -> None:
        """
        设置指定位置的地砖类型
        
        Args:
            x: X坐标
            y: Y坐标
            tile_type: 地砖类型ID
        """
        if self.is_within_bounds(x, y):
            self.tiles[y][x] = tile_type
    
    def create_room(self, room: Room) -> None:
        """
        在地图上创建房间（设置地板）
        
        Args:
            room: 房间对象
        """
        for x in range(room.x1, room.x2):
            for y in range(room.y1, room.y2):
                if self.is_within_bounds(x, y):
                    self.tiles[y][x] = TILE_TYPES["floor"]
    
    def create_h_tunnel(self, x1: int, x2: int, y: int) -> None:
        """
        创建水平走廊
        
        Args:
            x1: 起始X
            x2: 结束X
            y: Y坐标
        """
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if self.is_within_bounds(x, y):
                self.tiles[y][x] = TILE_TYPES["floor"]
        
        corridor = []
        for x in range(min(x1, x2), max(x1, x2) + 1):
            corridor.append((x, y))
        self.corridors.append(corridor)
    
    def create_v_tunnel(self, y1: int, y2: int, x: int) -> None:
        """
        创建垂直走廊
        
        Args:
            y1: 起始Y
            y2: 结束Y
            x: X坐标
        """
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if self.is_within_bounds(x, y):
                self.tiles[y][x] = TILE_TYPES["floor"]
        
        corridor = []
        for y in range(min(y1, y2), max(y1, y2) + 1):
            corridor.append((x, y))
        self.corridors.append(corridor)
    
    def connect_rooms(self, room1: Room, room2: Room) -> None:
        """
        连接两个房间
        
        Args:
            room1: 第一个房间
            room2: 第二个房间
        """
        x1, y1 = room1.center
        x2, y2 = room2.center
        
        if random.randint(0, 1) == 1:
            self.create_h_tunnel(x1, x2, y1)
            self.create_v_tunnel(y1, y2, x2)
        else:
            self.create_v_tunnel(y1, y2, x1)
            self.create_h_tunnel(x1, x2, y2)
    
    def place_stairs(self) -> None:
        """
        放置楼梯
        """
        if len(self.rooms) < 2:
            return
        
        start_room = self.rooms[0]
        end_room = self.rooms[-1]
        
        self.player_start_pos = start_room.get_random_point(margin=2)
        
        self.stairs_down_pos = end_room.get_random_point(margin=2)
        
        self.tiles[self.stairs_down_pos[1]][self.stairs_down_pos[0]] = TILE_TYPES["stairs_down"]
        
        if self.floor > 1:
            stairs_up_room = random.choice(self.rooms[:-1])
            self.stairs_up_pos = stairs_up_room.get_random_point(margin=2)
            self.tiles[self.stairs_up_pos[1]][self.stairs_up_pos[0]] = TILE_TYPES["stairs_up"]
    
    def get_room_at(self, x: int, y: int) -> Optional[Room]:
        """
        获取指定位置所在的房间
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            Room对象或None
        """
        for room in self.rooms:
            if room.contains(x, y):
                return room
        return None
    
    def get_random_empty_spot(
        self,
        room: Optional[Room] = None,
        entities: List[Any] = None,
        margin: int = 1
    ) -> Optional[Tuple[int, int]]:
        """
        获取随机空位置
        
        Args:
            room: 限制在指定房间内
            entities: 排除实体位置
            margin: 边界留白
            
        Returns:
            (X, Y)坐标或None
        """
        if room:
            points = room.get_inner_points()
        else:
            points = []
            for room in self.rooms:
                points.extend(room.get_inner_points())
        
        if entities:
            occupied = set((e.x, e.y) for e in entities if e.is_alive)
            points = [p for p in points if p not in occupied]
        
        if not points:
            return None
        
        return random.choice(points)
    
    def compute_fov(
        self,
        player_x: int,
        player_y: int,
        view_radius: int = 8
    ) -> None:
        """
        计算视野（视场）
        
        Args:
            player_x: 玩家X坐标
            player_y: 玩家Y坐标
            view_radius: 视野半径
        """
        for y in range(self.height):
            for x in range(self.width):
                self.visible[y][x] = False
        
        self.visible[player_y][player_x] = True
        self.explored[player_y][player_x] = True
        
        import math
        
        for angle in range(0, 360, 1):
            rad = math.radians(angle)
            
            for distance in range(1, view_radius):
                x = int(player_x + math.cos(rad) * distance)
                y = int(player_y + math.sin(rad) * distance)
                
                if not self.is_within_bounds(x, y):
                    break
                
                self.visible[y][x] = True
                self.explored[y][x] = True
                
                if not self.is_walkable(x, y):
                    break
    
    def is_visible(self, x: int, y: int) -> bool:
        """
        检查位置是否在视野内
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            是否可见
        """
        if self.is_within_bounds(x, y):
            return self.visible[y][x]
        return False
    
    def is_explored(self, x: int, y: int) -> bool:
        """
        检查位置是否已探索
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            是否已探索
        """
        if self.is_within_bounds(x, y):
            return self.explored[y][x]
        return False
    
    def draw_tile(
        self,
        surface,
        x: int,
        y: int,
        offset_x: int = 0,
        offset_y: int = 0
    ) -> None:
        """
        绘制单个地砖
        
        Args:
            surface: 绘制表面
            x: 地图X坐标
            y: 地图Y坐标
            offset_x: 相机X偏移
            offset_y: 相机Y偏移
        """
        import pygame
        
        if not self.is_within_bounds(x, y):
            return
        
        if not self.explored[y][x]:
            return
        
        px = x * TILE_SIZE - offset_x
        py = y * TILE_SIZE - offset_y
        
        screen_rect = surface.get_rect()
        if px + TILE_SIZE < 0 or px > screen_rect.width:
            return
        if py + TILE_SIZE < 0 or py > screen_rect.height:
            return
        
        tile_type = self.tiles[y][x]
        
        tile_name = None
        for name, tid in TILE_TYPES.items():
            if tid == tile_type:
                tile_name = name
                break
        
        if tile_name and tile_name in self.tile_sprites:
            sprite = self.tile_sprites[tile_name]
            
            if not self.visible[y][x]:
                dark_sprite = sprite.copy()
                dark_surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                dark_surface.fill((0, 0, 0, 128))
                dark_sprite.blit(dark_surface, (0, 0))
                surface.blit(dark_sprite, (px, py))
            else:
                surface.blit(sprite, (px, py))
        else:
            color = (40, 40, 50) if tile_type == TILE_TYPES["floor"] else (80, 60, 40)
            if not self.visible[y][x]:
                color = (color[0] // 2, color[1] // 2, color[2] // 2)
            rect = pygame.Rect(px, py, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(surface, color, rect)
    
    def draw(
        self,
        surface,
        offset_x: int = 0,
        offset_y: int = 0
    ) -> None:
        """
        绘制整个地图
        
        Args:
            surface: 绘制表面
            offset_x: 相机X偏移
            offset_y: 相机Y偏移
        """
        screen_width = surface.get_width()
        screen_height = surface.get_height()
        
        start_x = max(0, offset_x // TILE_SIZE - 1)
        start_y = max(0, offset_y // TILE_SIZE - 1)
        end_x = min(self.width, (offset_x + screen_width) // TILE_SIZE + 2)
        end_y = min(self.height, (offset_y + screen_height) // TILE_SIZE + 2)
        
        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                self.draw_tile(surface, x, y, offset_x, offset_y)
    
    def __str__(self) -> str:
        return f"GameMap({self.width}x{self.height}, Floor {self.floor}, {len(self.rooms)} rooms)"
