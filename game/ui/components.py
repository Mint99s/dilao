# -*- coding: utf-8 -*-
"""
UI组件
提供游戏所需的各种UI元素
"""

from typing import Optional, List, Tuple, Callable, Any, Dict
import pygame

from game.config import (
    WHITE,
    BLACK,
    GRAY,
    DARK_GRAY,
    LIGHT_GRAY,
    UI_BG_COLOR,
    UI_BORDER_COLOR,
    UI_HIGHLIGHT_COLOR,
    UI_TEXT_COLOR,
    UI_DISABLED_COLOR,
    get_font
)


class UIComponent:
    """
    UI组件基类
    """
    
    def __init__(
        self,
        x: int = 0,
        y: int = 0,
        width: int = 100,
        height: int = 50
    ):
        """
        初始化UI组件
        
        Args:
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        self.visible: bool = True
        self.enabled: bool = True
        self.focused: bool = False
        self.hovered: bool = False
        
        self._on_click: Optional[Callable] = None
        self._on_hover: Optional[Callable] = None
        self._on_leave: Optional[Callable] = None
    
    @property
    def rect(self) -> pygame.Rect:
        """
        获取组件矩形
        """
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def contains_point(self, px: int, py: int) -> bool:
        """
        检查点是否在组件内
        
        Args:
            px: X坐标
            py: Y坐标
            
        Returns:
            是否在组件内
        """
        return self.rect.collidepoint(px, py)
    
    def set_visible(self, visible: bool) -> None:
        """
        设置可见性
        
        Args:
            visible: 是否可见
        """
        self.visible = visible
    
    def set_enabled(self, enabled: bool) -> None:
        """
        设置启用状态
        
        Args:
            enabled: 是否启用
        """
        self.enabled = enabled
    
    def on_click(self, callback: Callable) -> None:
        """
        设置点击回调
        
        Args:
            callback: 回调函数
        """
        self._on_click = callback
    
    def on_hover(self, callback: Callable) -> None:
        """
        设置悬停回调
        
        Args:
            callback: 回调函数
        """
        self._on_hover = callback
    
    def on_leave(self, callback: Callable) -> None:
        """
        设置离开回调
        
        Args:
            callback: 回调函数
        """
        self._on_leave = callback
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理事件
        
        Args:
            event: Pygame事件
            
        Returns:
            是否处理了事件
        """
        if not self.visible or not self.enabled:
            return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.contains_point(event.pos[0], event.pos[1]):
                if event.button == 1 and self._on_click:
                    self._on_click()
                    return True
        
        elif event.type == pygame.MOUSEMOTION:
            is_hovered = self.contains_point(event.pos[0], event.pos[1])
            
            if is_hovered and not self.hovered:
                self.hovered = True
                if self._on_hover:
                    self._on_hover()
                return True
            elif not is_hovered and self.hovered:
                self.hovered = False
                if self._on_leave:
                    self._on_leave()
                return True
        
        return False
    
    def draw(self, surface) -> None:
        """
        绘制组件
        
        Args:
            surface: 绘制表面
        """
        pass
    
    def update(self, dt: float) -> None:
        """
        更新组件
        
        Args:
            dt: 时间增量
        """
        pass


class Button(UIComponent):
    """
    按钮组件
    """
    
    def __init__(
        self,
        x: int = 0,
        y: int = 0,
        width: int = 150,
        height: int = 50,
        text: str = "按钮",
        font_size: int = 20
    ):
        """
        初始化按钮
        
        Args:
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
            text: 文本
            font_size: 字体大小
        """
        super().__init__(x, y, width, height)
        
        self.text = text
        self.font_size = font_size
    
    def draw(self, surface) -> None:
        """
        绘制按钮
        """
        if not self.visible:
            return
        
        font = get_font(self.font_size)
        
        if self.enabled:
            if self.hovered:
                bg_color = UI_HIGHLIGHT_COLOR
                border_color = WHITE
            else:
                bg_color = UI_BG_COLOR
                border_color = UI_BORDER_COLOR
            text_color = UI_TEXT_COLOR
        else:
            bg_color = DARK_GRAY
            border_color = GRAY
            text_color = UI_DISABLED_COLOR
        
        pygame.draw.rect(surface, bg_color, self.rect)
        pygame.draw.rect(surface, border_color, self.rect, 2)
        
        text_surface = font.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)


class Label(UIComponent):
    """
    标签组件
    """
    
    def __init__(
        self,
        x: int = 0,
        y: int = 0,
        text: str = "",
        font_size: int = 20,
        color: Tuple[int, int, int] = UI_TEXT_COLOR,
        width: int = 0,
        height: int = 0
    ):
        """
        初始化标签
        
        Args:
            x: X坐标
            y: Y坐标
            text: 文本
            font_size: 字体大小
            color: 颜色
            width: 宽度（自动计算为0）
            height: 高度（自动计算为0）
        """
        self._text = text
        self._font_size = font_size
        self._color = color
        self._text_surface = None
        self._text_rect = None
        
        font = get_font(font_size)
        test_surface = font.render(text, True, color)
        
        actual_width = width if width > 0 else test_surface.get_width()
        actual_height = height if height > 0 else test_surface.get_height()
        
        super().__init__(x, y, actual_width, actual_height)
        
        self._update_text_surface()
    
    @property
    def text(self) -> str:
        return self._text
    
    @text.setter
    def text(self, value: str):
        if self._text != value:
            self._text = value
            self._update_text_surface()
    
    @property
    def font_size(self) -> int:
        return self._font_size
    
    @font_size.setter
    def font_size(self, value: int):
        if self._font_size != value:
            self._font_size = value
            self._update_text_surface()
    
    @property
    def color(self) -> Tuple[int, int, int]:
        return self._color
    
    @color.setter
    def color(self, value: Tuple[int, int, int]):
        if self._color != value:
            self._color = value
            self._update_text_surface()
    
    def _update_text_surface(self) -> None:
        """
        更新文本表面
        """
        font = get_font(self._font_size)
        self._text_surface = font.render(self._text, True, self._color)
        self._text_rect = self._text_surface.get_rect()
        
        if self.width < self._text_rect.width:
            self.width = self._text_rect.width
        if self.height < self._text_rect.height:
            self.height = self._text_rect.height
    
    def draw(self, surface) -> None:
        """
        绘制标签
        """
        if not self.visible:
            return
        
        if self._text_surface:
            draw_x = self.x
            draw_y = self.y
            
            if self.width > self._text_rect.width:
                draw_x += (self.width - self._text_rect.width) // 2
            if self.height > self._text_rect.height:
                draw_y += (self.height - self._text_rect.height) // 2
            
            surface.blit(self._text_surface, (draw_x, draw_y))


