# main.py

import os
import sys

# Ensure assets are generated before initializing Pygame/mixer
assets_exist = (
    os.path.exists("assets/fruits") and 
    os.path.exists("assets/sounds") and
    len(os.listdir("assets/fruits")) >= 10 and
    len(os.listdir("assets/sounds")) >= 5
)

if not assets_exist:
    print("Assets not found or incomplete. Synthesizing cartoon sprites and sound effects...")
    try:
        import generate_assets
        generate_assets.setup_directories()
        generate_assets.generate_sounds()
        generate_assets.draw_flat_fruit_sprites()
    except Exception as e:
        print(f"FATAL ERROR: Failed to programmatically generate game assets: {e}")
        sys.exit(1)

import pygame
from game.constants import WIDTH, HEIGHT, FPS
from game.hand_tracker import HandTracker
from game.game import GameEngine

def main():
    # Initialize Pygame core modules
    pygame.init()
    
    # Create game window (fixed widescreen size)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("FRUIT NINJA - CV Webcam Edition")
    
    # Initialize game clock
    clock = pygame.time.Clock()
    
    # Initialize Hand Tracker & Game engine
    # Hand Tracker starts webcam thread internally
    tracker = HandTracker()
    game_engine = GameEngine(tracker)
    
    print("\n--- Game Started ---")
    if tracker.use_mouse:
        print("Control: Move MOUSE cursor to slice!")
    else:
        print("Control: Stand in front of your webcam and wave your INDEX FINGER to slice!")
    print("Press ESC to exit/return to menu.\n")
    
    running = True
    while running:
        # Calculate delta time (dt in seconds)
        # Cap frame rate at 60 FPS
        dt_ms = clock.tick(FPS)
        dt = dt_ms / 1000.0
        
        # Guard against large dt anomalies (e.g., window dragging, startup lags)
        dt = min(dt, 0.1)
        
        # Event processing
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_engine.state in ['classic', 'zen', 'arcade', 'game_over']:
                        game_engine.sound.play("click")
                        game_engine.state = 'menu'
                    elif game_engine.state == 'instructions':
                        game_engine.sound.play("click")
                        game_engine.state = 'menu'
                    else:
                        running = False
                        
        # Update game systems
        game_engine.update(dt, events)
        
        # Render frame
        game_engine.render(screen)
        pygame.display.flip()
        
    # Clean cleanup on shutdown
    print("Shutting down... releasing webcam resources.")
    tracker.release()
    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()
