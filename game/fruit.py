# game/fruit.py

import pygame
import random
import math
import os
from game.constants import WIDTH, HEIGHT, GRAVITY, FRUIT_TYPES

class Fruit:
    def __init__(self, fruit_type, sprites_cache):
        self.type = fruit_type
        self.properties = FRUIT_TYPES[fruit_type]
        self.radius = self.properties["radius"]
        self.score_value = self.properties["score"]
        self.color = self.properties["color"]
        
        # Spawn position at bottom of the screen
        self.x = random.randint(150, WIDTH - 150)
        self.y = HEIGHT + self.radius
        
        # Initial velocities for a nice arc trajectory towards the center
        if self.x < WIDTH // 2:
            self.vx = random.uniform(2.0, 5.5)
        else:
            self.vx = random.uniform(-5.5, -2.0)
            
        self.vy = random.uniform(-14.5, -18.5) # Upward push
        
        # Rotation
        self.rotation = 0.0
        self.rot_speed = random.uniform(-4.0, 4.0)
        
        # Sprites loading
        self.sprite = sprites_cache.get(self.type)
        if self.sprite:
            # Scale to fit double radius bounding box
            self.sprite = pygame.transform.scale(self.sprite, (self.radius * 2, self.radius * 2))

    def update(self):
        """Updates physics trajectory and rotation."""
        self.x += self.vx
        self.y += self.vy
        self.vy += GRAVITY  # Gravity pulls down
        self.rotation += self.rot_speed
        
    def check_out_of_bounds(self):
        """Returns True if the fruit fell off the bottom of the screen."""
        # Only return True if it has started falling and gone below screen height
        return self.vy > 0 and self.y > HEIGHT + self.radius * 2

    def draw_shadow(self, screen):
        """Draws a floating translucent shadow at the bottom of the screen."""
        shadow_y = HEIGHT - 40
        # Check distance from bottom line
        distance = shadow_y - self.y
        if distance < 0:
            distance = 0
            
        # The higher the fruit, the smaller and more transparent the shadow
        height_factor = max(0.1, 1.0 - (distance / (HEIGHT - 100)))
        shadow_w = int(self.radius * 1.5 * height_factor)
        shadow_h = int(self.radius * 0.45 * height_factor)
        
        if shadow_w > 2 and shadow_h > 2:
            # Draw flat translucent shadow
            shadow_surf = pygame.Surface((shadow_w * 2, shadow_h * 2), pygame.SRCALPHA)
            alpha = int(90 * height_factor)
            pygame.draw.ellipse(shadow_surf, (0, 0, 0, alpha), (0, 0, shadow_w * 2, shadow_h * 2))
            screen.blit(shadow_surf, (int(self.x - shadow_w), int(shadow_y - shadow_h)))

    def draw(self, screen):
        """Draws the fruit sprite rotated around its center."""
        if self.sprite:
            rotated_sprite = pygame.transform.rotate(self.sprite, self.rotation)
            rect = rotated_sprite.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(rotated_sprite, rect.topleft)
        else:
            # Fallback flat circle drawing if sprite is not loaded
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

    def slice(self, sprites_cache):
        """Slices the fruit, returning two FruitHalf objects."""
        half_a_sprite = sprites_cache.get(f"{self.type}_half_a")
        half_b_sprite = sprites_cache.get(f"{self.type}_half_b")
        
        # Inherit current position and base velocity, split them apart sideways
        half_a = FruitHalf(self.x, self.y, self.vx - 3.5, self.vy - 1.5, self.rotation, self.rot_speed - 3.0, half_a_sprite, self.radius, self.color)
        half_b = FruitHalf(self.x, self.y, self.vx + 3.5, self.vy - 1.5, self.rotation, self.rot_speed + 3.0, half_b_sprite, self.radius, self.color)
        
        return half_a, half_b


class FruitHalf:
    def __init__(self, x, y, vx, vy, rotation, rot_speed, sprite, radius, color):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.rotation = rotation
        self.rot_speed = rot_speed
        self.radius = radius
        self.color = color
        self.sprite = sprite
        
        if self.sprite:
            self.sprite = pygame.transform.scale(self.sprite, (self.radius * 2, self.radius * 2))

    def update(self):
        """Updates physics trajectory of the sliced half."""
        self.x += self.vx
        self.y += self.vy
        self.vy += GRAVITY
        self.rotation += self.rot_speed

    def check_out_of_bounds(self):
        """Returns True if the half fell off the bottom of the screen."""
        return self.y > HEIGHT + self.radius * 2

    def draw(self, screen):
        """Draws the fruit half rotated around its center."""
        if self.sprite:
            rotated_sprite = pygame.transform.rotate(self.sprite, self.rotation)
            rect = rotated_sprite.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(rotated_sprite, rect.topleft)
        else:
            # Fallback half-circle rendering using pygame arc or simple polygon
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
