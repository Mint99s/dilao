# -*- coding: utf-8 -*-
"""
道具类
定义游戏中所有道具的基类和具体实现
"""

from typing import Dict, Any, Optional, List
import os

from game.config import (
    ITEM_TEMPLATES,
    ITEMS_DIR,
    SPRITES_DIR,
    get_image,
    TILE_SIZE
)


class Item:
    """
    道具基类
    """
    
    _next_id = 1
    
    def __init__(
        self,
        template_id: str,
        name: str,
        item_type: str,
        subtype: str = "",
        description: str = "",
        value: int = 0,
        sprite_filename: Optional[str] = None,
        effects: Optional[Dict[str, Any]] = None,
        stackable: bool = True,
        max_stack: int = 1,
        level: int = 1
    ):
        """
        初始化道具
        
        Args:
            template_id: 模板ID
            name: 道具名称
            item_type: 道具类型
            subtype: 子类型
            description: 描述
            value: 价值
            sprite_filename: 精灵文件名
            effects: 效果字典
            stackable: 是否可堆叠
            max_stack: 最大堆叠数量
            level: 等级
        """
        self.id = f"{template_id}_{Item._next_id}"
        Item._next_id += 1
        
        self.template_id = template_id
        self.name = name
        self.type = item_type
        self.subtype = subtype
        self.description = description
        self.value = value
        self.level = level
        
        self.stackable = stackable
        self.max_stack = max_stack
        
        self.effects = effects if effects else {}
        
        self.sprite_filename = sprite_filename
        self.sprite = None
        if sprite_filename:
            self.load_sprite(sprite_filename)
        
        self.x = 0
        self.y = 0
    
    def load_sprite(self, filename: str) -> None:
        """
        加载精灵图像
        """
        if not filename:
            return
        
        path = os.path.join(ITEMS_DIR, filename)
        if not os.path.exists(path):
            path = os.path.join(SPRITES_DIR, filename)
        
        if os.path.exists(path):
            self.sprite = get_image(path)
            self.sprite_filename = filename
        else:
            print(f"警告: 无法找到道具图像 {filename}")
    
    def can_use(self, user) -> bool:
        """
        检查是否可以使用
        
        Args:
            user: 使用者
            
        Returns:
            是否可以使用
        """
        if self.type == "consumable":
            if "heal_hp" in self.effects:
                return user.hp < user.max_hp
            if "heal_mp" in self.effects:
                return user.max_mp > 0 and user.mp < user.max_mp
            return True
        
        if self.type == "equipment":
            return True
        
        if self.type == "key":
            return True
        
        return False
    
    def get_display_info(self) -> Dict[str, Any]:
        """
        获取显示信息
        
        Returns:
            显示信息字典
        """
        info = {
            "name": self.name,
            "type": self.type,
            "subtype": self.subtype,
            "description": self.description,
            "value": self.value,
            "level": self.level
        }
        
        effect_texts = []
        
        if "heal_hp" in self.effects:
            effect_texts.append(f"恢复 {self.effects['heal_hp']} HP")
        if "heal_mp" in self.effects:
            effect_texts.append(f"恢复 {self.effects['heal_mp']} MP")
        if "attack_bonus" in self.effects:
            effect_texts.append(f"攻击 +{self.effects['attack_bonus']}")
        if "defense_bonus" in self.effects:
            effect_texts.append(f"防御 +{self.effects['defense_bonus']}")
        if "max_hp_bonus" in self.effects:
            effect_texts.append(f"最大HP +{self.effects['max_hp_bonus']}")
        
        info["effects"] = effect_texts
        info["stackable"] = self.stackable
        
        return info
    
    @classmethod
    def create_from_template(
        cls,
        template_id: str,
        level: int = 1
    ) -> "Item":
        """
        从模板创建道具
        
        Args:
            template_id: 模板ID
            level: 等级
            
        Returns:
            Item实例
        """
        template = ITEM_TEMPLATES.get(template_id)
        if not template:
            print(f"警告: 无法找到道具模板 {template_id}")
            template = ITEM_TEMPLATES.get("health_potion", {})
        
        level_mult = 1 + (level - 1) * 0.1
        
        effects = template.get("effects", {}).copy()
        
        if "heal_hp" in effects:
            effects["heal_hp"] = int(effects["heal_hp"] * level_mult)
        if "heal_mp" in effects:
            effects["heal_mp"] = int(effects["heal_mp"] * level_mult)
        
        return cls(
            template_id=template_id,
            name=template.get("name", "未知道具"),
            item_type=template.get("type", "consumable"),
            subtype=template.get("subtype", ""),
            description=template.get("description", ""),
            value=int(template.get("value", 10) * level_mult),
            sprite_filename=template.get("sprite"),
            effects=effects,
            stackable=template.get("stackable", True),
            max_stack=template.get("max_stack", 1),
            level=level
        )
    
    def draw(self, surface, x: int, y: int, size: int = 32) -> None:
        """
        绘制道具
        
        Args:
            surface: 绘制表面
            x: X坐标
            y: Y坐标
            size: 尺寸
        """
        import pygame
        
        if self.sprite:
            if self.sprite.get_width() != size or self.sprite.get_height() != size:
                scaled_sprite = pygame.transform.scale(self.sprite, (size, size))
                surface.blit(scaled_sprite, (x, y))
            else:
                surface.blit(self.sprite, (x, y))
        else:
            rect = pygame.Rect(x, y, size, size)
            pygame.draw.rect(surface, (255, 0, 255), rect)
    
    def __str__(self) -> str:
        return f"{self.name} (Lv.{self.level})"
    
    def __repr__(self) -> str:
        return f"<Item: {self.name} ID: {self.id}>"


