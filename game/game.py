# game/game.py

import pygame
import random
import os
import math
from game.constants import WIDTH, HEIGHT, SWIPE_THRESHOLD, FRUIT_TYPES, SPAWN_INTERVALS, WHITE, RED
from game.fruit import Fruit
from game.bomb import Bomb
from game.particle import ParticleSystem
from game.ui import UI, Button
from game.sound_manager import SoundManager

class GameEngine:
    def __init__(self, hand_tracker):
        self.tracker = hand_tracker
        self.sound = SoundManager()
        
        # Sprite cache initialization
        self.sprites_cache = {}
        self.load_sprites()
        
        self.ui = UI(self.sprites_cache)
        self.particles = ParticleSystem()
        
        # State machine: 'menu', 'instructions', 'classic', 'zen', 'arcade', 'game_over'
        self.state = 'menu'
        self.game_mode = 'classic' # active mode
        
        # Game entities lists
        self.fruits = []
        self.halves = []
        self.bombs = []
        
        # Gameplay variables
        self.score = 0
        self.lives = 3
        self.time_left = 0.0
        self.difficulty = 'easy'
        self.spawn_timer = 0.0
        
        # Camera shake
        self.shake_duration = 0
        self.shake_amplitude = 0
        self.shake_offset_x = 0
        self.shake_offset_y = 0
        
        # UI Buttons
        self.menu_buttons = [
            Button("CLASSIC MODE", WIDTH // 2, HEIGHT // 2 - 60, 280, 50, (229, 57, 53), (244, 67, 54)),
            Button("ZEN MODE", WIDTH // 2, HEIGHT // 2 + 10, 280, 50, (30, 136, 229), (33, 150, 243)),
            Button("ARCADE MODE", WIDTH // 2, HEIGHT // 2 + 80, 280, 50, (251, 140, 0), (255, 152, 0)),
            Button("INSTRUCTIONS", WIDTH // 2, HEIGHT // 2 + 150, 280, 50, (67, 160, 71), (76, 175, 80)),
            Button("QUIT GAME", WIDTH // 2, HEIGHT // 2 + 220, 280, 50, (117, 117, 117), (158, 158, 158))
        ]
        
        self.instructions_back_btn = Button("BACK TO MENU", WIDTH // 2, HEIGHT - 100, 260, 50, (229, 57, 53), (244, 67, 54))
        
        # Game Over buttons
        self.restart_btn = Button("PLAY AGAIN", WIDTH // 2 - 110, HEIGHT // 2 + 80, 180, 45, (67, 160, 71), (76, 175, 80), font_size=26)
        self.menu_btn = Button("MAIN MENU", WIDTH // 2 + 110, HEIGHT // 2 + 80, 180, 45, (229, 57, 53), (244, 67, 54), font_size=26)

    def load_sprites(self):
        """Pre-loads all visual sprites into memory."""
        sprite_names = [
            "apple", "apple_half_a", "apple_half_b",
            "watermelon", "watermelon_half_a", "watermelon_half_b",
            "orange", "orange_half_a", "orange_half_b",
            "strawberry", "strawberry_half_a", "strawberry_half_b",
            "banana", "banana_half_a", "banana_half_b",
            "pineapple", "pineapple_half_a", "pineapple_half_b",
            "dragonfruit", "dragonfruit_half_a", "dragonfruit_half_b",
            "kiwi", "kiwi_half_a", "kiwi_half_b",
            "blueberry", "blueberry_half_a", "blueberry_half_b",
            "melon", "melon_half_a", "melon_half_b",
            "peach", "peach_half_a", "peach_half_b",
            "bomb", "spark"
        ]
        
        for name in sprite_names:
            file_path = f"assets/fruits/{name}.png"
            if os.path.exists(file_path):
                try:
                    self.sprites_cache[name] = pygame.image.load(file_path).convert_alpha()
                except Exception as e:
                    print(f"WARNING: Error loading sprite '{name}' from {file_path} ({e})")
            else:
                print(f"WARNING: Sprite '{file_path}' does not exist.")

    def trigger_camera_shake(self, duration, amplitude):
        """Sets parameters for camera shake offset calculations."""
        self.shake_duration = duration
        self.shake_amplitude = amplitude

    def start_game(self, mode):
        """Initializes game variables for a fresh gameplay run."""
        self.state = mode
        self.game_mode = mode
        self.score = 0
        self.lives = 3
        self.fruits.clear()
        self.halves.clear()
        self.bombs.clear()
        self.particles.clear()
        self.spawn_timer = 0.0
        self.difficulty = 'easy'
        self.game_time = 0.0
        self.bomb_timer = 0.0
        self.next_bomb_interval = random.uniform(10.0, 20.0)
        
        if mode == 'arcade':
            self.time_left = 60.0  # 60 seconds timer
        elif mode == 'zen':
            self.time_left = 90.0  # 90 seconds timer

    def update(self, dt, events=[]):
        """Main update coordinator calling state-specific loops."""
        # 1. Update hand tracking coordinates
        self.tracker.update()
        blade_pos = self.tracker.get_finger_position()
        swipe_speed = self.tracker.get_swipe_speed()
        
        # Check for standard mouse click down events
        mouse_clicked = False
        mouse_pos = None
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked = True
                mouse_pos = event.pos
        
        # Handle camera shake decaying
        if self.shake_duration > 0:
            self.shake_offset_x = random.randint(-self.shake_amplitude, self.shake_amplitude)
            self.shake_offset_y = random.randint(-self.shake_amplitude, self.shake_amplitude)
            self.shake_duration -= 1
        else:
            self.shake_offset_x = 0
            self.shake_offset_y = 0
            
        if self.state == 'menu':
            # Update buttons hover states (use mouse pos as fallback so buttons hover nicely)
            current_pointer_pos = blade_pos if blade_pos is not None else pygame.mouse.get_pos()
            for btn in self.menu_buttons:
                btn.update(current_pointer_pos)
                
            # Check for click or swipe select
            if mouse_clicked and mouse_pos is not None:
                for btn in self.menu_buttons:
                    if btn.rect.collidepoint(mouse_pos):
                        self._handle_menu_button(btn)
                        break
            elif blade_pos is not None and swipe_speed > 4.0:
                for btn in self.menu_buttons:
                    if btn.check_click(blade_pos, swipe_speed):
                        self._handle_menu_button(btn)
                        break
                            
        elif self.state == 'instructions':
            current_pointer_pos = blade_pos if blade_pos is not None else pygame.mouse.get_pos()
            self.instructions_back_btn.update(current_pointer_pos)
            
            clicked = False
            if mouse_clicked and mouse_pos is not None:
                clicked = self.instructions_back_btn.rect.collidepoint(mouse_pos)
            elif blade_pos is not None and swipe_speed > 4.0:
                clicked = self.instructions_back_btn.check_click(blade_pos, swipe_speed)
                
            if clicked:
                self.sound.play("click")
                self.state = 'menu'
                
        elif self.state in ['classic', 'zen', 'arcade']:
            self._update_gameplay(dt, blade_pos, swipe_speed)
            
        elif self.state == 'game_over':
            current_pointer_pos = blade_pos if blade_pos is not None else pygame.mouse.get_pos()
            self.restart_btn.update(current_pointer_pos)
            self.menu_btn.update(current_pointer_pos)
            
            clicked_btn = None
            if mouse_clicked and mouse_pos is not None:
                if self.restart_btn.rect.collidepoint(mouse_pos):
                    clicked_btn = self.restart_btn
                elif self.menu_btn.rect.collidepoint(mouse_pos):
                    clicked_btn = self.menu_btn
            elif blade_pos is not None and swipe_speed > 4.0:
                if self.restart_btn.check_click(blade_pos, swipe_speed):
                    clicked_btn = self.restart_btn
                elif self.menu_btn.check_click(blade_pos, swipe_speed):
                    clicked_btn = self.menu_btn
                    
            if clicked_btn:
                self.sound.play("click")
                if clicked_btn == self.restart_btn:
                    self.start_game(self.game_mode)
                elif clicked_btn == self.menu_btn:
                    self.state = 'menu'

    def _handle_menu_button(self, btn):
        """Triggers the corresponding action for menu buttons."""
        self.sound.play("click")
        if btn.text == "CLASSIC MODE":
            self.start_game("classic")
        elif btn.text == "ZEN MODE":
            self.start_game("zen")
        elif btn.text == "ARCADE MODE":
            self.start_game("arcade")
        elif btn.text == "INSTRUCTIONS":
            self.state = 'instructions'
        elif btn.text == "QUIT GAME":
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    def _update_gameplay(self, dt, blade_pos, swipe_speed):
        """Core active gameplay updates: physics, timers, combos, collision."""
        # Update Arcade/Zen timers
        if self.game_mode in ['arcade', 'zen']:
            self.time_left -= dt
            if self.time_left <= 0:
                self.time_left = 0
                self.state = 'game_over'
                self.ui.reset_game_over_animation()
                
        # Track elapsed gameplay time
        self.game_time += dt
        
        # Calculate progression factor (0.0 to 1.0 over 3 minutes)
        progression = min(1.0, self.game_time / 180.0)
        
        # Slowly decrease spawn_interval from 2.2 down to 0.8 seconds
        spawn_interval = 2.2 - 1.4 * progression
            
        # Spawn fruits
        self.spawn_timer += dt
        if self.spawn_timer >= spawn_interval:
            self.spawn_timer = 0.0
            self._spawn_entities(progression)
            
        # Regular bomb spawning (no bombs in Zen mode)
        if self.game_mode != 'zen':
            self.bomb_timer += dt
            if self.bomb_timer >= self.next_bomb_interval:
                self.bombs.append(Bomb(self.sprites_cache))
                self.bomb_timer = 0.0
                self.next_bomb_interval = random.uniform(10.0, 20.0)
            
        # Update fruits
        for fruit in self.fruits:
            fruit.update()
        
        # Check missed fruits (Classic mode only penalizes misses)
        for fruit in self.fruits:
            if fruit.check_out_of_bounds():
                if self.game_mode == 'classic':
                    self.lives -= 1
                    if self.lives <= 0:
                        self.lives = 0
                        self.state = 'game_over'
                        self.ui.reset_game_over_animation()
                        self.sound.play("explosion")
                        
        self.fruits = [f for f in self.fruits if not f.check_out_of_bounds()]
        
        # Update halves
        for h in self.halves:
            h.update()
        self.halves = [h for h in self.halves if not h.check_out_of_bounds()]
        
        # Update bombs and emit fuse sparks
        for bomb in self.bombs:
            bomb.update()
            # Spawn spark particles at fuse tip
            spark_x, spark_y = bomb.get_spark_position()
            self.particles.spawn_spark(spark_x, spark_y, count=1)
            
        # Check missed bombs
        self.bombs = [b for b in self.bombs if not b.check_out_of_bounds()]
        
        # Process collisions
        self._check_collisions(blade_pos, swipe_speed)
        
        # Update particle engines
        self.particles.update()

    def _spawn_entities(self, progression):
        """Randomly spawns groups of fruits based on progression rules."""
        # Density (fruit count) increases with time
        if progression < 0.15:
            # First 27 seconds: always spawn exactly 1 fruit
            num_spawns = 1
        elif progression < 0.45:
            # Up to 81 seconds: 1 or 2 fruits
            num_spawns = random.randint(1, 2)
        elif progression < 0.75:
            # Up to 135 seconds: 1, 2, or 3 fruits
            num_spawns = random.randint(1, 3)
        else:
            # After 135 seconds: 2 to 4 fruits
            num_spawns = random.randint(2, 4)
            
        fruit_types_list = list(FRUIT_TYPES.keys())
        
        for _ in range(num_spawns):
            # Spawn a fruit
            f_type = random.choice(fruit_types_list)
            self.fruits.append(Fruit(f_type, self.sprites_cache))

    def _check_line_circle_collision(self, p1, p2, cx, cy, radius):
        """Mathematical line-circle intersection check between blade segment and fruit radius."""
        x1, y1 = p1
        x2, y2 = p2
        
        # Vector segment AB
        dx = x2 - x1
        dy = y2 - y1
        
        # If segment points are practically identical, check point distance
        segment_len_sq = dx*dx + dy*dy
        if segment_len_sq == 0:
            dist = math.hypot(cx - x1, cy - y1)
            return dist <= radius
            
        # Project vector AP onto AB: t = ((P - A) . AB) / |AB|^2
        t = ((cx - x1) * dx + (cy - y1) * dy) / segment_len_sq
        t = max(0.0, min(1.0, t)) # Clamp to segment limits
        
        # Closest point on segment
        closest_x = x1 + t * dx
        closest_y = y1 + t * dy
        
        # Check if closest point is within radius
        dist = math.hypot(cx - closest_x, cy - closest_y)
        return dist <= radius

    def _check_collisions(self, blade_pos, swipe_speed):
        """Processes sword trail intersections against fruits and bombs."""
        if blade_pos is None or swipe_speed < SWIPE_THRESHOLD:
            return
            
        trail = self.tracker.get_trail()
        if len(trail) < 2:
            return
            
        p1 = trail[-2]
        p2 = trail[-1]
        
        sliced_fruits = []
        bomb_hit = None
        
        # 1. Check fruit collisions
        for fruit in self.fruits:
            if self._check_line_circle_collision(p1, p2, fruit.x, fruit.y, fruit.radius):
                sliced_fruits.append(fruit)
                
        # 2. Check bomb collisions
        for bomb in self.bombs:
            if self._check_line_circle_collision(p1, p2, bomb.x, bomb.y, bomb.radius):
                bomb_hit = bomb
                break
                
        # Process bomb hit
        if bomb_hit:
            self.bombs.remove(bomb_hit)
            self.sound.play("explosion")
            self.particles.spawn_explosion(bomb_hit.x, bomb_hit.y, count=45)
            self.trigger_camera_shake(35, 18)
            
            # Slicing a bomb ends the game immediately and returns to the main menu
            self.state = 'menu'
            return
            
        # Process fruit slices
        if not sliced_fruits:
            return
            
        # Combo tracking
        combo_count = len(sliced_fruits)
        combo_multiplier = 1
        if combo_count == 2:
            combo_multiplier = 2
        elif combo_count == 3:
            combo_multiplier = 3
        elif combo_count >= 4:
            combo_multiplier = 5
            
        # Add slices and generate splat details
        total_gained = 0
        avg_x = 0
        avg_y = 0
        
        for fruit in sliced_fruits:
            self.fruits.remove(fruit)
            total_gained += fruit.score_value
            avg_x += fruit.x
            avg_y += fruit.y
            
            # Sliced split physics halves
            half_a, half_b = fruit.slice(self.sprites_cache)
            self.halves.append(half_a)
            self.halves.append(half_b)
            
            # Splat sound & visual juice explosion
            self.sound.play("splat")
            self.sound.play("slice")
            self.particles.spawn_juice(fruit.x, fruit.y, fruit.color)
            
        avg_x = int(avg_x / combo_count)
        avg_y = int(avg_y / combo_count)
        
        # Apply score multiplier
        final_score_gained = total_gained * combo_multiplier
        self.score += final_score_gained
        
        # Trigger chimes and text overlays
        if combo_multiplier > 1:
            self.sound.play("combo")
            combo_text = f"COMBO x{combo_multiplier} (+{final_score_gained})"
            combo_color = (255, 235, 59) # Yellow combo text
            self.particles.spawn_text(avg_x, avg_y - 25, combo_text, combo_color, font_size=32)
            
            # Big combo (3+ fruits) triggers minor screen shake
            if combo_multiplier >= 3:
                self.trigger_camera_shake(12, 6)
        else:
            self.particles.spawn_text(avg_x, avg_y - 15, f"+{final_score_gained}", WHITE, font_size=26)

    def draw_trail(self, screen):
        """Draws the glowing sword trail with tapering width and alpha fading."""
        trail = self.tracker.get_trail()
        if len(trail) < 2:
            return
            
        trail_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        n_points = len(trail)
        
        for i in range(1, n_points):
            p1 = trail[i-1]
            p2 = trail[i]
            
            # Decay factor towards tail
            ratio = i / n_points
            
            # Widths decreases towards older points
            glow_thickness = int(14 * ratio)
            core_thickness = int(5 * ratio)
            
            if glow_thickness < 1:
                glow_thickness = 1
            if core_thickness < 1:
                core_thickness = 1
                
            # Transparent alpha decay
            alpha = int(220 * ratio)
            
            # Outer blueish glow trail
            glow_color = (255, 255, 255, int(alpha * 0.35))
            pygame.draw.line(trail_surf, glow_color, p1, p2, glow_thickness)
            
            # Inner white core line
            core_color = (255, 255, 255, alpha)
            pygame.draw.line(trail_surf, core_color, p1, p2, core_thickness)
            
        screen.blit(trail_surf, (0, 0))

    def render(self, screen):
        """Main rendering loop: draws active state graphics."""
        # Fill screen, supporting screen shake offset
        self.ui.draw_background(screen, self.shake_offset_x, self.shake_offset_y)
        
        if self.state == 'menu':
            self.ui.draw_menu_title(screen)
            for btn in self.menu_buttons:
                btn.draw(screen, self.ui.font_cache)
                
        elif self.state == 'instructions':
            self.ui.draw_text_with_shadow(screen, "INSTRUCTIONS", 56, WHITE, WIDTH // 2, 120)
            
            # Instruction texts
            inst_lines = [
                "Use your finger in front of the webcam to control the blade.",
                "Swipe quickly to slice floating fruits for points.",
                "Be careful: do NOT slice black BOMBS! Slicing them ends the game.",
                "In Classic Mode, missing floating fruits costs lives.",
                "In Zen Mode, relax: there are no bombs and no life limits (90 seconds).",
                "In Arcade Mode, slice as fast as you can in 60 seconds. Slicing bombs deducts points."
            ]
            
            start_y = 220
            for i, line in enumerate(inst_lines):
                self.ui.draw_text_with_shadow(screen, line, 24, WHITE, WIDTH // 2, start_y + i * 50)
                
            self.instructions_back_btn.draw(screen, self.ui.font_cache)
            
        elif self.state in ['classic', 'zen', 'arcade']:
            # 1. Draw fruit shadows on ground
            for f in self.fruits:
                f.draw_shadow(screen)
            for b in self.bombs:
                b.draw_shadow(screen)
                
            # 2. Draw sliced halves
            for h in self.halves:
                h.draw(screen)
                
            # 3. Draw active whole fruits & bombs
            for f in self.fruits:
                f.draw(screen)
            for b in self.bombs:
                b.draw(screen)
                
            # 4. Draw particle splashes
            self.particles.draw(screen, self.ui.font_cache)
            
            # 5. Draw camera Picture-in-Picture preview in bottom-left
            self.tracker.draw_landmarks(screen)
            
            # 6. Draw glowing blade trail
            self.draw_trail(screen)
            
            # 7. Draw HUD stats
            t_left = self.time_left if self.game_mode in ['arcade', 'zen'] else None
            self.ui.draw_hud(screen, self.score, self.lives, self.game_mode, t_left)
            
        elif self.state == 'game_over':
            # Keep showing the gameplay behind the modal (frozen or drifting)
            for h in self.halves:
                h.draw(screen)
            for f in self.fruits:
                f.draw(screen)
            for b in self.bombs:
                b.draw(screen)
            self.particles.draw(screen, self.ui.font_cache)
            
            # Draw camera preview so they can see themselves still
            self.tracker.draw_landmarks(screen)
            
            # Draw game over popups
            self.ui.draw_game_over_modal(screen, self.score, self.restart_btn, self.menu_btn)
