# -*- coding: utf-8 -*-
"""
战斗系统
处理回合制战斗逻辑
"""

from typing import Optional, List, Dict, Any, Callable
import random

from game.entities.entity import Entity
from game.entities.player import Player
from game.entities.monster import Monster
from game.config import (
    MAX_TURNS_PER_BATTLE,
    CRITICAL_HIT_CHANCE,
    CRITICAL_HIT_MULTIPLIER
)


class CombatAction:
    """
    战斗动作类
    """
    
    ATTACK = "attack"
    DEFEND = "defend"
    USE_ITEM = "use_item"
    FLEE = "flee"
    SKILL = "skill"
    WAIT = "wait"
    
    def __init__(
        self,
        action_type: str,
        source: Entity,
        target: Optional[Entity] = None,
        item: Optional[Any] = None,
        skill: Optional[str] = None
    ):
        """
        初始化战斗动作
        
        Args:
            action_type: 动作类型
            source: 发起者
            target: 目标
            item: 使用的物品
            skill: 使用的技能
        """
        self.action_type = action_type
        self.source = source
        self.target = target
        self.item = item
        self.skill = skill
        
        self.result: Dict[str, Any] = {
            "success": False,
            "message": "",
            "damage": 0,
            "heal": 0,
            "is_crit": False,
            "is_dodge": False
        }


class CombatResult:
    """
    战斗结果类
    """
    
    def __init__(self):
        """
        初始化战斗结果
        """
        self.player_won: bool = False
        self.monster_won: bool = False
        self.fled: bool = False
        self.draw: bool = False
        
        self.player_hp_left: int = 0
        self.player_mp_left: int = 0
        self.monster_hp_left: int = 0
        
        self.xp_gained: int = 0
        self.gold_gained: int = 0
        self.items_gained: List[Any] = []
        
        self.turn_count: int = 0
        self.log: List[str] = []
        
        self.player_leveled: bool = False
        self.levels_gained: int = 0


