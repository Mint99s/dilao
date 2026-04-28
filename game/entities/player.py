# -*- coding: utf-8 -*-
"""
玩家角色类
继承自Entity类，实现玩家特有的属性和方法
"""

from typing import List, Dict, Any, Optional, Tuple
import random

from game.entities.entity import Entity
from game.config import (
    PLAYER_MAX_HP,
    PLAYER_MAX_MP,
    PLAYER_BASE_ATK,
    PLAYER_BASE_DEF,
    PLAYER_BASE_SPEED,
    PLAYER_STARTING_GOLD,
    PLAYER_STARTING_XP,
    PLAYER_STARTING_LEVEL,
    PLAYER_XP_TO_NEXT_LEVEL,
    get_image,
    SPRITES_DIR
)
from game.items.item import Item, ItemStack


class Player(Entity):
    """
    玩家角色类
    """
    
    def __init__(
        self,
        x: int = 0,
        y: int = 0,
        name: str = "勇者"
    ):
        """
        初始化玩家
        
        Args:
            x: X坐标
            y: Y坐标
            name: 玩家名称
        """
        super().__init__(
            x=x,
            y=y,
            name=name,
            sprite_filename="player.png",
            max_hp=PLAYER_MAX_HP,
            max_mp=PLAYER_MAX_MP,
            attack=PLAYER_BASE_ATK,
            defense=PLAYER_BASE_DEF,
            speed=PLAYER_BASE_SPEED,
            level=PLAYER_STARTING_LEVEL,
            description="一位勇敢的冒险者，正在探索地牢"
        )
        
        # 经验值和等级
        self.xp = PLAYER_STARTING_XP
        self.xp_to_next_level = PLAYER_XP_TO_NEXT_LEVEL
        
        # 金币
        self.gold = PLAYER_STARTING_GOLD
        
        # 背包
        self.inventory: List[ItemStack] = []
        self.max_inventory_size = 20
        
        # 装备
        self.equipment: Dict[str, Optional[Item]] = {
            "weapon": None,
            "armor": None,
            "accessory": None
        }
        
        # 钥匙数量
        self.keys = 0
        
        # 探索记录
        self.explored_floors: List[int] = []
        self.current_floor = 1
        self.rooms_explored = 0
        self.monsters_killed = 0
        self.chests_opened = 0
        
        # 玩家移动方向（用于动画）
        self.facing = "DOWN"
    
    @property
    def total_attack(self) -> int:
        """
        计算总攻击力（包含装备加成）
        """
        total = self.attack
        
        if self.equipment["weapon"]:
            total += self.equipment["weapon"].effects.get("attack_bonus", 0)
        
        return total
    
    @property
    def total_defense(self) -> int:
        """
        计算总防御力（包含装备加成）
        """
        total = self.defense
        
        if self.equipment["armor"]:
            total += self.equipment["armor"].effects.get("defense_bonus", 0)
        if self.equipment["accessory"]:
            total += self.equipment["accessory"].effects.get("defense_bonus", 0)
        
        return total
    
    def add_xp(self, amount: int) -> Tuple[bool, int]:
        """
        添加经验值
        
        Args:
            amount: 经验值数量
            
        Returns:
            (是否升级, 升级次数)
        """
        self.xp += amount
        levels_gained = 0
        
        while self.xp >= self.xp_to_next_level:
            self.xp -= self.xp_to_next_level
            levels_gained += 1
            self.level_up()
        
        return levels_gained > 0, levels_gained
    
    def level_up(self) -> None:
        """
        升级处理
        """
        self.level += 1
        
        hp_increase = 10 + random.randint(0, 5)
        mp_increase = 5 + random.randint(0, 3)
        atk_increase = 2 + random.randint(0, 2)
        def_increase = 1 + random.randint(0, 1)
        
        self.max_hp += hp_increase
        self.hp = self.max_hp
        self.max_mp += mp_increase
        self.mp = self.max_mp
        self._base_attack += atk_increase
        self._base_defense += def_increase
        
        self.xp_to_next_level = int(self.xp_to_next_level * 1.5)
    
    def add_gold(self, amount: int) -> int:
        """
        添加金币
        
        Args:
            amount: 金币数量
            
        Returns:
            添加后的金币总数
        """
        self.gold += max(0, amount)
        return self.gold
    
    def remove_gold(self, amount: int) -> bool:
        """
        移除金币
        
        Args:
            amount: 金币数量
            
        Returns:
            是否成功
        """
        if self.gold >= amount:
            self.gold -= amount
            return True
        return False
    
    def add_item(self, item: Item, count: int = 1) -> Tuple[bool, int]:
        """
        添加物品到背包
        
        Args:
            item: 物品
            count: 数量
            
        Returns:
            (是否添加成功, 实际添加数量)
        """
        if item.stackable:
            for stack in self.inventory:
                if stack.item.id == item.id:
                    can_add = min(count, stack.max_stack - stack.count)
                    stack.count += can_add
                    count -= can_add
                    if count <= 0:
                        return True, 0
        
        remaining = count
        while remaining > 0 and len(self.inventory) < self.max_inventory_size:
            stack_count = min(remaining, item.max_stack if item.stackable else 1)
            self.inventory.append(ItemStack(item, stack_count))
            remaining -= stack_count
        
        return remaining == 0, count - remaining
    
    def remove_item(self, item_id: str, count: int = 1) -> int:
        """
        从背包移除物品
        
        Args:
            item_id: 物品ID
            count: 数量
            
        Returns:
            实际移除数量
        """
        remaining = count
        stacks_to_remove = []
        
        for i, stack in enumerate(self.inventory):
            if stack.item.id == item_id:
                if stack.count <= remaining:
                    remaining -= stack.count
                    stacks_to_remove.append(i)
                else:
                    stack.count -= remaining
                    remaining = 0
                    break
        
        for i in reversed(stacks_to_remove):
            del self.inventory[i]
        
        return count - remaining
    
    def get_item_count(self, item_id: str) -> int:
        """
        获取物品数量
        
        Args:
            item_id: 物品ID
            
        Returns:
            物品数量
        """
        total = 0
        for stack in self.inventory:
            if stack.item.id == item_id:
                total += stack.count
        return total
    
    def has_item(self, item_id: str, count: int = 1) -> bool:
        """
        检查是否有指定物品
        
        Args:
            item_id: 物品ID
            count: 最少数量
            
        Returns:
            是否有足够的物品
        """
        return self.get_item_count(item_id) >= count
    
    def use_item(self, item_stack: ItemStack, target=None) -> Tuple[bool, str]:
        """
        使用物品
        
        Args:
            item_stack: 物品栈
            target: 使用目标（默认是自己）
            
        Returns:
            (是否成功, 结果消息)
        """
        if item_stack.count <= 0:
            return False, "物品数量不足"
        
        item = item_stack.item
        
        if target is None:
            target = self
        
        success = False
        message = ""
        
        if item.type == "consumable":
            effects = item.effects
            
            if "heal_hp" in effects:
                heal_amount = target.heal(effects["heal_hp"])
                if heal_amount > 0:
                    message = f"{item.name}恢复了{heal_amount}点生命值！"
                    success = True
                else:
                    message = "生命值已满！"
            
            elif "heal_mp" in effects:
                if target.max_mp > 0:
                    heal_amount = target.heal_mp(effects["heal_mp"])
                    if heal_amount > 0:
                        message = f"{item.name}恢复了{heal_amount}点魔力值！"
                        success = True
                    else:
                        message = "魔力值已满！"
                else:
                    message = "该目标没有魔力值！"
            
            elif "restore_all" in effects:
                hp_healed = target.heal(target.max_hp)
                mp_healed = target.heal_mp(target.max_mp)
                message = f"{item.name}恢复了{hp_healed}点生命值和{mp_healed}点魔力值！"
                success = True
        
        elif item.type == "equipment":
            slot = item.subtype
            if slot in self.equipment:
                if self.equipment[slot] is not None:
                    old_item = self.equipment[slot]
                    self.add_item(old_item)
                
                self.equipment[slot] = item
                self.remove_item(item.id, 1)
                message = f"装备了{item.name}！"
                success = True
        
        if success and item.stackable:
            item_stack.count -= 1
            if item_stack.count <= 0:
                if item_stack in self.inventory:
                    self.inventory.remove(item_stack)
        
        return success, message
    
    def add_key(self, count: int = 1) -> int:
        """
        添加钥匙
        
        Args:
            count: 数量
            
        Returns:
            钥匙总数
        """
        self.keys += count
        return self.keys
    
    def use_key(self) -> bool:
        """
        使用钥匙
        
        Returns:
            是否成功
        """
        if self.keys > 0:
            self.keys -= 1
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取玩家状态数据
        
        Returns:
            状态字典
        """
        return {
            "name": self.name,
            "level": self.level,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "mp": self.mp,
            "max_mp": self.max_mp,
            "attack": self.total_attack,
            "defense": self.total_defense,
            "speed": self.speed,
            "xp": self.xp,
            "xp_to_next_level": self.xp_to_next_level,
            "gold": self.gold,
            "keys": self.keys,
            "current_floor": self.current_floor,
            "monsters_killed": self.monsters_killed,
            "chests_opened": self.chests_opened
        }
    
    def get_death_info(self) -> Dict[str, Any]:
        """
        获取死亡结算信息
        
        Returns:
            死亡信息字典
        """
        return {
            "name": self.name,
            "level": self.level,
            "current_floor": self.current_floor,
            "monsters_killed": self.monsters_killed,
            "chests_opened": self.chests_opened,
            "gold_earned": self.gold,
            "total_xp": self.xp + sum(
                int(PLAYER_XP_TO_NEXT_LEVEL * (1.5 ** (i - 1)))
                for i in range(2, self.level + 1)
            )
        }
    
    def reset(self) -> None:
        """
        重置玩家状态（游戏重新开始时使用）
        """
        self.x = 0
        self.y = 0
        
        self.hp = PLAYER_MAX_HP
        self.max_hp = PLAYER_MAX_HP
        self.mp = PLAYER_MAX_MP
        self.max_mp = PLAYER_MAX_MP
        self._base_attack = PLAYER_BASE_ATK
        self._base_defense = PLAYER_BASE_DEF
        self.speed = PLAYER_BASE_SPEED
        
        self.level = PLAYER_STARTING_LEVEL
        self.xp = PLAYER_STARTING_XP
        self.xp_to_next_level = PLAYER_XP_TO_NEXT_LEVEL
        
        self.gold = PLAYER_STARTING_GOLD
        self.keys = 0
        
        self.inventory.clear()
        for slot in self.equipment:
            self.equipment[slot] = None
        
        self.effects.clear()
        
        self.explored_floors.clear()
        self.current_floor = 1
        self.rooms_explored = 0
        self.monsters_killed = 0
        self.chests_opened = 0
        
        self.facing = "DOWN"
    
    def __str__(self) -> str:
        return (f"玩家: {self.name} | "
                f"等级: {self.level} | "
                f"HP: {self.hp}/{self.max_hp} | "
                f"MP: {self.mp}/{self.max_mp} | "
                f"金币: {self.gold}")
