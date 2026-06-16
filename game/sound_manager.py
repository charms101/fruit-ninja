# game/sound_manager.py

import pygame
import os

class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.mixer_working = False
        
        # Pre-initialize Pygame mixer for low-latency audio
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.pre_init(44100, -16, 2, 512)
                pygame.mixer.init()
            self.mixer_working = True
        except Exception as e:
            print(f"WARNING: Pygame mixer could not be initialized ({e}). Continuing without sound.")
            
        if self.mixer_working:
            self.load_sounds()

    def load_sounds(self):
        # Sound asset files to load
        sound_files = {
            "slice": "assets/sounds/slice.wav",
            "splat": "assets/sounds/splat.wav",
            "combo": "assets/sounds/combo.wav",
            "explosion": "assets/sounds/explosion.wav",
            "click": "assets/sounds/click.wav"
        }
        
        for name, file_path in sound_files.items():
            if os.path.exists(file_path):
                try:
                    self.sounds[name] = pygame.mixer.Sound(file_path)
                    # Adjust volume slightly to avoid clipping and keep levels balanced
                    if name == "explosion":
                        self.sounds[name].set_volume(0.5)
                    elif name == "slice":
                        self.sounds[name].set_volume(0.3)
                    else:
                        self.sounds[name].set_volume(0.4)
                except Exception as e:
                    print(f"WARNING: Error loading sound '{name}' from {file_path} ({e})")
            else:
                print(f"WARNING: Sound file '{file_path}' does not exist.")

    def play(self, name):
        """Plays the synthesized sound effect by name."""
        if self.mixer_working and name in self.sounds:
            try:
                # Stop currently playing slice or click channels to avoid clutter
                if name == "slice":
                    self.sounds[name].stop()
                self.sounds[name].play()
            except Exception as e:
                print(f"WARNING: Failed to play sound '{name}' ({e})")