class ItemStack:
    """
    物品栈（用于堆叠物品）
    """
    
    def __init__(self, item: Item, count: int = 1):
        """
        初始化物品栈
        
        Args:
            item: 物品
            count: 数量
        """
        self.item = item
        self._count = 1
        self.count = count
    
    @property
    def count(self) -> int:
        return self._count
    
    @count.setter
    def count(self, value: int):
        self._count = max(0, min(self.max_stack, value))
    
    @property
    def max_stack(self) -> int:
        return self.item.max_stack if self.item.stackable else 1
    
    @property
    def is_full(self) -> bool:
        return self.count >= self.max_stack
    
    @property
    def is_empty(self) -> bool:
        return self.count <= 0
    
    def can_add(self, amount: int = 1) -> int:
        """
        计算可以添加多少
        
        Args:
            amount: 想要添加的数量
            
        Returns:
            实际可以添加的数量
        """
        if not self.item.stackable:
            return 0
        return min(amount, self.max_stack - self.count)
    
    def add(self, amount: int = 1) -> int:
        """
        添加物品
        
        Args:
            amount: 数量
            
        Returns:
            实际添加的数量
        """
        can_add = self.can_add(amount)
        self.count += can_add
        return can_add
    
    def remove(self, amount: int = 1) -> int:
        """
        移除物品
        
        Args:
            amount: 数量
            
        Returns:
            实际移除的数量
        """
        can_remove = min(amount, self.count)
        self.count -= can_remove
        return can_remove
    
    def split(self, amount: int) -> Optional["ItemStack"]:
        """
        拆分物品栈
        
        Args:
            amount: 拆分数量
            
        Returns:
            新的物品栈或None
        """
        if amount <= 0 or amount >= self.count:
            return None
        
        self.count -= amount
        return ItemStack(self.item, amount)
    
    def merge(self, other: "ItemStack") -> int:
        """
        合并另一个物品栈
        
        Args:
            other: 另一个物品栈
            
        Returns:
            实际合并的数量
        """
        if self.item.template_id != other.item.template_id:
            return 0
        if self.item.level != other.item.level:
            return 0
        
        can_add = self.can_add(other.count)
        if can_add <= 0:
            return 0
        
        self.add(can_add)
        other.remove(can_add)
        return can_add
    
    def get_display_info(self) -> dict:
        """
        获取显示信息
        """
        info = self.item.get_display_info()
        info["count"] = self.count
        info["max_stack"] = self.max_stack
        return info
    
    def draw(self, surface, x: int, y: int, size: int = 32, show_count: bool = True) -> None:
        """
        绘制物品栈
        
        Args:
            surface: 绘制表面
            x: X坐标
            y: Y坐标
            size: 尺寸
            show_count: 是否显示数量
        """
        import pygame
        from game.config import get_font, WHITE, BLACK
        
        self.item.draw(surface, x, y, size)
        
        if show_count and self.count > 1:
            font = get_font(10)
            count_text = str(self.count)
            text_surface = font.render(count_text, True, WHITE)
            
            text_rect = text_surface.get_rect()
            text_rect.bottomright = (x + size - 1, y + size - 1)
            
            shadow_surface = font.render(count_text, True, BLACK)
            shadow_rect = shadow_surface.get_rect()
            shadow_rect.bottomright = (text_rect.x + 1, text_rect.y + 1)
            
            surface.blit(shadow_surface, shadow_rect)
            surface.blit(text_surface, text_rect)
    
    def __str__(self) -> str:
        if self.count > 1:
            return f"{self.item.name} x{self.count}"
        return str(self.item)
    
    def __repr__(self) -> str:
        return f"<ItemStack: {self.item} x{self.count}>"


