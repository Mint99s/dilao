# -*- coding: utf-8 -*-
"""
游戏主类
整合所有游戏系统，管理游戏状态和主循环
"""

import sys
import os
from typing import Optional, List, Dict, Any, Tuple
import pygame

from game.config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    TILE_SIZE,
    MAP_WIDTH,
    MAP_HEIGHT,
    GAME_TITLE,
    GAME_VERSION,
    WHITE,
    BLACK,
    GRAY,
    DARK_GRAY,
    RED,
    GREEN,
    BLUE,
    YELLOW,
    GOLD,
    CYAN,
    UI_BG_COLOR,
    UI_BORDER_COLOR,
    get_font,
    get_image,
    clear_cache,
    GAME_STATES,
    DIRECTIONS,
    TILE_TYPES
)

from game.entities.player import Player
from game.entities.monster import Monster
from game.dungeon.generator import DungeonGenerator
from game.dungeon.map import GameMap
from game.systems.combat import CombatSystem, CombatResult
from game.systems.message_system import MessageSystem, GameMessage
from game.items.item import Item, ItemStack, Chest
from game.ui.components import (
    UIComponent,
    Button,
    Label,
    HealthBar,
    Panel
)


class Camera:
    """
    相机类
    管理视口和跟随玩家
    """
    
    def __init__(self, width: int, height: int):
        """
        初始化相机
        
        Args:
            width: 视口宽度
            height: 视口高度
        """
        self.width = width
        self.height = height
        
        self.x = 0
        self.y = 0
    
    def follow(self, target_x: int, target_y: int, map_width: int, map_height: int) -> None:
        """
        跟随目标
        
        Args:
            target_x: 目标X（格子）
            target_y: 目标Y（格子）
            map_width: 地图宽度（格子）
            map_height: 地图高度（格子）
        """
        target_px = target_x * TILE_SIZE
        target_py = target_y * TILE_SIZE
        
        self.x = target_px - self.width // 2 + TILE_SIZE // 2
        self.y = target_py - self.height // 2 + TILE_SIZE // 2
        
        max_x = map_width * TILE_SIZE - self.width
        max_y = map_height * TILE_SIZE - self.height
        
        self.x = max(0, min(self.x, max_x))
        self.y = max(0, min(self.y, max_y))
    
    def get_offset(self) -> Tuple[int, int]:
        """
        获取相机偏移
        
        Returns:
            (X偏移, Y偏移)
        """
        return (int(self.x), int(self.y))


