# -*- coding: utf-8 -*-
"""
怪物类
继承自Entity类，实现怪物特有的属性和AI行为
"""

from typing import Tuple, Optional, Dict, Any, List
import random

from game.entities.entity import Entity
from game.config import (
    TILE_SIZE,
    MONSTER_TEMPLATES,
    get_image,
    SPRITES_DIR,
    DIRECTIONS
)


class Monster(Entity):
    """
    怪物类
    """
    
    def __init__(
        self,
        x: int = 0,
        y: int = 0,
        template_id: str = "slime",
        level: int = 1
    ):
        """
        初始化怪物
        
        Args:
            x: X坐标
            y: Y坐标
            template_id: 模板ID
            level: 等级
        """
        template = MONSTER_TEMPLATES.get(template_id, MONSTER_TEMPLATES["slime"])
        
        self.template_id = template_id
        self.ai_type = template.get("ai_type", "basic")
        self.xp_reward = template.get("xp", 10)
        self.gold_reward_range = template.get("gold", (5, 10))
        
        level_mult = 1 + (level - 1) * 0.2
        
        super().__init__(
            x=x,
            y=y,
            name=template["name"],
            sprite_filename=template.get("sprite", "slime.png"),
            max_hp=int(template["hp"] * level_mult),
            max_mp=int(template["mp"] * level_mult),
            attack=int(template["atk"] * level_mult),
            defense=int(template["def"] * level_mult),
            speed=template["speed"],
            level=level,
            description=template.get("description", "")
        )
        
        self.facing = "DOWN"
        self.ai_state = "idle"
        self.ai_memory: Dict[str, Any] = {
            "last_target_pos": None,
            "patrol_points": [],
            "current_patrol_index": 0
        }
        self.move_cooldown = 0
    
    @property
    def gold_reward(self) -> int:
        """
        获取金币奖励（随机范围）
        """
        min_gold, max_gold = self.gold_reward_range
        return random.randint(min_gold, max_gold)
    
    @property
    def xp_reward_total(self) -> int:
        """
        获取总经验奖励（包含等级加成）
        """
        level_mult = 1 + (self.level - 1) * 0.3
        return int(self.xp_reward * level_mult)
    
    def can_see(self, target: Entity, game_map, max_distance: float = 8.0) -> bool:
        """
        检查是否能看到目标
        
        Args:
            target: 目标实体
            game_map: 游戏地图
            max_distance: 最大视距
            
        Returns:
            是否能看到目标
        """
        distance = self.distance_to(target)
        if distance > max_distance:
            return False
        
        dx = target.x - self.x
        dy = target.y - self.y
        steps = int(max(abs(dx), abs(dy)))
        
        if steps == 0:
            return True
        
        x_step = dx / steps
        y_step = dy / steps
        
        current_x = self.x
        current_y = self.y
        
        for _ in range(steps):
            current_x += x_step
            current_y += y_step
            
            check_x = int(round(current_x))
            check_y = int(round(current_y))
            
            if check_x == target.x and check_y == target.y:
                return True
            
            if not game_map.is_walkable(check_x, check_y):
                return False
        
        return True
    
    def get_ai_action(self, player: Entity, game_map, entities: List[Entity]) -> Tuple[str, Optional[Tuple[int, int]]]:
        """
        获取AI行动
        
        Args:
            player: 玩家
            game_map: 游戏地图
            entities: 所有实体列表
            
        Returns:
            (行动类型, 目标位置或None)
        """
        if self.move_cooldown > 0:
            self.move_cooldown -= 1
            return ("wait", None)
        
        can_see_player = self.can_see(player, game_map)
        distance_to_player = self.distance_to(player)
        
        if self.is_adjacent_to(player):
            return ("attack", (player.x, player.y))
        
        if self.ai_type == "aggressive":
            if can_see_player:
                self.ai_state = "chase"
                self.ai_memory["last_target_pos"] = (player.x, player.y)
                
                next_move = self.get_next_move_towards(player.x, player.y, game_map, entities)
                if next_move:
                    return ("move", next_move)
            elif self.ai_memory["last_target_pos"]:
                tx, ty = self.ai_memory["last_target_pos"]
                if self.x == tx and self.y == ty:
                    self.ai_memory["last_target_pos"] = None
                    self.ai_state = "idle"
                else:
                    next_move = self.get_next_move_towards(tx, ty, game_map, entities)
                    if next_move:
                        return ("move", next_move)
        
        elif self.ai_type == "basic":
            if can_see_player and distance_to_player <= 5:
                self.ai_state = "chase"
                self.ai_memory["last_target_pos"] = (player.x, player.y)
                
                next_move = self.get_next_move_towards(player.x, player.y, game_map, entities)
                if next_move:
                    return ("move", next_move)
            else:
                self.ai_state = "idle"
        
        return self.get_random_move(game_map, entities)
    
    def get_next_move_towards(
        self,
        target_x: int,
        target_y: int,
        game_map,
        entities: List[Entity]
    ) -> Optional[Tuple[int, int]]:
        """
        获取向目标移动的下一步
        
        Args:
            target_x: 目标X
            target_y: 目标Y
            game_map: 游戏地图
            entities: 实体列表
            
        Returns:
            (新X, 新Y) 或 None
        """
        dx = target_x - self.x
        dy = target_y - self.y
        
        if dx == 0 and dy == 0:
            return None
        
        directions = []
        
        if dx > 0:
            directions.append("RIGHT")
        elif dx < 0:
            directions.append("LEFT")
        
        if dy > 0:
            directions.append("DOWN")
        elif dy < 0:
            directions.append("UP")
        
        if len(directions) == 2:
            if abs(dx) > abs(dy):
                pass
            else:
                directions[0], directions[1] = directions[1], directions[0]
            
            diag_dir = f"{directions[0]}_{directions[1]}"
            if diag_dir in DIRECTIONS:
                dx_diag, dy_diag = DIRECTIONS[diag_dir]
                new_x = self.x + dx_diag
                new_y = self.y + dy_diag
                
                if self.is_valid_move(new_x, new_y, game_map, entities):
                    return (new_x, new_y)
        
        for direction in directions:
            if direction in DIRECTIONS:
                dx_dir, dy_dir = DIRECTIONS[direction]
                new_x = self.x + dx_dir
                new_y = self.y + dy_dir
                
                if self.is_valid_move(new_x, new_y, game_map, entities):
                    return (new_x, new_y)
        
        all_dirs = ["UP", "DOWN", "LEFT", "RIGHT", "UP_LEFT", "UP_RIGHT", "DOWN_LEFT", "DOWN_RIGHT"]
        random.shuffle(all_dirs)
        
        for direction in all_dirs:
            dx_dir, dy_dir = DIRECTIONS[direction]
            new_x = self.x + dx_dir
            new_y = self.y + dy_dir
            
            if self.is_valid_move(new_x, new_y, game_map, entities):
                return (new_x, new_y)
        
        return None
    
    def get_random_move(
        self,
        game_map,
        entities: List[Entity]
    ) -> Tuple[str, Optional[Tuple[int, int]]]:
        """
        获取随机移动
        
        Args:
            game_map: 游戏地图
            entities: 实体列表
            
        Returns:
            (行动类型, 目标位置)
        """
        if random.random() < 0.5:
            return ("wait", None)
        
        directions = ["UP", "DOWN", "LEFT", "RIGHT"]
        random.shuffle(directions)
        
        for direction in directions:
            dx, dy = DIRECTIONS[direction]
            new_x = self.x + dx
            new_y = self.y + dy
            
            if self.is_valid_move(new_x, new_y, game_map, entities):
                return ("move", (new_x, new_y))
        
        return ("wait", None)
    
    def is_valid_move(
        self,
        x: int,
        y: int,
        game_map,
        entities: List[Entity]
    ) -> bool:
        """
        检查移动是否有效
        
        Args:
            x: 目标X
            y: 目标Y
            game_map: 游戏地图
            entities: 实体列表
            
        Returns:
            是否有效
        """
        if not game_map.is_within_bounds(x, y):
            return False
        
        if not game_map.is_walkable(x, y):
            return False
        
        for entity in entities:
            if entity is self:
                continue
            if entity.is_alive and entity.x == x and entity.y == y:
                if isinstance(entity, Monster):
                    return False
        
        return True
    
    def take_turn(self, player: Entity, game_map, entities: List[Entity]) -> Dict[str, Any]:
        """
        执行怪物回合
        
        Args:
            player: 玩家
            game_map: 游戏地图
            entities: 实体列表
            
        Returns:
            行动结果字典
        """
        result = {
            "action": "none",
            "message": "",
            "damage": 0,
            "position": (self.x, self.y)
        }
        
        action_type, target = self.get_ai_action(player, game_map, entities)
        
        if action_type == "attack":
            if target and target[0] == player.x and target[1] == player.y:
                damage, is_crit = self.calculate_damage(player)
                actual_damage, _ = player.take_damage(damage, self)
                
                crit_text = "暴击！" if is_crit else ""
                result["action"] = "attack"
                result["damage"] = actual_damage
                result["is_crit"] = is_crit
                result["message"] = f"{self.name}攻击了{player.name}！{crit_text}造成{actual_damage}点伤害。"
                
                dx = player.x - self.x
                dy = player.y - self.y
                if dx > 0:
                    self.facing = "RIGHT"
                elif dx < 0:
                    self.facing = "LEFT"
                elif dy > 0:
                    self.facing = "DOWN"
                elif dy < 0:
                    self.facing = "UP"
        
        elif action_type == "move" and target:
            old_x, old_y = self.x, self.y
            self.move_to(target[0], target[1])
            
            dx = target[0] - old_x
            dy = target[1] - old_y
            if dx > 0:
                self.facing = "RIGHT"
            elif dx < 0:
                self.facing = "LEFT"
            elif dy > 0:
                self.facing = "DOWN"
            elif dy < 0:
                self.facing = "UP"
            
            result["action"] = "move"
            result["position"] = (self.x, self.y)
        
        elif action_type == "wait":
            result["action"] = "wait"
        
        return result
    
    def on_death(self) -> Dict[str, Any]:
        """
        怪物死亡处理
        
        Returns:
            掉落信息字典
        """
        return {
            "xp": self.xp_reward_total,
            "gold": self.gold_reward,
            "name": self.name,
            "level": self.level
        }
    
    @classmethod
    def create_random(
        cls,
        x: int,
        y: int,
        floor: int = 1,
        difficulty: str = "normal"
    ) -> "Monster":
        """
        创建随机怪物
        
        Args:
            x: X坐标
            y: Y坐标
            floor: 楼层数
            difficulty: 难度
            
        Returns:
            怪物实例
        """
        monster_pool = []
        
        if floor == 1:
            monster_pool = ["slime", "bat"]
        elif floor == 2:
            monster_pool = ["slime", "bat", "goblin"]
        elif floor >= 3:
            monster_pool = ["goblin", "skeleton", "bat"]
        
        if difficulty == "hard":
            if "skeleton" in MONSTER_TEMPLATES:
                monster_pool.append("skeleton")
        
        template_id = random.choice(monster_pool)
        
        level = floor
        if difficulty == "hard":
            level += 1
        elif difficulty == "easy":
            level = max(1, level - 1)
        
        return cls(x=x, y=y, template_id=template_id, level=level)
    
    def __str__(self) -> str:
        return (f"怪物: {self.name} | "
                f"等级: {self.level} | "
                f"HP: {self.hp}/{self.max_hp} | "
                f"ATK: {self.attack} | DEF: {self.defense}")