class Chest:
    """
    宝箱类
    """
    
    def __init__(self, x: int = 0, y: int = 0, is_locked: bool = False, floor: int = 1):
        """
        初始化宝箱
        
        Args:
            x: X坐标
            y: Y坐标
            is_locked: 是否锁住
            floor: 楼层
        """
        self.x = x
        self.y = y
        self.is_locked = is_locked
        self.floor = floor
        
        self.is_opened = False
        self.contents: List[ItemStack] = []
        self.gold = 0
        
        self.sprite_closed = get_image(os.path.join(SPRITES_DIR, "chest_closed.png"))
        self.sprite_open = get_image(os.path.join(SPRITES_DIR, "chest_open.png"))
    
    def generate_contents(self, floor: int, is_locked: bool = False) -> None:
        """
        生成宝箱内容
        
        Args:
            floor: 楼层
            is_locked: 是否锁住（影响掉落质量）
        """
        import random
        from game.config import CHEST_DROP_RATES
        
        self.gold = random.randint(10 + floor * 5, 30 + floor * 15)
        
        if is_locked:
            self.gold = int(self.gold * 1.5)
        
        possible_items = []
        
        if random.random() < CHEST_DROP_RATES.get("health_potion", 0.4):
            possible_items.append("health_potion")
        
        if random.random() < CHEST_DROP_RATES.get("mana_potion", 0.3):
            possible_items.append("mana_potion")
        
        if is_locked and random.random() < CHEST_DROP_RATES.get("key", 0.2):
            possible_items.append("key")
        
        for item_id in possible_items:
            item = Item.create_from_template(item_id, floor)
            count = random.randint(1, 3) if item.stackable else 1
            self.contents.append(ItemStack(item, count))
    
    def can_open(self, player) -> bool:
        """
        检查是否可以打开
        
        Args:
            player: 玩家
            
        Returns:
            是否可以打开
        """
        if self.is_opened:
            return False
        
        if self.is_locked:
            return player.keys > 0
        
        return True
    
    def open(self, player) -> Dict[str, Any]:
        """
        打开宝箱
        
        Args:
            player: 玩家
            
        Returns:
            打开结果字典
        """
        result = {
            "success": False,
            "message": "",
            "gold": 0,
            "items": []
        }
        
        if self.is_opened:
            result["message"] = "这个宝箱已经被打开了！"
            return result
        
        if self.is_locked:
            if player.keys <= 0:
                result["message"] = "这个宝箱被锁住了，需要钥匙才能打开！"
                return result
            player.use_key()
            result["message"] = "使用钥匙打开了宝箱！\n"
        
        if not self.contents and self.gold <= 0:
            self.generate_contents(self.floor, self.is_locked)
        
        player.add_gold(self.gold)
        result["gold"] = self.gold
        result["message"] += f"获得了 {self.gold} 金币！"
        
        for item_stack in self.contents:
            added, actual = player.add_item(item_stack.item, item_stack.count)
            if actual > 0:
                result["items"].append({
                    "item": item_stack.item,
                    "count": actual
                })
                result["message"] += f"\n获得了 {item_stack.item.name} x{actual}！"
        
        self.is_opened = True
        result["success"] = True
        
        return result
    
    def draw(self, surface, offset_x: int = 0, offset_y: int = 0) -> None:
        """
        绘制宝箱
        
        Args:
            surface: 绘制表面
            offset_x: X偏移
            offset_y: Y偏移
        """
        import pygame
        
        px = self.x * 32 - offset_x
        py = self.y * 32 - offset_y
        
        sprite = self.sprite_open if self.is_opened else self.sprite_closed
        
        if sprite:
            surface.blit(sprite, (px, py))
        else:
            color = (255, 200, 50) if not self.is_opened else (150, 100, 50)
            rect = pygame.Rect(px, py, 32, 32)
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, (100, 50, 30), rect, 2)
    
    def __str__(self) -> str:
        status = "已打开" if self.is_opened else ("已锁住" if self.is_locked else "未打开")
        return f"宝箱 ({self.x}, {self.y}) - {status}"