class CombatSystem:
    """
    战斗系统
    """
    
    def __init__(self):
        """
        初始化战斗系统
        """
        self.player: Optional[Player] = None
        self.monster: Optional[Monster] = None
        
        self.is_active: bool = False
        self.turn_count: int = 0
        self.current_turn: str = "player"
        
        self.log: List[str] = []
        self.result: Optional[CombatResult] = None
        
        self.player_defending: bool = False
        self.monster_defending: bool = False
        
        self._on_log_callback: Optional[Callable[[str], None]] = None
        self._on_turn_callback: Optional[Callable[[str], None]] = None
        self._on_end_callback: Optional[Callable[[CombatResult], None]] = None
    
    def set_callbacks(
        self,
        on_log: Optional[Callable[[str], None]] = None,
        on_turn: Optional[Callable[[str], None]] = None,
        on_end: Optional[Callable[[CombatResult], None]] = None
    ) -> None:
        """
        设置回调函数
        
        Args:
            on_log: 日志回调
            on_turn: 回合回调
            on_end: 结束回调
        """
        self._on_log_callback = on_log
        self._on_turn_callback = on_turn
        self._on_end_callback = on_end
    
    def _log(self, message: str) -> None:
        """
        添加战斗日志
        
        Args:
            message: 消息
        """
        self.log.append(message)
        if self._on_log_callback:
            self._on_log_callback(message)
    
    def start_combat(self, player: Player, monster: Monster) -> None:
        """
        开始战斗
        
        Args:
            player: 玩家
            monster: 怪物
        """
        self.player = player
        self.monster = monster
        
        self.is_active = True
        self.turn_count = 0
        self.log = []
        self.result = None
        
        self.player_defending = False
        self.monster_defending = False
        
        if player.speed >= monster.speed:
            self.current_turn = "player"
        else:
            self.current_turn = "monster"
        
        self._log(f"遭遇了 {monster.name}！")
        self._log(f"{monster.name} 的属性: HP {monster.hp}/{monster.max_hp}, ATK {monster.attack}, DEF {monster.defense}")
        self._log("-" * 40)
        
        if self._on_turn_callback:
            self._on_turn_callback(self.current_turn)
    
    def is_player_turn(self) -> bool:
        """
        检查是否是玩家回合
        
        Returns:
            是否是玩家回合
        """
        return self.current_turn == "player"
    
    def is_monster_turn(self) -> bool:
        """
        检查是否是怪物回合
        
        Returns:
            是否是怪物回合
        """
        return self.current_turn == "monster"
    
    def player_attack(self) -> Dict[str, Any]:
        """
        玩家攻击
        
        Returns:
            攻击结果
        """
        if not self.is_active or not self.player or not self.monster:
            return {"success": False, "message": "战斗未开始"}
        
        if not self.is_player_turn():
            return {"success": False, "message": "不是你的回合"}
        
        player = self.player
        monster = self.monster
        
        self._log(f"{player.name} 攻击了 {monster.name}！")
        
        base_damage, is_crit = player.calculate_damage(monster)
        
        if self.monster_defending:
            base_damage = max(1, base_damage // 2)
        
        actual_damage, _ = monster.take_damage(base_damage, player)
        
        if is_crit:
            self._log(f"暴击！造成 {actual_damage} 点伤害！")
        else:
            self._log(f"造成 {actual_damage} 点伤害。")
        
        self.player_defending = False
        
        result = {
            "success": True,
            "damage": actual_damage,
            "is_crit": is_crit,
            "target_hp": monster.hp,
            "target_max_hp": monster.max_hp
        }
        
        if monster.is_dead:
            self._log(f"{monster.name} 被击败了！")
            self._end_combat(player_won=True)
        else:
            self._next_turn()
        
        return result
    
    def player_defend(self) -> Dict[str, Any]:
        """
        玩家防御
        
        Returns:
            防御结果
        """
        if not self.is_active or not self.player:
            return {"success": False, "message": "战斗未开始"}
        
        if not self.is_player_turn():
            return {"success": False, "message": "不是你的回合"}
        
        self.player_defending = True
        self._log(f"{self.player.name} 进入防御姿态！")
        self._log("下回合受到的伤害减半。")
        
        self._next_turn()
        
        return {
            "success": True,
            "action": "defend"
        }
    
    def player_use_item(self, item_stack) -> Dict[str, Any]:
        """
        玩家使用物品
        
        Args:
            item_stack: 物品栈
            
        Returns:
            使用结果
        """
        if not self.is_active or not self.player:
            return {"success": False, "message": "战斗未开始"}
        
        if not self.is_player_turn():
            return {"success": False, "message": "不是你的回合"}
        
        if item_stack.count <= 0:
            return {"success": False, "message": "物品数量不足"}
        
        item = item_stack.item
        
        if item.type != "consumable":
            return {"success": False, "message": "这个物品不能在战斗中使用"}
        
        success, message = self.player.use_item(item_stack)
        
        self._log(f"使用了 {item.name}！")
        self._log(message)
        
        self.player_defending = False
        
        result = {
            "success": success,
            "message": message,
            "player_hp": self.player.hp,
            "player_max_hp": self.player.max_hp,
            "player_mp": self.player.mp,
            "player_max_mp": self.player.max_mp
        }
        
        self._next_turn()
        
        return result
    
    def player_try_flee(self) -> Dict[str, Any]:
        """
        玩家尝试逃跑
        
        Returns:
            逃跑结果
        """
        if not self.is_active or not self.player or not self.monster:
            return {"success": False, "message": "战斗未开始"}
        
        if not self.is_player_turn():
            return {"success": False, "message": "不是你的回合"}
        
        player = self.player
        monster = self.monster
        
        flee_chance = 0.3 + (player.speed - monster.speed) * 0.05
        flee_chance = max(0.1, min(0.9, flee_chance))
        
        if random.random() < flee_chance:
            self._log(f"{player.name} 成功逃跑了！")
            self._end_combat(fled=True)
            return {
                "success": True,
                "fled": True
            }
        else:
            self._log(f"{player.name} 逃跑失败！")
            self.player_defending = False
            self._next_turn()
            return {
                "success": False,
                "fled": False,
                "message": "逃跑失败！"
            }
    
    def monster_turn(self) -> Dict[str, Any]:
        """
        执行怪物回合
        
        Returns:
            怪物行动结果
        """
        if not self.is_active or not self.player or not self.monster:
            return {"success": False, "message": "战斗未开始"}
        
        if not self.is_monster_turn():
            return {"success": False, "message": "不是怪物的回合"}
        
        player = self.player
        monster = self.monster
        
        self._log(f"{monster.name} 的回合！")
        
        hp_percent = monster.hp / monster.max_hp if monster.max_hp > 0 else 0
        
        action = "attack"
        
        if hp_percent < 0.3 and random.random() < 0.3:
            action = "defend"
        
        if action == "defend":
            self.monster_defending = True
            self._log(f"{monster.name} 进入防御姿态！")
        else:
            self._log(f"{monster.name} 攻击了 {player.name}！")
            
            base_damage, is_crit = monster.calculate_damage(player)
            
            if self.player_defending:
                base_damage = max(1, base_damage // 2)
            
            actual_damage, _ = player.take_damage(base_damage, monster)
            
            if is_crit:
                self._log(f"暴击！造成 {actual_damage} 点伤害！")
            else:
                self._log(f"造成 {actual_damage} 点伤害。")
            
            self.monster_defending = False
            
            if player.is_dead:
                self._log(f"{player.name} 被击败了...")
                self._end_combat(monster_won=True)
                return {
                    "success": True,
                    "damage": actual_damage,
                    "is_crit": is_crit,
                    "player_dead": True
                }
        
        self._next_turn()
        
        return {
            "success": True,
            "action": action,
            "player_hp": player.hp,
            "player_max_hp": player.max_hp
        }
    
    def _next_turn(self) -> None:
        """
        进入下一回合
        """
        if self.current_turn == "player":
            self.current_turn = "monster"
        else:
            self.current_turn = "player"
            self.turn_count += 1
            
            if self.turn_count >= MAX_TURNS_PER_BATTLE:
                self._log("战斗超时！判定为平局。")
                self._end_combat(draw=True)
                return
        
        self._log("-" * 40)
        
        if self._on_turn_callback:
            self._on_turn_callback(self.current_turn)
    
    def _end_combat(
        self,
        player_won: bool = False,
        monster_won: bool = False,
        fled: bool = False,
        draw: bool = False
    ) -> None:
        """
        结束战斗
        
        Args:
            player_won: 玩家获胜
            monster_won: 怪物获胜
            fled: 逃跑
            draw: 平局
        """
        self.is_active = False
        
        result = CombatResult()
        result.player_won = player_won
        result.monster_won = monster_won
        result.fled = fled
        result.draw = draw
        result.turn_count = self.turn_count
        result.log = self.log.copy()
        
        if self.player:
            result.player_hp_left = self.player.hp
            result.player_mp_left = self.player.mp
        
        if self.monster:
            result.monster_hp_left = self.monster.hp
        
        if player_won and self.monster:
            death_info = self.monster.on_death()
            result.xp_gained = death_info["xp"]
            result.gold_gained = death_info["gold"]
            
            if self.player:
                leveled, levels = self.player.add_xp(result.xp_gained)
                self.player.add_gold(result.gold_gained)
                self.player.monsters_killed += 1
                
                result.player_leveled = leveled
                result.levels_gained = levels
                
                if leveled:
                    self._log(f"升级了！现在是等级 {self.player.level}！")
                
                self._log(f"获得 {result.xp_gained} 经验值和 {result.gold_gained} 金币！")
        
        self.result = result
        
        if self._on_end_callback:
            self._on_end_callback(result)
    
    def get_combat_info(self) -> Dict[str, Any]:
        """
        获取战斗信息
        
        Returns:
            战斗信息字典
        """
        info = {
            "is_active": self.is_active,
            "turn_count": self.turn_count,
            "current_turn": self.current_turn,
            "player_defending": self.player_defending,
            "monster_defending": self.monster_defending,
            "log": self.log[-5:] if len(self.log) > 5 else self.log
        }
        
        if self.player:
            info["player"] = {
                "name": self.player.name,
                "hp": self.player.hp,
                "max_hp": self.player.max_hp,
                "mp": self.player.mp,
                "max_mp": self.player.max_mp,
                "attack": self.player.total_attack,
                "defense": self.player.total_defense
            }
        
        if self.monster:
            info["monster"] = {
                "name": self.monster.name,
                "hp": self.monster.hp,
                "max_hp": self.monster.max_hp,
                "attack": self.monster.attack,
                "defense": self.monster.defense,
                "level": self.monster.level
            }
        
        return info