class HealthBar(UIComponent):
    """
    生命值条组件
    """
    
    def __init__(
        self,
        x: int = 0,
        y: int = 0,
        width: int = 100,
        height: int = 20,
        max_value: int = 100,
        current_value: int = 100,
        show_text: bool = True,
        font_size: int = 12
    ):
        """
        初始化生命值条
        
        Args:
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
            max_value: 最大值
            current_value: 当前值
            show_text: 是否显示文本
            font_size: 字体大小
        """
        super().__init__(x, y, width, height)
        
        self.max_value = max_value
        self._current_value = current_value
        self.show_text = show_text
        self.font_size = font_size
        
        self.empty_color = (80, 40, 40)
        self.full_color = (255, 60, 60)
        self.medium_color = (255, 200, 50)
        self.low_color = (255, 60, 60)
        self.border_color = (150, 80, 80)
    
    @property
    def current_value(self) -> int:
        return self._current_value
    
    @current_value.setter
    def current_value(self, value: int):
        self._current_value = max(0, min(self.max_value, value))
    
    @property
    def percent(self) -> float:
        """
        获取百分比
        """
        if self.max_value <= 0:
            return 0.0
        return self._current_value / self.max_value
    
    def get_fill_color(self) -> Tuple[int, int, int]:
        """
        获取填充颜色
        
        Returns:
            RGB颜色
        """
        pct = self.percent
        
        if pct > 0.6:
            return self.full_color
        elif pct > 0.3:
            return self.medium_color
        else:
            return self.low_color
    
    def draw(self, surface) -> None:
        """
        绘制生命值条
        """
        if not self.visible:
            return
        
        bg_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surface, self.empty_color, bg_rect)
        pygame.draw.rect(surface, self.border_color, bg_rect, 1)
        
        if self._current_value > 0 and self.max_value > 0:
            fill_width = int(self.width * self.percent)
            fill_rect = pygame.Rect(self.x, self.y, fill_width, self.height)
            pygame.draw.rect(surface, self.get_fill_color(), fill_rect)
        
        if self.show_text:
            font = get_font(self.font_size)
            text = f"{self._current_value}/{self.max_value}"
            text_surface = font.render(text, True, WHITE)
            text_rect = text_surface.get_rect(center=bg_rect.center)
            surface.blit(text_surface, text_rect)


class Panel(UIComponent):
    """
    面板组件（容器）
    """
    
    def __init__(
        self,
        x: int = 0,
        y: int = 0,
        width: int = 200,
        height: int = 150,
        bg_color: Tuple[int, int, int, int] = (30, 30, 50, 200),
        border_color: Tuple[int, int, int] = UI_BORDER_COLOR,
        border_width: int = 2
    ):
        """
        初始化面板
        
        Args:
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
            bg_color: 背景颜色（带Alpha）
            border_color: 边框颜色
            border_width: 边框宽度
        """
        super().__init__(x, y, width, height)
        
        self.bg_color = bg_color
        self.border_color = border_color
        self.border_width = border_width
        
        self.children: List[UIComponent] = []
    
    def add_child(self, component: UIComponent) -> None:
        """
        添加子组件
        
        Args:
            component: UI组件
        """
        component.x += self.x
        component.y += self.y
        self.children.append(component)
    
    def remove_child(self, component: UIComponent) -> None:
        """
        移除子组件
        
        Args:
            component: UI组件
        """
        if component in self.children:
            component.x -= self.x
            component.y -= self.y
            self.children.remove(component)
    
    def clear_children(self) -> None:
        """
        清除所有子组件
        """
        for component in self.children:
            component.x -= self.x
            component.y -= self.y
        self.children.clear()
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理事件
        
        Args:
            event: Pygame事件
            
        Returns:
            是否处理了事件
        """
        if not self.visible:
            return False
        
        for component in reversed(self.children):
            if component.handle_event(event):
                return True
        
        return super().handle_event(event)
    
    def draw(self, surface) -> None:
        """
        绘制面板
        """
        if not self.visible:
            return
        
        if len(self.bg_color) == 4 and self.bg_color[3] < 255:
            bg_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            bg_surface.fill(self.bg_color)
            surface.blit(bg_surface, (self.x, self.y))
        else:
            bg_rect = pygame.Rect(self.x, self.y, self.width, self.height)
            pygame.draw.rect(surface, self.bg_color[:3], bg_rect)
        
        if self.border_width > 0:
            border_rect = pygame.Rect(self.x, self.y, self.width, self.height)
            pygame.draw.rect(surface, self.border_color, border_rect, self.border_width)
        
        for component in self.children:
            component.draw(surface)
    
    def update(self, dt: float) -> None:
        """
        更新面板和子组件
        
        Args:
            dt: 时间增量
        """
        for component in self.children:
            component.update(dt)
