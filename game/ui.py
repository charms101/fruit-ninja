# game/ui.py

import pygame
import math
import random
from game.constants import WIDTH, HEIGHT, BG_GREEN, SHADOW_GREEN, WHITE, RED, ORANGE

class FontCache:
    def __init__(self):
        self.fonts = {}

    def get_font(self, size, is_bold=True):
        key = (size, is_bold)
        if key not in self.fonts:
            # Try macOS standard cartoonish fonts first
            font_names = ["Trebuchet MS", "Helvetica Neue", "Helvetica", "Arial", None]
            for name in font_names:
                try:
                    font = pygame.font.SysFont(name, size, bold=is_bold)
                    self.fonts[key] = font
                    break
                except Exception:
                    continue
            if key not in self.fonts:
                self.fonts[key] = pygame.font.Font(None, size)
        return self.fonts[key]


class Button:
    def __init__(self, text, x, y, width, height, normal_color, hover_color, font_size=32):
        self.text = text
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.normal_color = normal_color
        self.hover_color = hover_color
        self.font_size = font_size
        
        self.current_scale = 1.0
        self.target_scale = 1.0
        self.rect = pygame.Rect(x - width//2, y - height//2, width, height)

    def update(self, blade_pos):
        """Updates hover state and scaling animation."""
        is_hovered = False
        if blade_pos is not None:
            is_hovered = self.rect.collidepoint(blade_pos)
            
        if is_hovered:
            self.target_scale = 1.1  # Zoom in slightly when hovered
        else:
            self.target_scale = 1.0
            
        # Smooth interpolation of scale
        self.current_scale += (self.target_scale - self.current_scale) * 0.2

    def check_click(self, blade_pos, swipe_speed):
        """Checks if a quick swipe passes through the button."""
        if blade_pos is not None and swipe_speed > 5.0:
            return self.rect.collidepoint(blade_pos)
        return False

    def draw(self, screen, font_cache):
        # Scale dimensions
        w = int(self.width * self.current_scale)
        h = int(self.height * self.current_scale)
        rect = pygame.Rect(self.x - w//2, self.y - h//2, w, h)
        
        # Color based on hover
        is_hovered = self.current_scale > 1.01
        color = self.hover_color if is_hovered else self.normal_color
        
        # Draw button box with thick outline (no gradients)
        pygame.draw.rect(screen, color, rect, border_radius=12)
        pygame.draw.rect(screen, WHITE, rect, 4, border_radius=12)
        
        # Draw text inside (centered)
        font = font_cache.get_font(int(self.font_size * self.current_scale), is_bold=True)
        text_surf = font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=(self.x, self.y))
        screen.blit(text_surf, text_rect.topleft)


class UI:
    def __init__(self, sprites_cache):
        self.font_cache = FontCache()
        self.sprites_cache = sprites_cache
        self.bg_surface = None
        self.game_over_scale = 0.0
        
        # Generate background surface once
        self._generate_static_background()

    def _generate_static_background(self):
        """Draws the solid green background with faint rotated mini fruits."""
        self.bg_surface = pygame.Surface((WIDTH, HEIGHT))
        self.bg_surface.fill(BG_GREEN)
        
        # List of fruits to draw in background
        fruit_types = ["apple", "watermelon", "orange", "strawberry", "banana"]
        
        # Scatter small faded fruit shapes
        random.seed(42) # Deterministic scatter
        for _ in range(24):
            f_type = random.choice(fruit_types)
            sprite = self.sprites_cache.get(f_type)
            if sprite:
                # Resize and apply alpha transparency
                size = random.randint(30, 48)
                scaled_sprite = pygame.transform.scale(sprite, (size, size))
                
                # Faded alpha: copy and apply surface alpha scaling
                faded_sprite = scaled_sprite.copy()
                faded_sprite.set_alpha(30)
                
                # Rotate randomly
                rotated_sprite = pygame.transform.rotate(faded_sprite, random.randint(0, 360))
                
                # Position randomly
                rx = random.randint(50, WIDTH - 50)
                ry = random.randint(50, HEIGHT - 50)
                
                self.bg_surface.blit(rotated_sprite, rotated_sprite.get_rect(center=(rx, ry)))
        random.seed() # Reset seed

    def draw_background(self, screen, offset_x=0, offset_y=0):
        """Draws the static background surface, supporting camera shake offsets."""
        screen.blit(self.bg_surface, (offset_x, offset_y))

    def draw_text_with_shadow(self, screen, text, size, color, x, y, align="center"):
        """Draws text with a thick flat cartoon-style drop shadow."""
        font = self.font_cache.get_font(size, is_bold=True)
        
        # Shadow offset is proportional to size
        shadow_offset = max(2, size // 15)
        
        # Shadow
        shadow_surf = font.render(text, True, SHADOW_GREEN)
        shadow_rect = shadow_surf.get_rect()
        # Main text
        main_surf = font.render(text, True, color)
        main_rect = main_surf.get_rect()
        
        if align == "center":
            shadow_rect.center = (x + shadow_offset, y + shadow_offset)
            main_rect.center = (x, y)
        elif align == "left":
            shadow_rect.topleft = (x + shadow_offset, y + shadow_offset)
            main_rect.topleft = (x, y)
        elif align == "right":
            shadow_rect.topright = (x + shadow_offset, y + shadow_offset)
            main_rect.topright = (x, y)
            
        screen.blit(shadow_surf, shadow_rect.topleft)
        screen.blit(main_surf, main_rect.topleft)

    def draw_menu_title(self, screen):
        """Draws the main bouncing menu title."""
        ticks = pygame.time.get_ticks()
        # Smooth cartoon bounce using sine wave
        bounce_y = int(HEIGHT // 4 + math.sin(ticks * 0.005) * 15)
        self.draw_text_with_shadow(screen, "FRUIT NINJA", 90, WHITE, WIDTH // 2, bounce_y)

    def draw_hud(self, screen, score, lives, game_mode, time_left=None):
        """Draws the overlay HUD (Score, Lives, and Timer)."""
        # Score in top-left
        self.draw_text_with_shadow(screen, f"SCORE: {score}", 38, WHITE, 30, 35, align="left")
        
        # Mode display top-center
        mode_text = game_mode.upper() + " MODE"
        self.draw_text_with_shadow(screen, mode_text, 26, WHITE, WIDTH // 2, 35)

        # Lives in top-right (Hearts) for Classic Mode
        if game_mode == "classic":
            heart_start_x = WIDTH - 40
            for i in range(3):
                x = heart_start_x - i * 35
                y = 35
                # Draw heart container (faded if lost)
                is_alive = i < lives
                color = RED if is_alive else (100, 100, 100)
                self.draw_heart(screen, x, y, size=24, color=color)

        # Time remaining for Arcade Mode
        if game_mode == "arcade" and time_left is not None:
            time_str = f"TIME: {int(time_left)}s"
            # Turns red if low time
            color = RED if time_left < 10 else WHITE
            self.draw_text_with_shadow(screen, time_str, 38, color, WIDTH - 150, 35, align="right")

    def draw_heart(self, screen, x, y, size=24, color=RED):
        """Draws a vector heart shape directly in Pygame."""
        r = size // 4
        # Draw two circles for the arches of the heart
        pygame.draw.circle(screen, color, (x - r, y - r//2), r)
        pygame.draw.circle(screen, color, (x + r, y - r//2), r)
        # Draw the downward triangle
        pygame.draw.polygon(screen, color, [
            (x - 2 * r, y - r//2),
            (x + 2 * r, y - r//2),
            (x, y + 2 * r)
        ])
        # White accent highlight for cartoon style
        if color == RED:
            pygame.draw.circle(screen, WHITE, (x - r - 2, y - r - 1), 2)

    def reset_game_over_animation(self):
        self.game_over_scale = 0.0

    def draw_game_over_modal(self, screen, final_score, restart_btn, menu_btn):
        """Draws a centering Game Over modal with a premium scale-in transition."""
        # Scale-in interpolation (ease-out cubic)
        if self.game_over_scale < 1.0:
            self.game_over_scale += 0.05
            if self.game_over_scale > 1.0:
                self.game_over_scale = 1.0
                
        s = self.game_over_scale
        # Ease out formula
        scale = 1.0 - (1.0 - s)**3
        
        modal_w, modal_h = 500, 380
        scaled_w = int(modal_w * scale)
        scaled_h = int(modal_h * scale)
        
        if scaled_w > 10 and scaled_h > 10:
            # Create a temporary surface to draw the modal elements at full resolution,
            # then transform scale it for a perfect zoom-in effect.
            modal_surf = pygame.Surface((modal_w, modal_h), pygame.SRCALPHA)
            
            # Modal dark green cartoon box
            rect = pygame.Rect(0, 0, modal_w, modal_h)
            pygame.draw.rect(modal_surf, SHADOW_GREEN, rect, border_radius=20)
            pygame.draw.rect(modal_surf, WHITE, rect, 6, border_radius=20)
            
            # Draw game over elements onto modal surface
            font_title = self.font_cache.get_font(48, is_bold=True)
            font_score = self.font_cache.get_font(32, is_bold=True)
            
            # Text shadows
            title_shadow = font_title.render("GAME OVER", True, (40, 75, 45))
            title_text = font_title.render("GAME OVER", True, RED)
            score_shadow = font_score.render(f"FINAL SCORE: {final_score}", True, (40, 75, 45))
            score_text = font_score.render(f"FINAL SCORE: {final_score}", True, WHITE)
            
            # Blit titles (centered on modal)
            modal_surf.blit(title_shadow, (modal_w//2 - title_text.get_width()//2 + 3, 40 + 3))
            modal_surf.blit(title_text, (modal_w//2 - title_text.get_width()//2, 40))
            
            modal_surf.blit(score_shadow, (modal_w//2 - score_text.get_width()//2 + 2, 120 + 2))
            modal_surf.blit(score_text, (modal_w//2 - score_text.get_width()//2, 120))
            
            # Scale and blit the modal surface to screen
            scaled_modal = pygame.transform.scale(modal_surf, (scaled_w, scaled_h))
            screen.blit(scaled_modal, scaled_modal.get_rect(center=(WIDTH//2, HEIGHT//2)))
            
            # Buttons are handled and updated independently in screen coords,
            # but only drawn when scale-in is mostly complete (to avoid layout mismatch)
            if scale > 0.85:
                restart_btn.draw(screen, self.font_cache)
                menu_btn.draw(screen, self.font_cache)