class DungeonGame:
    """
    地牢冒险游戏主类
    """
    
    def __init__(self):
        """
        初始化游戏
        """
        pygame.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(f"{GAME_TITLE} v{GAME_VERSION}")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.state = GAME_STATES["MENU"]
        self.previous_state = None
        self._state_before_inventory = None
        self._state_before_combat = None
        
        self.player: Optional[Player] = None
        self.game_map: Optional[GameMap] = None
        self.monsters: List[Monster] = []
        self.items: List[ItemStack] = []
        self.chests: List[Chest] = []
        
        self.current_floor = 1
        self.max_floor = 5
        
        self.combat_system: Optional[CombatSystem] = None
        self.message_system = MessageSystem()
        
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        
        self._init_ui()
        self._init_menu()
    
    def _init_ui(self) -> None:
        """
        初始化通用UI
        """
        self.ui_components: List[UIComponent] = []
        
        self.hp_bar = HealthBar(
            x=10, y=10,
            width=200, height=20,
            max_value=100, current_value=100,
            show_text=True
        )
        
        self.player_info_label = Label(
            x=10, y=35,
            text="",
            font_size=14,
            color=WHITE
        )
    
    def _init_menu(self) -> None:
        """
        初始化主菜单
        """
        self.menu_components: List[UIComponent] = []
        
        title_label = Label(
            x=SCREEN_WIDTH // 2 - 150, y=100,
            text="地牢冒险",
            font_size=48,
            color=GOLD
        )
        self.menu_components.append(title_label)
        
        version_label = Label(
            x=SCREEN_WIDTH // 2 - 50, y=160,
            text=f"版本 {GAME_VERSION}",
            font_size=16,
            color=GRAY
        )
        self.menu_components.append(version_label)
        
        start_button = Button(
            x=SCREEN_WIDTH // 2 - 100, y=250,
            width=200, height=50,
            text="开始游戏",
            font_size=24
        )
        start_button.on_click(self._start_new_game)
        self.menu_components.append(start_button)
        
        help_button = Button(
            x=SCREEN_WIDTH // 2 - 100, y=320,
            width=200, height=50,
            text="操作说明",
            font_size=24
        )
        help_button.on_click(self._show_help)
        self.menu_components.append(help_button)
        
        quit_button = Button(
            x=SCREEN_WIDTH // 2 - 100, y=390,
            width=200, height=50,
            text="退出游戏",
            font_size=24
        )
        quit_button.on_click(self._quit_game)
        self.menu_components.append(quit_button)
        
        self.help_components: List[UIComponent] = []
        help_panel = Panel(
            x=SCREEN_WIDTH // 2 - 300, y=100,
            width=600, height=400,
            bg_color=(30, 30, 50, 230)
        )
        
        help_title = Label(
            x=20, y=20,
            text="操作说明",
            font_size=28,
            color=GOLD
        )
        help_panel.add_child(help_title)
        
        help_texts = [
            "移动: 方向键 或 WASD",
            "攻击: 移动到怪物旁边会自动攻击",
            "打开宝箱: 移动到宝箱位置",
            "拾取物品: 移动到物品位置",
            "使用道具: 按 I 打开背包",
            "下楼: 移动到楼梯位置",
            "暂停: ESC 键",
            "",
            "提示:",
            "- 探索房间，击败怪物获取经验",
            "- 打开宝箱获取道具和金币",
            "- 使用钥匙打开锁住的宝箱",
            "- 找到楼梯前往下一层"
        ]
        
        y_offset = 70
        for text in help_texts:
            label = Label(
                x=30, y=y_offset,
                text=text,
                font_size=18,
                color=WHITE
            )
            help_panel.add_child(label)
            y_offset += 30
        
        back_button = Button(
            x=430, y=340,
            width=150, height=40,
            text="返回",
            font_size=20
        )
        back_button.on_click(self._hide_help)
        help_panel.add_child(back_button)
        
        self.help_components.append(help_panel)
        
        self.show_help_screen = False
    
    def _init_game_ui(self) -> None:
        """
        初始化游戏UI
        """
        self.game_ui_components: List[UIComponent] = []
        
        status_panel = Panel(
            x=10, y=10,
            width=220, height=120,
            bg_color=(30, 30, 50, 200)
        )
        
        name_label = Label(
            x=10, y=5,
            text="",
            font_size=16,
            color=GOLD
        )
        status_panel.add_child(name_label)
        
        hp_label = Label(
            x=10, y=30,
            text="生命值:",
            font_size=14,
            color=WHITE
        )
        status_panel.add_child(hp_label)
        
        if self.player:
            self.hp_bar = HealthBar(
                x=60, y=30,
                width=140, height=16,
                max_value=self.player.max_hp,
                current_value=self.player.hp,
                show_text=True,
                font_size=12
            )
            status_panel.add_child(self.hp_bar)
        
        stats_label = Label(
            x=10, y=55,
            text="",
            font_size=12,
            color=WHITE
        )
        status_panel.add_child(stats_label)
        
        floor_label = Label(
            x=10, y=80,
            text="",
            font_size=14,
            color=CYAN
        )
        status_panel.add_child(floor_label)
        
        gold_label = Label(
            x=10, y=100,
            text="",
            font_size=14,
            color=GOLD
        )
        status_panel.add_child(gold_label)
        
        self.status_panel = status_panel
        self.status_name_label = name_label
        self.status_stats_label = stats_label
        self.status_floor_label = floor_label
        self.status_gold_label = gold_label
        
        self.game_ui_components.append(status_panel)
    
    def _init_combat_ui(self) -> None:
        """
        初始化战斗UI
        """
        self.combat_ui_components: List[UIComponent] = []
        
        combat_panel = Panel(
            x=0, y=SCREEN_HEIGHT - 200,
            width=SCREEN_WIDTH, height=200,
            bg_color=(20, 20, 40, 240)
        )
        
        attack_button = Button(
            x=20, y=20,
            width=120, height=40,
            text="攻击",
            font_size=20
        )
        attack_button.on_click(self._player_attack)
        combat_panel.add_child(attack_button)
        
        defend_button = Button(
            x=150, y=20,
            width=120, height=40,
            text="防御",
            font_size=20
        )
        defend_button.on_click(self._player_defend)
        combat_panel.add_child(defend_button)
        
        item_button = Button(
            x=280, y=20,
            width=120, height=40,
            text="道具",
            font_size=20
        )
        item_button.on_click(self._show_inventory_combat)
        combat_panel.add_child(item_button)
        
        flee_button = Button(
            x=410, y=20,
            width=120, height=40,
            text="逃跑",
            font_size=20
        )
        flee_button.on_click(self._player_try_flee)
        combat_panel.add_child(flee_button)
        
        self.combat_ui_components.append(combat_panel)
        self.combat_action_buttons = [attack_button, defend_button, item_button, flee_button]
    
    def _init_inventory_ui(self) -> None:
        """
        初始化背包UI
        """
        self.inventory_ui_components: List[UIComponent] = []
        
        self.inventory_panel = Panel(
            x=SCREEN_WIDTH // 2 - 350, y=SCREEN_HEIGHT // 2 - 250,
            width=700, height=500,
            bg_color=(20, 20, 40, 245)
        )
        
        title_label = Label(
            x=20, y=15,
            text="背包",
            font_size=28,
            color=GOLD
        )
        self.inventory_panel.add_child(title_label)
        
        self.inventory_slot_buttons: List[Button] = []
        
        close_button = Button(
            x=580, y=10,
            width=100, height=35,
            text="关闭",
            font_size=18
        )
        close_button.on_click(self._hide_inventory)
        self.inventory_panel.add_child(close_button)
        
        self.inventory_ui_components.append(self.inventory_panel)
    
    def _init_game_over_ui(self) -> None:
        """
        初始化游戏结束UI
        """
        self.game_over_components: List[UIComponent] = []
        
        game_over_panel = Panel(
            x=SCREEN_WIDTH // 2 - 300, y=SCREEN_HEIGHT // 2 - 250,
            width=600, height=500,
            bg_color=(20, 20, 40, 250)
        )
        
        title_label = Label(
            x=20, y=20,
            text="游戏结束",
            font_size=36,
            color=RED
        )
        game_over_panel.add_child(title_label)
        
        self.game_over_stats_label = Label(
            x=30, y=80,
            text="",
            font_size=18,
            color=WHITE
        )
        game_over_panel.add_child(self.game_over_stats_label)
        
        restart_button = Button(
            x=200, y=400,
            width=200, height=50,
            text="重新开始",
            font_size=24
        )
        restart_button.on_click(self._start_new_game)
        game_over_panel.add_child(restart_button)
        
        menu_button = Button(
            x=200, y=460,
            width=200, height=40,
            text="返回主菜单",
            font_size=20
        )
        menu_button.on_click(self._return_to_menu)
        game_over_panel.add_child(menu_button)
        
        self.game_over_components.append(game_over_panel)
        
        self.victory_components: List[UIComponent] = []
        victory_panel = Panel(
            x=SCREEN_WIDTH // 2 - 300, y=SCREEN_HEIGHT // 2 - 250,
            width=600, height=500,
            bg_color=(20, 40, 20, 250)
        )
        
        victory_title = Label(
            x=20, y=20,
            text="恭喜通关！",
            font_size=36,
            color=GREEN
        )
        victory_panel.add_child(victory_title)
        
        self.victory_stats_label = Label(
            x=30, y=80,
            text="",
            font_size=18,
            color=WHITE
        )
        victory_panel.add_child(self.victory_stats_label)
        
        victory_restart = Button(
            x=200, y=400,
            width=200, height=50,
            text="再来一局",
            font_size=24
        )
        victory_restart.on_click(self._start_new_game)
        victory_panel.add_child(victory_restart)
        
        victory_menu = Button(
            x=200, y=460,
            width=200, height=40,
            text="返回主菜单",
            font_size=20
        )
        victory_menu.on_click(self._return_to_menu)
        victory_panel.add_child(victory_menu)
        
        self.victory_components.append(victory_panel)
    
    def _start_new_game(self) -> None:
        """
        开始新游戏
        """
        clear_cache()
        
        self.player = Player(name="勇者")
        self.current_floor = 1
        
        start_item = Item.create_from_template("health_potion", 1)
        self.player.add_item(start_item, 3)
        
        start_item2 = Item.create_from_template("mana_potion", 1)
        self.player.add_item(start_item2, 2)
        
        self._generate_floor(self.current_floor)
        
        self._init_game_ui()
        self._init_combat_ui()
        self._init_inventory_ui()
        self._init_game_over_ui()
        
        self.message_system.clear_all()
        self.message_system.important("欢迎来到地牢冒险！")
        self.message_system.info("使用方向键或WASD移动。")
        self.message_system.info("找到楼梯前往下一层！")
        
        self.state = GAME_STATES["PLAYING"]
        self.show_help_screen = False
    
    def _generate_floor(self, floor: int) -> None:
        """
        生成指定楼层
        
        Args:
            floor: 楼层号
        """
        difficulty = "normal"
        if floor >= 4:
            difficulty = "hard"
        
        generator = DungeonGenerator(floor, difficulty)
        self.game_map, self.monsters, self.items, self.chests = generator.generate()
        
        start_pos = self.game_map.player_start_pos
        if self.player:
            self.player.x = start_pos[0]
            self.player.y = start_pos[1]
            self.player.current_floor = floor
        
        self.current_floor = floor
        
        self.game_map.compute_fov(self.player.x, self.player.y)
        
        self.message_system.info(f"你来到了第 {floor} 层地牢。")
        
        if floor == self.max_floor:
            self.message_system.important("这是最后一层！找到楼梯完成通关！")
    
    def _go_to_next_floor(self) -> None:
        """
        前往下一层
        """
        if self.current_floor >= self.max_floor:
            self._show_victory()
            return
        
        next_floor = self.current_floor + 1
        self._generate_floor(next_floor)
        
        self.message_system.important(f"你来到了第 {next_floor} 层！")
    
    def _show_help(self) -> None:
        """
        显示帮助界面
        """
        self.show_help_screen = True
    
    def _hide_help(self) -> None:
        """
        隐藏帮助界面
        """
        self.show_help_screen = False
    
    def _quit_game(self) -> None:
        """
        退出游戏
        """
        self.running = False
    
    def _return_to_menu(self) -> None:
        """
        返回主菜单
        """
        self.state = GAME_STATES["MENU"]
        self.show_help_screen = False
    
    def _show_inventory(self) -> None:
        """
        显示背包
        """
        if self.state != GAME_STATES["INVENTORY"]:
            self._state_before_inventory = self.state
            self.state = GAME_STATES["INVENTORY"]
            self._update_inventory_display()
    
    def _hide_inventory(self) -> None:
        """
        隐藏背包
        """
        if hasattr(self, '_state_before_inventory') and self._state_before_inventory:
            previous = self._state_before_inventory
            
            if previous == GAME_STATES["BATTLE"]:
                if self.combat_system and self.combat_system.is_active:
                    self.state = GAME_STATES["BATTLE"]
                else:
                    self.state = GAME_STATES["PLAYING"]
            elif previous == GAME_STATES["INVENTORY"]:
                self.state = GAME_STATES["PLAYING"]
            elif previous in (GAME_STATES["PLAYING"], GAME_STATES["PAUSED"]):
                self.state = GAME_STATES["PLAYING"]
            else:
                self.state = GAME_STATES["PLAYING"]
        else:
            self.state = GAME_STATES["PLAYING"]
        
        self._state_before_inventory = None
    
    def _show_inventory_combat(self) -> None:
        """
        战斗中显示背包
        """
        self._show_inventory()
    
    def _update_inventory_display(self) -> None:
        """
        更新背包显示
        """
        for btn in getattr(self, 'inventory_slot_buttons', []):
            if btn in self.inventory_panel.children:
                self.inventory_panel.children.remove(btn)
        self.inventory_slot_buttons = []
        
        if not self.player:
            return
        
        slots_per_row = 5
        slot_size = 60
        start_x = 30
        start_y = 70
        
        for i, item_stack in enumerate(self.player.inventory[:20]):
            row = i // slots_per_row
            col = i % slots_per_row
            
            x = start_x + col * (slot_size + 10)
            y = start_y + row * (slot_size + 10)
            
            btn = Button(
                x=x, y=y,
                width=slot_size, height=slot_size,
                text="",
                font_size=12
            )
            
            btn._item_stack = item_stack
            btn.on_click(lambda s=item_stack: self._use_inventory_item(s))
            btn._item_sprite = item_stack.item.sprite
            
            self.inventory_panel.add_child(btn)
            self.inventory_slot_buttons.append(btn)
    
    def _use_inventory_item(self, item_stack: ItemStack) -> None:
        """
        使用背包中的物品
        
        Args:
            item_stack: 物品栈
        """
        if not self.player:
            return
        
        if item_stack.item.type == "consumable":
            success, message = self.player.use_item(item_stack)
            
            if success:
                self.message_system.item(message)
            else:
                self.message_system.warning(message)
            
            self._update_inventory_display()
    
    def _start_combat(self, monster: Monster) -> None:
        """
        开始战斗
        
        Args:
            monster: 要战斗的怪物
        """
        if not self.player:
            return
        
        self.combat_system = CombatSystem()
        self.combat_system.set_callbacks(
            on_log=self._on_combat_log,
            on_turn=self._on_combat_turn,
            on_end=self._on_combat_end
        )
        
        self.combat_system.start_combat(self.player, monster)
        
        self._state_before_combat = self.state
        self.state = GAME_STATES["BATTLE"]
        
        for btn in self.combat_action_buttons:
            btn.set_enabled(True)
    
    def _on_combat_log(self, message: str) -> None:
        """
        战斗日志回调
        
        Args:
            message: 消息
        """
        self.message_system.combat(message)
    
    def _on_combat_turn(self, turn: str) -> None:
        """
        战斗回合回调
        
        Args:
            turn: 回合类型
        """
        is_player_turn = turn == "player"
        
        for btn in self.combat_action_buttons:
            btn.set_enabled(is_player_turn)
    
    def _on_combat_end(self, result: CombatResult) -> None:
        """
        战斗结束回调
        
        Args:
            result: 战斗结果
        """
        if result.player_won:
            self.message_system.success(f"战斗胜利！获得 {result.xp_gained} 经验和 {result.gold_gained} 金币！")
            
            if result.player_leveled:
                self.message_system.important(f"升级了！现在是等级 {self.player.level}！")
            
            if self.combat_system and self.combat_system.monster:
                if self.combat_system.monster in self.monsters:
                    self.monsters.remove(self.combat_system.monster)
        
        elif result.monster_won:
            self.message_system.error("你被击败了...")
            self._show_game_over()
            return
        
        elif result.fled:
            self.message_system.info("成功逃离了战斗！")
        
        current_inventory_state = self.state == GAME_STATES["INVENTORY"]
        
        if hasattr(self, '_state_before_combat') and self._state_before_combat:
            if current_inventory_state:
                self._state_before_inventory = self._state_before_combat
            else:
                self.state = self._state_before_combat
        else:
            if not current_inventory_state:
                self.state = GAME_STATES["PLAYING"]
        
        self.combat_system = None
    
    def _player_attack(self) -> None:
        """
        玩家攻击
        """
        if not self.combat_system:
            return
        
        result = self.combat_system.player_attack()
        
        if not result.get("success"):
            return
        
        self._update_ui()
        
        if self.combat_system and not self.combat_system.is_active:
            return
        
        if self.combat_system and self.combat_system.is_monster_turn():
            import pygame.time
            pygame.time.delay(500)
            self.combat_system.monster_turn()
            self._update_ui()
    
    def _player_defend(self) -> None:
        """
        玩家防御
        """
        if not self.combat_system:
            return
        
        result = self.combat_system.player_defend()
        
        if not result.get("success"):
            return
        
        if self.combat_system and self.combat_system.is_monster_turn():
            import pygame.time
            pygame.time.delay(500)
            self.combat_system.monster_turn()
            self._update_ui()
    
    def _player_try_flee(self) -> None:
        """
        玩家尝试逃跑
        """
        if not self.combat_system:
            return
        
        result = self.combat_system.player_try_flee()
        
        self._update_ui()
    
    def _show_game_over(self) -> None:
        """
        显示游戏结束界面
        """
        self.state = GAME_STATES["GAME_OVER"]
        
        if self.player:
            death_info = self.player.get_death_info()
            
            stats_text = (
                f"姓名: {death_info['name']}\n"
                f"等级: {death_info['level']}\n"
                f"到达楼层: {death_info['current_floor']}\n"
                f"击杀怪物: {death_info['monsters_killed']}\n"
                f"打开宝箱: {death_info['chests_opened']}\n"
                f"获得金币: {death_info['gold_earned']}\n"
            )
            
            self.game_over_stats_label.text = stats_text
            self.game_over_stats_label._update_text_surface()
    
    def _show_victory(self) -> None:
        """
        显示胜利界面
        """
        self.state = GAME_STATES["VICTORY"]
        
        if self.player:
            death_info = self.player.get_death_info()
            
            stats_text = (
                f"恭喜你完成了地牢冒险！\n\n"
                f"姓名: {death_info['name']}\n"
                f"最终等级: {death_info['level']}\n"
                f"击杀怪物: {death_info['monsters_killed']}\n"
                f"打开宝箱: {death_info['chests_opened']}\n"
                f"获得金币: {death_info['gold_earned']}\n\n"
                f"你是真正的勇者！"
            )
            
            self.victory_stats_label.text = stats_text
            self.victory_stats_label._update_text_surface()
    
    def _update_ui(self) -> None:
        """
        更新UI
        """
        if not self.player:
            return
        
        if hasattr(self, 'hp_bar'):
            self.hp_bar.max_value = self.player.max_hp
            self.hp_bar.current_value = self.player.hp
        
        if hasattr(self, 'status_name_label'):
            self.status_name_label.text = f"{self.player.name} Lv.{self.player.level}"
            self.status_name_label._update_text_surface()
        
        if hasattr(self, 'status_stats_label'):
            self.status_stats_label.text = f"ATK:{self.player.total_attack} DEF:{self.player.total_defense} 钥匙:{self.player.keys}"
            self.status_stats_label._update_text_surface()
        
        if hasattr(self, 'status_floor_label'):
            self.status_floor_label.text = f"第 {self.current_floor} 层 / {self.max_floor}"
            self.status_floor_label._update_text_surface()
        
        if hasattr(self, 'status_gold_label'):
            self.status_gold_label.text = f"金币: {self.player.gold}"
            self.status_gold_label._update_text_surface()
    
    def _handle_player_move(self, dx: int, dy: int) -> bool:
        """
        处理玩家移动
        
        Args:
            dx: X方向增量
            dy: Y方向增量
            
        Returns:
            是否移动成功
        """
        if not self.player or not self.game_map:
            return False
        
        new_x = self.player.x + dx
        new_y = self.player.y + dy
        
        for monster in self.monsters:
            if monster.is_alive and monster.x == new_x and monster.y == new_y:
                self._start_combat(monster)
                return True
        
        if self.game_map.is_walkable(new_x, new_y):
            self.player.move_to(new_x, new_y)
            
            if dx > 0:
                self.player.facing = "RIGHT"
            elif dx < 0:
                self.player.facing = "LEFT"
            elif dy > 0:
                self.player.facing = "DOWN"
            elif dy < 0:
                self.player.facing = "UP"
            
            self.game_map.compute_fov(new_x, new_y)
            
            self._check_pickup()
            self._check_chest()
            self._check_stairs()
            
            self._monsters_turn()
            
            return True
        
        return False
    
    def _monsters_turn(self) -> None:
        """
        执行怪物回合
        """
        if not self.player or not self.game_map:
            return
        
        for monster in self.monsters:
            if not monster.is_alive:
                continue
            
            if monster.distance_to(self.player) <= 10:
                result = monster.take_turn(self.player, self.game_map, self.monsters + [self.player])
                
                if result["action"] == "attack":
                    self.message_system.damage(f"{monster.name} 攻击了你，造成 {result['damage']} 点伤害！")
                    
                    if self.player.is_dead:
                        self._show_game_over()
                        return
    
    def _check_pickup(self) -> None:
        """
        检查是否拾取物品
        """
        if not self.player:
            return
        
        items_to_remove = []
        
        for i, item_stack in enumerate(self.items):
            if item_stack.item.x == self.player.x and item_stack.item.y == self.player.y:
                added, actual = self.player.add_item(item_stack.item, item_stack.count)
                
                if actual > 0:
                    self.message_system.item(f"拾取了 {item_stack.item.name} x{actual}！")
                    items_to_remove.append(i)
        
        for i in reversed(items_to_remove):
            del self.items[i]
    
    def _check_chest(self) -> None:
        """
        检查是否打开宝箱
        """
        if not self.player:
            return
        
        for chest in self.chests:
            if not chest.is_opened and chest.x == self.player.x and chest.y == self.player.y:
                if not chest.can_open(self.player):
                    if chest.is_locked:
                        self.message_system.warning("这个宝箱被锁住了，需要钥匙！")
                    continue
                
                result = chest.open(self.player)
                
                if result["success"]:
                    self.message_system.success(result["message"])
                    self.player.chests_opened += 1
    
    def _check_stairs(self) -> None:
        """
        检查是否到楼梯
        """
        if not self.player or not self.game_map:
            return
        
        tile = self.game_map.get_tile(self.player.x, self.player.y)
        
        if tile == TILE_TYPES["stairs_down"]:
            self.message_system.important("找到了向下的楼梯！按空格键下楼。")
    
    def _go_down_stairs(self) -> None:
        """
        下楼梯
        """
        if not self.player or not self.game_map:
            return
        
        tile = self.game_map.get_tile(self.player.x, self.player.y)
        
        if tile == TILE_TYPES["stairs_down"]:
            self._go_to_next_floor()
        else:
            self.message_system.info("这里没有楼梯。")
    
    def _handle_events(self) -> None:
        """
        处理事件
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if self.state == GAME_STATES["MENU"]:
                for component in self.menu_components:
                    component.handle_event(event)
                
                for component in self.help_components:
                    component.handle_event(event)
            
            elif self.state in (GAME_STATES["PLAYING"], GAME_STATES["PAUSED"]):
                if event.type == pygame.KEYDOWN:
                    if self.state == GAME_STATES["PLAYING"]:
                        if event.key == pygame.K_ESCAPE:
                            self.state = GAME_STATES["PAUSED"]
                        elif event.key == pygame.K_i:
                            self._show_inventory()
                        elif event.key == pygame.K_SPACE:
                            self._go_down_stairs()
                        
                        elif event.key in (pygame.K_UP, pygame.K_w):
                            self._handle_player_move(0, -1)
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            self._handle_player_move(0, 1)
                        elif event.key in (pygame.K_LEFT, pygame.K_a):
                            self._handle_player_move(-1, 0)
                        elif event.key in (pygame.K_RIGHT, pygame.K_d):
                            self._handle_player_move(1, 0)
                    
                    elif self.state == GAME_STATES["PAUSED"]:
                        if event.key == pygame.K_ESCAPE:
                            self.state = GAME_STATES["PLAYING"]
                        elif event.key == pygame.K_m:
                            self._return_to_menu()
                
                for component in self.game_ui_components:
                    component.handle_event(event)
            
            elif self.state == GAME_STATES["BATTLE"]:
                for component in self.combat_ui_components:
                    component.handle_event(event)
            
            elif self.state == GAME_STATES["INVENTORY"]:
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_i):
                        self._hide_inventory()
                
                for component in self.inventory_ui_components:
                    component.handle_event(event)
            
            elif self.state == GAME_STATES["GAME_OVER"]:
                for component in self.game_over_components:
                    component.handle_event(event)
            
            elif self.state == GAME_STATES["VICTORY"]:
                for component in self.victory_components:
                    component.handle_event(event)
    
    def _update(self, dt: float) -> None:
        """
        更新游戏
        
        Args:
            dt: 时间增量
        """
        self._update_ui()
        
        if self.player and self.game_map:
            self.camera.follow(
                self.player.x, self.player.y,
                self.game_map.width, self.game_map.height
            )
    
    def _draw(self) -> None:
        """
        绘制游戏
        """
        self.screen.fill(BLACK)
        
        if self.state == GAME_STATES["MENU"]:
            self._draw_background()
            
            for component in self.menu_components:
                component.draw(self.screen)
            
            if self.show_help_screen:
                for component in self.help_components:
                    component.draw(self.screen)
        
        elif self.state in (GAME_STATES["PLAYING"], GAME_STATES["BATTLE"], 
                           GAME_STATES["INVENTORY"], GAME_STATES["PAUSED"]):
            offset_x, offset_y = self.camera.get_offset()
            
            if self.game_map:
                self.game_map.draw(self.screen, offset_x, offset_y)
            
            for item_stack in self.items:
                item = item_stack.item
                if self.game_map and self.game_map.is_visible(item.x, item.y):
                    px = item.x * TILE_SIZE - offset_x
                    py = item.y * TILE_SIZE - offset_y
                    if item.sprite:
                        item_sprite = pygame.transform.scale(item.sprite, (TILE_SIZE, TILE_SIZE))
                        self.screen.blit(item_sprite, (px, py))
            
            for chest in self.chests:
                if self.game_map and self.game_map.is_visible(chest.x, chest.y):
                    chest.draw(self.screen, offset_x, offset_y)
            
            for monster in self.monsters:
                if monster.is_alive and self.game_map and self.game_map.is_visible(monster.x, monster.y):
                    monster.draw(self.screen, offset_x, offset_y, show_health_bar=True)
            
            if self.player:
                self.player.draw(self.screen, offset_x, offset_y)
            
            for component in self.game_ui_components:
                component.draw(self.screen)
            
            msg_x = 10
            msg_y = SCREEN_HEIGHT - 140
            msg_width = 400
            msg_height = 130
            self.message_system.draw(self.screen, msg_x, msg_y, msg_width, msg_height)
            
            if self.state == GAME_STATES["BATTLE"]:
                self._draw_combat_info()
                
                for component in self.combat_ui_components:
                    component.draw(self.screen)
            
            if self.state == GAME_STATES["INVENTORY"]:
                for component in self.inventory_ui_components:
                    component.draw(self.screen)
            
            if self.state == GAME_STATES["PAUSED"]:
                self._draw_pause_overlay()
        
        elif self.state == GAME_STATES["GAME_OVER"]:
            self._draw_background()
            for component in self.game_over_components:
                component.draw(self.screen)
        
        elif self.state == GAME_STATES["VICTORY"]:
            self._draw_background()
            for component in self.victory_components:
                component.draw(self.screen)
        
        pygame.display.flip()
    
    def _draw_background(self) -> None:
        """
        绘制背景
        """
        bg_rect = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        pygame.draw.rect(self.screen, (20, 20, 40), bg_rect)
        
        for x in range(0, SCREEN_WIDTH, 40):
            for y in range(0, SCREEN_HEIGHT, 40):
                if (x + y) % 80 == 0:
                    rect = pygame.Rect(x, y, 40, 40)
                    pygame.draw.rect(self.screen, (25, 25, 45), rect)
    
    def _draw_combat_info(self) -> None:
        """
        绘制战斗信息
        """
        if not self.combat_system:
            return
        
        info = self.combat_system.get_combat_info()
        
        if "monster" in info:
            monster = info["monster"]
            monster_name = monster.get("name", "怪物")
            monster_hp = monster.get("hp", 0)
            monster_max_hp = monster.get("max_hp", 0)
            
            monster_bar = HealthBar(
                x=SCREEN_WIDTH - 220, y=50,
                width=200, height=20,
                max_value=monster_max_hp,
                current_value=monster_hp,
                show_text=True
            )
            monster_bar.empty_color = (60, 40, 40)
            monster_bar.draw(self.screen)
            
            name_label = Label(
                x=SCREEN_WIDTH - 220, y=25,
                text=monster_name,
                font_size=18,
                color=RED
            )
            name_label.draw(self.screen)
    
    def _draw_pause_overlay(self) -> None:
        """
        绘制暂停覆盖层
        """
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        pause_label = Label(
            x=SCREEN_WIDTH // 2 - 60, y=SCREEN_HEIGHT // 2 - 80,
            text="游戏暂停",
            font_size=36,
            color=WHITE
        )
        pause_label.draw(self.screen)
        
        resume_label = Label(
            x=SCREEN_WIDTH // 2 - 120, y=SCREEN_HEIGHT // 2 - 10,
            text="按 ESC 继续游戏",
            font_size=20,
            color=GRAY
        )
        resume_label.draw(self.screen)
        
        menu_label = Label(
            x=SCREEN_WIDTH // 2 - 100, y=SCREEN_HEIGHT // 2 + 30,
            text="按 M 返回主菜单",
            font_size=20,
            color=GRAY
        )
        menu_label.draw(self.screen)
    
    def run(self) -> None:
        """
        运行游戏主循环
        """
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            self._handle_events()
            self._update(dt)
            self._draw()
        
        pygame.quit()
        sys.exit()


def main():
    """
    主函数
    """
    game = DungeonGame()
    game.run()


if __name__ == "__main__":
    main()
