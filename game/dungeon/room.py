# -*- coding: utf-8 -*-
"""
房间类
用于地牢生成中的房间定义
"""

from typing import Tuple, List, Optional
import random


class Room:
    """
    房间类
    表示地牢中的一个房间
    """
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """
        初始化房间
        
        Args:
            x: 左上角X坐标
            y: 左上角Y坐标
            width: 宽度
            height: 高度
        """
        self.x1 = x
        self.y1 = y
        self.x2 = x + width
        self.y2 = y + height
        self.width = width
        self.height = height
        
        self.is_start_room = False
        self.is_end_room = False
        self.is_explored = False
        
        self.has_stairs_down = False
        self.has_stairs_up = False
        
        self._center_x = (self.x1 + self.x2) // 2
        self._center_y = (self.y1 + self.y2) // 2
    
    @property
    def center(self) -> Tuple[int, int]:
        """
        获取房间中心坐标
        """
        return (self._center_x, self._center_y)
    
    @property
    def center_x(self) -> int:
        """
        获取房间中心X坐标
        """
        return self._center_x
    
    @property
    def center_y(self) -> int:
        """
        获取房间中心Y坐标
        """
        return self._center_y
    
    def get_random_point(self, margin: int = 1) -> Tuple[int, int]:
        """
        获取房间内的随机点
        
        Args:
            margin: 边界留白
            
        Returns:
            (X, Y)坐标
        """
        min_x = self.x1 + margin
        max_x = self.x2 - 1 - margin
        
        if min_x > max_x:
            min_x = self.x1
            max_x = self.x2 - 1
            if min_x > max_x:
                max_x = min_x
        
        min_y = self.y1 + margin
        max_y = self.y2 - 1 - margin
        
        if min_y > max_y:
            min_y = self.y1
            max_y = self.y2 - 1
            if min_y > max_y:
                max_y = min_y
        
        x = random.randint(min_x, max_x)
        y = random.randint(min_y, max_y)
        return (x, y)
    
    def get_all_points(self, margin: int = 0) -> List[Tuple[int, int]]:
        """
        获取房间内所有点
        
        Args:
            margin: 边界留白
            
        Returns:
            坐标列表
        """
        points = []
        for x in range(self.x1 + margin, self.x2 - margin):
            for y in range(self.y1 + margin, self.y2 - margin):
                points.append((x, y))
        return points
    
    def intersects(self, other: "Room", margin: int = 1) -> bool:
        """
        检查是否与另一个房间相交
        
        Args:
            other: 另一个房间
            margin: 间隔
            
        Returns:
            是否相交
        """
        return (self.x1 - margin <= other.x2 and
                self.x2 + margin >= other.x1 and
                self.y1 - margin <= other.y2 and
                self.y2 + margin >= other.y1)
    
    def contains(self, x: int, y: int) -> bool:
        """
        检查坐标是否在房间内
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            是否在房间内
        """
        return (self.x1 <= x < self.x2 and
                self.y1 <= y < self.y2)
    
    def get_wall_points(self) -> List[Tuple[int, int]]:
        """
        获取房间墙壁点
        
        Returns:
            墙壁坐标列表
        """
        points = []
        
        for x in range(self.x1, self.x2):
            points.append((x, self.y1))
            points.append((x, self.y2 - 1))
        
        for y in range(self.y1 + 1, self.y2 - 1):
            points.append((self.x1, y))
            points.append((self.x2 - 1, y))
        
        return points
    
    def get_inner_points(self) -> List[Tuple[int, int]]:
        """
        获取房间内部点（不包括墙壁）
        
        Returns:
            内部坐标列表
        """
        return self.get_all_points(margin=1)
    
    def distance_to(self, other: "Room") -> float:
        """
        计算到另一个房间的距离（中心到中心）
        
        Args:
            other: 另一个房间
            
        Returns:
            距离
        """
        import math
        dx = self.center_x - other.center_x
        dy = self.center_y - other.center_y
        return math.sqrt(dx * dx + dy * dy)
    
    def distance_to_point(self, x: int, y: int) -> float:
        """
        计算到指定点的距离
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            距离
        """
        import math
        dx = self.center_x - x
        dy = self.center_y - y
        return math.sqrt(dx * dx + dy * dy)
    
    @classmethod
    def create_random(
        cls,
        map_width: int,
        map_height: int,
        min_size: int,
        max_size: int
    ) -> "Room":
        """
        创建随机房间
        
        Args:
            map_width: 地图宽度
            map_height: 地图高度
            min_size: 最小尺寸
            max_size: 最大尺寸
            
        Returns:
            Room实例
        """
        width = random.randint(min_size, max_size)
        height = random.randint(min_size, max_size)
        
        x = random.randint(1, map_width - width - 1)
        y = random.randint(1, map_height - height - 1)
        
        return cls(x, y, width, height)
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Room):
            return False
        return (self.x1 == other.x1 and
                self.y1 == other.y1 and
                self.width == other.width and
                self.height == other.height)
    
    def __str__(self) -> str:
        return f"Room({self.x1}, {self.y1}) to ({self.x2}, {self.y2})"
    
    def __repr__(self) -> str:
        return f"<Room: ({self.x1}, {self.y1}) - ({self.x2}, {self.y2})>"
