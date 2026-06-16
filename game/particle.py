# game/particle.py

import pygame
import random
import math
from game.constants import WHITE, GRAVITY

class Particle:
    def __init__(self, x, y, vx, vy, color, radius, life, gravity_affected=True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.radius = radius
        self.life = life
        self.max_life = life
        self.gravity_affected = gravity_affected
        self.current_radius = radius

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.gravity_affected:
            self.vy += GRAVITY
        self.life -= 1
        # Shrink over time
        ratio = max(0.0, self.life / self.max_life)
        self.current_radius = max(1, int(self.radius * ratio))

    def draw(self, screen):
        if self.life > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.current_radius)

class FloatingText:
    def __init__(self, x, y, text, color, font_size=28, is_bold=True):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font_size = font_size
        self.is_bold = is_bold
        self.vy = -1.8  # Speed at which it floats up
        self.life = 45  # Lifetime in frames
        self.max_life = 45

    def update(self):
        self.y += self.vy
        self.life -= 1

    def draw(self, screen, font_cache):
        if self.life <= 0:
            return
        
        # Calculate fade alpha
        alpha = int(255 * (self.life / self.max_life))
        font = font_cache.get_font(self.font_size, self.is_bold)
        
        # Shadow
        shadow_surf = font.render(self.text, True, (40, 40, 40)).convert_alpha()
        shadow_surf.set_alpha(int(alpha * 0.5))
        screen.blit(shadow_surf, (self.x + 2 - shadow_surf.get_width()//2, self.y + 2 - shadow_surf.get_height()//2))

        # Main text
        text_surf = font.render(self.text, True, self.color).convert_alpha()
        text_surf.set_alpha(alpha)
        screen.blit(text_surf, (self.x - text_surf.get_width()//2, self.y - text_surf.get_height()//2))


class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.floating_texts = []

    def spawn_juice(self, x, y, color, count=15):
        """Creates juice splash particles when a fruit is sliced."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3.0, 8.0)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 2.0  # Slight initial upward burst
            radius = random.randint(3, 7)
            life = random.randint(20, 35)
            self.particles.append(Particle(x, y, vx, vy, color, radius, life, gravity_affected=True))

    def spawn_spark(self, x, y, count=3):
        """Creates fuse sparks for active bombs."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.0, 3.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            radius = random.randint(2, 4)
            life = random.randint(8, 15)
            # Yellow / orange sparks
            color = random.choice([(255, 167, 38), (255, 235, 59), (255, 255, 255)])
            self.particles.append(Particle(x, y, vx, vy, color, radius, life, gravity_affected=False))

    def spawn_explosion(self, x, y, count=40):
        """Creates a massive particle explosion when a bomb is detonated."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(4.0, 15.0)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 3.0
            radius = random.randint(4, 12)
            life = random.randint(30, 60)
            # Explosion colors (red, orange, yellow, grey smoke)
            color = random.choice([
                (255, 82, 82),   # Pinkish red
                (255, 167, 38),  # Orange
                (255, 235, 59),  # Yellow
                (100, 100, 100)  # Smoke
            ])
            self.particles.append(Particle(x, y, vx, vy, color, radius, life, gravity_affected=True))

    def spawn_text(self, x, y, text, color=WHITE, font_size=28, is_bold=True):
        """Creates a floating score popup text."""
        self.floating_texts.append(FloatingText(x, y, text, color, font_size, is_bold))

    def update(self):
        """Updates all particles and floating texts, removing dead ones."""
        # Update particles
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

        # Update floating texts
        for ft in self.floating_texts:
            ft.update()
        self.floating_texts = [ft for ft in self.floating_texts if ft.life > 0]

    def draw(self, screen, font_cache):
        """Draws all particles and floating texts on the screen."""
        # Draw particles
        for p in self.particles:
            p.draw(screen)

        # Draw floating texts
        for ft in self.floating_texts:
            ft.draw(screen, font_cache)
            
    def clear(self):
        """Clears all active particles and texts."""
        self.particles.clear()
        self.floating_texts.clear()
