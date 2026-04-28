# -*- coding: utf-8 -*-
"""
消息系统
处理游戏中的消息显示和日志
"""

from typing import List, Optional, Dict, Any
import time

from game.config import (
    MAX_MESSAGES,
    MESSAGE_DISPLAY_TIME,
    WHITE,
    YELLOW,
    RED,
    GREEN,
    CYAN,
    GOLD,
    get_font
)


class GameMessage:
    """
    游戏消息类
    """
    
    INFO = "info"
    IMPORTANT = "important"
    COMBAT = "combat"
    DAMAGE = "damage"
    HEAL = "heal"
    ITEM = "item"
    WARNING = "warning"
    ERROR = "error"
    SUCCESS = "success"
    
    COLORS = {
        INFO: WHITE,
        IMPORTANT: YELLOW,
        COMBAT: CYAN,
        DAMAGE: RED,
        HEAL: GREEN,
        ITEM: GOLD,
        WARNING: YELLOW,
        ERROR: RED,
        SUCCESS: GREEN
    }
    
    def __init__(
        self,
        text: str,
        msg_type: str = INFO,
        timestamp: Optional[float] = None
    ):
        """
        初始化消息
        
        Args:
            text: 消息文本
            msg_type: 消息类型
            timestamp: 时间戳
        """
        self.text = text
        self.msg_type = msg_type
        self.timestamp = timestamp if timestamp else time.time()
        self.display_time = MESSAGE_DISPLAY_TIME
        
        self.color = self.COLORS.get(msg_type, WHITE)
    
    def is_expired(self, current_time: Optional[float] = None) -> bool:
        """
        检查消息是否过期
        
        Args:
            current_time: 当前时间
            
        Returns:
            是否过期
        """
        if current_time is None:
            current_time = time.time()
        return (current_time - self.timestamp) > self.display_time / 1000.0
    
    def get_alpha(self, current_time: Optional[float] = None) -> float:
        """
        获取消息透明度（用于淡出效果）
        
        Args:
            current_time: 当前时间
            
        Returns:
            透明度 (0.0 - 1.0)
        """
        if current_time is None:
            current_time = time.time()
        
        elapsed = (current_time - self.timestamp) * 1000
        remaining = self.display_time - elapsed
        
        if remaining <= 0:
            return 0.0
        elif remaining < 500:
            return remaining / 500.0
        else:
            return 1.0
    
    def __str__(self) -> str:
        return f"[{self.msg_type.upper()}] {self.text}"


class MessageSystem:
    """
    消息系统
    """
    
    def __init__(self):
        """
        初始化消息系统
        """
        self.messages: List[GameMessage] = []
        self.max_messages = MAX_MESSAGES
        
        self._on_message_callback: Optional[callable] = None
    
    def set_callback(self, callback: Optional[callable]) -> None:
        """
        设置消息回调
        
        Args:
            callback: 回调函数
        """
        self._on_message_callback = callback
    
    def add_message(
        self,
        text: str,
        msg_type: str = GameMessage.INFO
    ) -> GameMessage:
        """
        添加消息
        
        Args:
            text: 消息文本
            msg_type: 消息类型
            
        Returns:
            GameMessage实例
        """
        message = GameMessage(text, msg_type)
        self.messages.append(message)
        
        while len(self.messages) > self.max_messages:
            self.messages.pop(0)
        
        if self._on_message_callback:
            self._on_message_callback(message)
        
        return message
    
    def info(self, text: str) -> GameMessage:
        """添加信息消息"""
        return self.add_message(text, GameMessage.INFO)
    
    def important(self, text: str) -> GameMessage:
        """添加重要消息"""
        return self.add_message(text, GameMessage.IMPORTANT)
    
    def combat(self, text: str) -> GameMessage:
        """添加战斗消息"""
        return self.add_message(text, GameMessage.COMBAT)
    
    def damage(self, text: str) -> GameMessage:
        """添加伤害消息"""
        return self.add_message(text, GameMessage.DAMAGE)
    
    def heal(self, text: str) -> GameMessage:
        """添加治疗消息"""
        return self.add_message(text, GameMessage.HEAL)
    
    def item(self, text: str) -> GameMessage:
        """添加物品消息"""
        return self.add_message(text, GameMessage.ITEM)
    
    def warning(self, text: str) -> GameMessage:
        """添加警告消息"""
        return self.add_message(text, GameMessage.WARNING)
    
    def error(self, text: str) -> GameMessage:
        """添加错误消息"""
        return self.add_message(text, GameMessage.ERROR)
    
    def success(self, text: str) -> GameMessage:
        """添加成功消息"""
        return self.add_message(text, GameMessage.SUCCESS)
    
    def get_recent_messages(self, count: int = 5) -> List[GameMessage]:
        """
        获取最近的消息
        
        Args:
            count: 消息数量
            
        Returns:
            消息列表
        """
        return self.messages[-count:] if len(self.messages) >= count else self.messages
    
    def get_all_messages(self) -> List[GameMessage]:
        """
        获取所有消息
        
        Returns:
            消息列表
        """
        return self.messages.copy()
    
    def clear_expired(self, current_time: Optional[float] = None) -> int:
        """
        清除过期消息
        
        Args:
            current_time: 当前时间
            
        Returns:
            清除的消息数量
        """
        if current_time is None:
            current_time = time.time()
        
        expired_count = 0
        messages_to_keep = []
        
        for message in self.messages:
            if not message.is_expired(current_time):
                messages_to_keep.append(message)
            else:
                expired_count += 1
        
        self.messages = messages_to_keep
        return expired_count
    
    def clear_all(self) -> None:
        """
        清除所有消息
        """
        self.messages.clear()
    
    def draw(
        self,
        surface,
        x: int,
        y: int,
        width: int,
        height: int,
        font_size: int = 16,
        max_lines: int = 5,
        bg_alpha: int = 180
    ) -> None:
        """
        绘制消息区域
        
        Args:
            surface: 绘制表面
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
            font_size: 字体大小
            max_lines: 最大行数
            bg_alpha: 背景透明度
        """
        import pygame
        
        font = get_font(font_size)
        line_height = font_size + 4
        
        bg_rect = pygame.Rect(x, y, width, height)
        bg_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        bg_surface.fill((30, 30, 50, bg_alpha))
        surface.blit(bg_surface, (x, y))
        
        pygame.draw.rect(surface, (100, 100, 120), bg_rect, 1)
        
        current_time = time.time()
        recent_messages = self.get_recent_messages(max_lines)
        
        for i, message in enumerate(recent_messages):
            alpha = message.get_alpha(current_time)
            if alpha <= 0:
                continue
            
            line_y = y + 5 + i * line_height
            
            if line_y + line_height > y + height - 5:
                break
            
            text = message.text
            
            text_surface = font.render(text, True, message.color)
            
            if alpha < 1.0:
                alpha_surface = pygame.Surface(
                    text_surface.get_size(),
                    pygame.SRCALPHA
                )
                alpha_surface.fill((255, 255, 255, int(alpha * 255)))
                text_surface.blit(alpha_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            
            surface.blit(text_surface, (x + 8, line_y))
    
    def __len__(self) -> int:
        return len(self.messages)
    
    def __bool__(self) -> bool:
        return len(self.messages) > 0
