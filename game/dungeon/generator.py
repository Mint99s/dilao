# -*- coding: utf-8 -*-
"""
地牢生成器
负责生成完整的地牢地图
"""

from typing import Tuple, List, Optional, Dict, Any
import random

from game.dungeon.room import Room
from game.dungeon.map import GameMap
from game.entities.monster import Monster
from game.items.item import Item, ItemStack, Chest
from game.config import (
    MAP_WIDTH,
    MAP_HEIGHT,
    ROOM_MIN_SIZE,
    ROOM_MAX_SIZE,
    MAX_ROOMS,
    MAX_ITEMS_PER_ROOM,
    MAX_MONSTERS_PER_ROOM,
    TILE_TYPES
)


class DungeonGenerator:
    """
    地牢生成器
    """
    
    def __init__(self, floor: int = 1, difficulty: str = "normal"):
        """
        初始化地牢生成器
        
        Args:
            floor: 楼层号
            difficulty: 难度
        """
        self.floor = floor
        self.difficulty = difficulty
        
        self.game_map: Optional[GameMap] = None
        self.monsters: List[Monster] = []
        self.items: List[ItemStack] = []
        self.chests: List[Chest] = []
    
    def generate(
        self,
        width: int = MAP_WIDTH,
        height: int = MAP_HEIGHT
    ) -> Tuple[GameMap, List[Monster], List[ItemStack], List[Chest]]:
        """
        生成地牢
        
        Args:
            width: 地图宽度
            height: 地图高度
            
        Returns:
            (地图, 怪物列表, 物品列表, 宝箱列表)
        """
        self.game_map = GameMap(width, height, self.floor)
        
        self._generate_rooms()
        self._place_stairs()
        self._spawn_monsters()
        self._spawn_items()
        self._spawn_chests()
        
        return (self.game_map, self.monsters, self.items, self.chests)
    
    def _generate_rooms(self) -> None:
        """
        生成房间
        """
        if self.game_map is None:
            return
        
        num_rooms = 0
        
        for _ in range(MAX_ROOMS * 3):
            if num_rooms >= MAX_ROOMS:
                break
            
            room = Room.create_random(
                self.game_map.width,
                self.game_map.height,
                ROOM_MIN_SIZE,
                ROOM_MAX_SIZE
            )
            
            intersects = False
            for other_room in self.game_map.rooms:
                if room.intersects(other_room, margin=2):
                    intersects = True
                    break
            
            if not intersects:
                self.game_map.create_room(room)
                
                if num_rooms > 0:
                    prev_room = self.game_map.rooms[-1]
                    self.game_map.connect_rooms(prev_room, room)
                
                self.game_map.rooms.append(room)
                num_rooms += 1
        
        if self.game_map.rooms:
            self.game_map.rooms[0].is_start_room = True
            self.game_map.rooms[-1].is_end_room = True
    
    def _place_stairs(self) -> None:
        """
        放置楼梯
        """
        if self.game_map:
            self.game_map.place_stairs()
    
    def _get_monsters_per_room(self) -> int:
        """
        获取每个房间的怪物数量
        
        Returns:
            怪物数量
        """
        base = MAX_MONSTERS_PER_ROOM
        
        if self.difficulty == "easy":
            base = max(1, base - 1)
        elif self.difficulty == "hard":
            base += 1
        
        return random.randint(0, base)
    
    def _get_items_per_room(self) -> int:
        """
        获取每个房间的物品数量
        
        Returns:
            物品数量
        """
        base = MAX_ITEMS_PER_ROOM
        
        if self.difficulty == "hard":
            base = max(0, base - 1)
        elif self.difficulty == "easy":
            base += 1
        
        return random.randint(0, base)
    
    def _spawn_monsters(self) -> None:
        """
        生成怪物
        """
        if self.game_map is None:
            return
        
        self.monsters = []
        
        for i, room in enumerate(self.game_map.rooms):
            if room.is_start_room:
                continue
            
            num_monsters = self._get_monsters_per_room()
            
            for _ in range(num_monsters):
                pos = room.get_random_point(margin=1)
                
                occupied = False
                for monster in self.monsters:
                    if monster.x == pos[0] and monster.y == pos[1]:
                        occupied = True
                        break
                
                if (self.game_map.player_start_pos[0] == pos[0] and
                    self.game_map.player_start_pos[1] == pos[1]):
                    occupied = True
                
                if not occupied:
                    monster = Monster.create_random(
                        x=pos[0],
                        y=pos[1],
                        floor=self.floor,
                        difficulty=self.difficulty
                    )
                    self.monsters.append(monster)
    
    def _spawn_items(self) -> None:
        """
        生成地面物品
        """
        if self.game_map is None:
            return
        
        self.items = []
        
        possible_items = ["health_potion", "mana_potion", "key"]
        
        for i, room in enumerate(self.game_map.rooms):
            num_items = self._get_items_per_room()
            
            for _ in range(num_items):
                pos = room.get_random_point(margin=1)
                
                occupied = False
                for item_stack in self.items:
                    if item_stack.item.x == pos[0] and item_stack.item.y == pos[1]:
                        occupied = True
                        break
                for monster in self.monsters:
                    if monster.x == pos[0] and monster.y == pos[1]:
                        occupied = True
                        break
                if (self.game_map.player_start_pos[0] == pos[0] and
                    self.game_map.player_start_pos[1] == pos[1]):
                    occupied = True
                
                if not occupied:
                    item_id = random.choice(possible_items)
                    item = Item.create_from_template(item_id, self.floor)
                    item.x = pos[0]
                    item.y = pos[1]
                    
                    count = random.randint(1, 2) if item.stackable else 1
                    item_stack = ItemStack(item, count)
                    self.items.append(item_stack)
    
    def _spawn_chests(self) -> None:
        """
        生成宝箱
        """
        if self.game_map is None:
            return
        
        self.chests = []
        
        num_chests = max(1, len(self.game_map.rooms) // 3)
        
        available_rooms = [
            room for room in self.game_map.rooms
            if not room.is_start_room
        ]
        
        random.shuffle(available_rooms)
        
        for i in range(min(num_chests, len(available_rooms))):
            room = available_rooms[i]
            
            pos = room.get_random_point(margin=1)
            
            occupied = False
            for chest in self.chests:
                if chest.x == pos[0] and chest.y == pos[1]:
                    occupied = True
                    break
            for item_stack in self.items:
                if item_stack.item.x == pos[0] and item_stack.item.y == pos[1]:
                    occupied = True
                    break
            for monster in self.monsters:
                if monster.x == pos[0] and monster.y == pos[1]:
                    occupied = True
                    break
            
            if not occupied:
                is_locked = random.random() < 0.3
                
                chest = Chest(
                    x=pos[0],
                    y=pos[1],
                    is_locked=is_locked,
                    floor=self.floor
                )
                chest.generate_contents(self.floor, is_locked)
                
                self.chests.append(chest)
    
    def get_player_start_position(self) -> Tuple[int, int]:
        """
        获取玩家起始位置
        
        Returns:
            (X, Y)坐标
        """
        if self.game_map and self.game_map.player_start_pos:
            return self.game_map.player_start_pos
        return (MAP_WIDTH // 2, MAP_HEIGHT // 2)
    
    @classmethod
    def generate_floor(
        cls,
        floor: int = 1,
        width: int = MAP_WIDTH,
        height: int = MAP_HEIGHT,
        difficulty: str = "normal"
    ) -> "DungeonGenerator":
        """
        生成指定楼层的地牢
        
        Args:
            floor: 楼层号
            width: 地图宽度
            height: 地图高度
            difficulty: 难度
            
        Returns:
            DungeonGenerator实例
        """
        generator = cls(floor, difficulty)
        generator.generate(width, height)
        return generator
    
    def __str__(self) -> str:
        room_count = len(self.game_map.rooms) if self.game_map else 0
        monster_count = len(self.monsters)
        item_count = len(self.items)
        chest_count = len(self.chests)
        
        return (f"DungeonGenerator(Floor {self.floor}) - "
                f"Rooms: {room_count}, "
                f"Monsters: {monster_count}, "
                f"Items: {item_count}, "
                f"Chests: {chest_count}")
