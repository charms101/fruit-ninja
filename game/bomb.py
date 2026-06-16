# game/bomb.py

import pygame
import random
import math
from game.constants import WIDTH, HEIGHT, GRAVITY

class Bomb:
    def __init__(self, sprites_cache):
        self.radius = 108
        
        # Spawn position at bottom of the screen
        self.x = random.randint(200, WIDTH - 200)
        self.y = HEIGHT + self.radius
        
        # Initial velocities (arcing towards center)
        if self.x < WIDTH // 2:
            self.vx = random.uniform(1.5, 4.5)
        else:
            self.vx = random.uniform(-4.5, -1.5)
            
        self.vy = random.uniform(-14.0, -18.0)
        
        # Rotation settings
        self.rotation = 0.0
        self.rot_speed = random.uniform(-3.0, 3.0)
        
        # Load sprites
        self.sprite = sprites_cache.get("bomb")
        if self.sprite:
            self.sprite = pygame.transform.scale(self.sprite, (self.radius * 2 + 15, self.radius * 2 + 37))
            
        self.spark_sprite = sprites_cache.get("spark")
        if self.spark_sprite:
            self.spark_sprite = pygame.transform.scale(self.spark_sprite, (30, 30))

    def update(self):
        """Updates physics trajectory, gravity, and rotation."""
        self.x += self.vx
        self.y += self.vy
        self.vy += GRAVITY
        self.rotation += self.rot_speed

    def check_out_of_bounds(self):
        """Returns True if the bomb fell off the bottom of the screen."""
        return self.vy > 0 and self.y > HEIGHT + self.radius * 2

    def get_spark_position(self):
        """Calculates the exact coordinates of the rotating fuse tip."""
        # Relative fuse tip offset from center of 128x128 canvas is roughly dx=18, dy=-48.
        # We scale this to our bomb size (radius ~35, which is scaled from 128 to 95 width/height).
        # Let's say relative offset is dx = 24, dy = -72.
        dx = 36
        dy = -108
        
        # Rotate the offset vector based on current bomb rotation angle
        rad = math.radians(-self.rotation)  # pygame rotates counter-clockwise
        rx = dx * math.cos(rad) - dy * math.sin(rad)
        ry = dx * math.sin(rad) + dy * math.cos(rad)
        
        return int(self.x + rx), int(self.y + ry)

    def draw_shadow(self, screen):
        """Draws a floating translucent shadow at the bottom of the screen."""
        shadow_y = HEIGHT - 40
        distance = shadow_y - self.y
        if distance < 0:
            distance = 0
            
        height_factor = max(0.1, 1.0 - (distance / (HEIGHT - 100)))
        shadow_w = int(self.radius * 1.5 * height_factor)
        shadow_h = int(self.radius * 0.45 * height_factor)
        
        if shadow_w > 2 and shadow_h > 2:
            shadow_surf = pygame.Surface((shadow_w * 2, shadow_h * 2), pygame.SRCALPHA)
            alpha = int(90 * height_factor)
            pygame.draw.ellipse(shadow_surf, (0, 0, 0, alpha), (0, 0, shadow_w * 2, shadow_h * 2))
            screen.blit(shadow_surf, (int(self.x - shadow_w), int(shadow_y - shadow_h)))

    def draw(self, screen):
        """Draws the bomb and its sparkling fuse tip."""
        if self.sprite:
            # Draw rotated bomb body
            rotated_sprite = pygame.transform.rotate(self.sprite, self.rotation)
            rect = rotated_sprite.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(rotated_sprite, rect.topleft)
            
            # Draw sparkling fuse tip
            spark_x, spark_y = self.get_spark_position()
            if self.spark_sprite:
                # Slight scale oscillation for animated spark effect
                pulse = 1.0 + 0.15 * math.sin(pygame.time.get_ticks() * 0.05)
                spark_sz = int(30 * pulse)
                scaled_spark = pygame.transform.scale(self.spark_sprite, (spark_sz, spark_sz))
                # Rotate spark randomly for dynamic look
                rotated_spark = pygame.transform.rotate(scaled_spark, random.randint(0, 360))
                s_rect = rotated_spark.get_rect(center=(spark_x, spark_y))
                screen.blit(rotated_spark, s_rect.topleft)
        else:
            # Fallback black circle if sprite is missing
            pygame.draw.circle(screen, (33, 33, 33), (int(self.x), int(self.y)), self.radius)
            # Draw a simple fuse line
            spark_x, spark_y = self.get_spark_position()
            pygame.draw.line(screen, (93, 64, 37), (int(self.x), int(self.y)), (spark_x, spark_y), 3)
            pygame.draw.circle(screen, (255, 167, 38), (spark_x, spark_y), 6)
