# -*- coding: utf-8 -*-
"""
实体基类
定义所有游戏实体（玩家、怪物、NPC等）的通用属性和方法
"""

import os
from typing import Tuple, Optional, Dict, Any
import random
import math

from game.config import (
    TILE_SIZE,
    SPRITES_DIR,
    get_image,
    get_font,
    WHITE,
    RED,
    DARK_RED,
    HEALTH_BAR_FULL,
    HEALTH_BAR_EMPTY,
    CRITICAL_HIT_CHANCE,
    CRITICAL_HIT_MULTIPLIER,
    DODGE_CHANCE_BASE
)


class Entity:
    """
    实体基类
    """
    
    def __init__(
        self,
        x: int = 0,
        y: int = 0,
        name: str = "Entity",
        sprite_filename: Optional[str] = None,
        max_hp: int = 100,
        max_mp: int = 0,
        attack: int = 10,
        defense: int = 5,
        speed: int = 5,
        level: int = 1,
        description: str = ""
    ):
        """
        初始化实体
        
        Args:
            x: X坐标（地图格子）
            y: Y坐标（地图格子）
            name: 实体名称
            sprite_filename: 精灵图像文件名
            max_hp: 最大生命值
            max_mp: 最大魔力值
            attack: 攻击力
            defense: 防御力
            speed: 速度
            level: 等级
            description: 描述
        """
        # 位置
        self.x = x
        self.y = y
        
        # 基本属性
        self.name = name
        self.description = description
        self.level = level
        
        # 战斗属性
        self.max_hp = max_hp
        self.hp = max_hp
        self.max_mp = max_mp
        self.mp = max_mp
        self._base_attack = attack
        self._base_defense = defense
        self.speed = speed
        
        # 状态效果
        self.effects: Dict[str, Dict[str, Any]] = {}
        
        # 精灵
        self.sprite_filename = sprite_filename
        self.sprite = None
        if sprite_filename:
            self.load_sprite(sprite_filename)
    
    @property
    def attack(self) -> int:
        """
        计算当前攻击力（包含状态效果加成）
        """
        total = self._base_attack
        if "attack_boost" in self.effects:
            total += self.effects["attack_boost"]["value"]
        return max(1, total)
    
    @property
    def defense(self) -> int:
        """
        计算当前防御力（包含状态效果加成）
        """
        total = self._base_defense
        if "defense_boost" in self.effects:
            total += self.effects["defense_boost"]["value"]
        return max(0, total)
    
    @property
    def is_alive(self) -> bool:
        """
        检查实体是否存活
        """
        return self.hp > 0
    
    @property
    def is_dead(self) -> bool:
        """
        检查实体是否死亡
        """
        return self.hp <= 0
    
    def load_sprite(self, filename: str) -> None:
        """
        加载精灵图像
        """
        if not filename:
            return
        
        path = os.path.join(SPRITES_DIR, filename)
        if os.path.exists(path):
            self.sprite = get_image(path)
            self.sprite_filename = filename
        else:
            print(f"警告: 无法找到精灵图像 {path}")
    
    def get_pixel_position(self, offset_x: int = 0, offset_y: int = 0) -> Tuple[int, int]:
        """
        获取像素坐标位置
        
        Args:
            offset_x: 相机X偏移
            offset_y: 相机Y偏移
            
        Returns:
            (像素X坐标, 像素Y坐标)
        """
        px = self.x * TILE_SIZE - offset_x
        py = self.y * TILE_SIZE - offset_y
        return px, py
    
    def move_to(self, x: int, y: int) -> None:
        """
        移动到指定位置
        """
        self.x = x
        self.y = y
    
    def move_by(self, dx: int, dy: int) -> None:
        """
        相对移动
        """
        self.x += dx
        self.y += dy
    
    def take_damage(self, damage: int, attacker: Optional["Entity"] = None) -> Tuple[int, bool]:
        """
        受到伤害
        
        Args:
            damage: 伤害值
            attacker: 攻击者（可选）
            
        Returns:
            (实际伤害, 是否暴击)
        """
        actual_damage = max(1, damage - self.defense)
        is_crit = False
        
        if attacker:
            dodge_chance = DODGE_CHANCE_BASE + (self.speed - attacker.speed) * 0.01
            dodge_chance = max(0, min(0.5, dodge_chance))
            
            if random.random() < dodge_chance:
                return 0, False
        
        self.hp = max(0, self.hp - actual_damage)
        
        return actual_damage, is_crit
    
    def heal(self, amount: int) -> int:
        """
        恢复生命值
        
        Args:
            amount: 恢复量
            
        Returns:
            实际恢复量
        """
        if self.hp >= self.max_hp:
            return 0
        
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        
        return self.hp - old_hp
    
    def heal_mp(self, amount: int) -> int:
        """
        恢复魔力值
        
        Args:
            amount: 恢复量
            
        Returns:
            实际恢复量
        """
        if self.max_mp <= 0 or self.mp >= self.max_mp:
            return 0
        
        old_mp = self.mp
        self.mp = min(self.max_mp, self.mp + amount)
        
        return self.mp - old_mp
    
    def calculate_damage(self, target: "Entity") -> Tuple[int, bool]:
        """
        计算对目标的伤害
        
        Args:
            target: 目标实体
            
        Returns:
            (伤害值, 是否暴击)
        """
        base_damage = self.attack
        is_crit = False
        
        if random.random() < CRITICAL_HIT_CHANCE:
            base_damage = int(base_damage * CRITICAL_HIT_MULTIPLIER)
            is_crit = True
        
        actual_damage = max(1, base_damage - target.defense)
        
        return actual_damage, is_crit
    
    def add_effect(self, effect_name: str, duration: int, value: int = 0) -> None:
        """
        添加状态效果
        
        Args:
            effect_name: 效果名称
            duration: 持续时间（回合数）
            value: 效果值
        """
        self.effects[effect_name] = {
            "duration": duration,
            "value": value
        }
    
    def update_effects(self) -> None:
        """
        更新状态效果（每回合调用）
        """
        effects_to_remove = []
        
        for effect_name, effect_data in self.effects.items():
            effect_data["duration"] -= 1
            if effect_data["duration"] <= 0:
                effects_to_remove.append(effect_name)
        
        for effect_name in effects_to_remove:
            del self.effects[effect_name]
    
    def draw_health_bar(
        self,
        surface,
        x: int,
        y: int,
        width: int = TILE_SIZE,
        height: int = 4,
        show_text: bool = False
    ) -> None:
        """
        绘制生命值条
        
        Args:
            surface: 绘制目标表面
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
            show_text: 是否显示文字
        """
        import pygame
        
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, HEALTH_BAR_EMPTY, bg_rect)
        pygame.draw.rect(surface, DARK_RED, bg_rect, 1)
        
        if self.max_hp > 0 and self.hp > 0:
            hp_percent = self.hp / self.max_hp
            fill_width = int(width * hp_percent)
            fill_rect = pygame.Rect(x, y, fill_width, height)
            
            if hp_percent > 0.6:
                color = HEALTH_BAR_FULL
            elif hp_percent > 0.3:
                color = (255, 200, 50)
            else:
                color = RED
            
            pygame.draw.rect(surface, color, fill_rect)
        
        if show_text and self.is_alive:
            font = get_font(10)
            text = f"{self.hp}/{self.max_hp}"
            text_surface = font.render(text, True, WHITE)
            text_rect = text_surface.get_rect(center=(x + width // 2, y - 8))
            surface.blit(text_surface, text_rect)
    
    def draw(
        self,
        surface,
        offset_x: int = 0,
        offset_y: int = 0,
        show_health_bar: bool = False
    ) -> None:
        """
        绘制实体
        
        Args:
            surface: 绘制目标表面
            offset_x: 相机X偏移
            offset_y: 相机Y偏移
            show_health_bar: 是否显示生命条
        """
        import pygame
        
        px, py = self.get_pixel_position(offset_x, offset_y)
        
        if self.sprite:
            surface.blit(self.sprite, (px, py))
        else:
            rect = pygame.Rect(px, py, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(surface, (255, 0, 255), rect)
        
        if show_health_bar and self.is_alive:
            bar_width = TILE_SIZE - 4
            bar_height = 4
            bar_x = px + 2
            bar_y = py - 6
            
            if bar_y >= 0:
                self.draw_health_bar(surface, bar_x, bar_y, bar_width, bar_height)
    
    def distance_to(self, other: "Entity") -> float:
        """
        计算到另一个实体的距离
        """
        dx = self.x - other.x
        dy = self.y - other.y
        return math.sqrt(dx * dx + dy * dy)
    
    def distance_to_point(self, x: int, y: int) -> float:
        """
        计算到指定点的距离
        """
        dx = self.x - x
        dy = self.y - y
        return math.sqrt(dx * dx + dy * dy)
    
    def is_adjacent_to(self, other: "Entity") -> bool:
        """
        检查是否与另一个实体相邻
        """
        dx = abs(self.x - other.x)
        dy = abs(self.y - other.y)
        return (dx <= 1 and dy <= 1) and not (dx == 0 and dy == 0)
    
    def __str__(self) -> str:
        return f"{self.name} (HP: {self.hp}/{self.max_hp}, Level: {self.level})"
    
    def __repr__(self) -> str:
        return f"<Entity: {self.name} at ({self.x}, {self.y})>"
