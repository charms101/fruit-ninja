# game/constants.py

# Screen dimensions
WIDTH = 1280
HEIGHT = 720
FPS = 60

# Game Colors (Flat colors, no gradients)
BG_GREEN = (107, 203, 119)        # #6BCB77
SHADOW_GREEN = (77, 146, 84)      # Darker green for title shadow
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (211, 47, 47)
ORANGE = (245, 124, 0)
YELLOW = (251, 192, 45)
PINK = (255, 82, 82)
BLUE = (40, 53, 147)
CREAM = (255, 249, 196)
GREY = (189, 189, 189)

# Hand tracking and sword trail settings
TRAIL_LENGTH = 20
SWIPE_THRESHOLD = 10.0  # Min pixels moved between frames to register a slice
SMOOTHING_FACTOR = 0.5  # Moving average smoothing factor (0.0 = no movement, 1.0 = instant)

# Physics Settings
GRAVITY = 0.35          # Pixels per frame squared (downwards acceleration)

# Fruit Properties: (score, radius, juice_color)
FRUIT_TYPES = {
    "apple": {
        "score": 10,
        "radius": 108,
        "color": RED,
        "display_name": "Apple"
    },
    "orange": {
        "score": 10,
        "radius": 108,
        "color": ORANGE,
        "display_name": "Orange"
    },
    "watermelon": {
        "score": 25,
        "radius": 158,
        "color": PINK,
        "display_name": "Watermelon"
    },
    "strawberry": {
        "score": 15,
        "radius": 90,
        "color": RED,
        "display_name": "Strawberry"
    },
    "banana": {
        "score": 15,
        "radius": 102,
        "color": YELLOW,
        "display_name": "Banana"
    },
    "pineapple": {
        "score": 20,
        "radius": 130,
        "color": CREAM,
        "display_name": "Pineapple"
    },
    "dragonfruit": {
        "score": 30,
        "radius": 123,
        "color": PINK,
        "display_name": "Dragonfruit"
    },
    "kiwi": {
        "score": 15,
        "radius": 99,
        "color": (139, 195, 74),  # Light Green
        "display_name": "Kiwi"
    },
    "blueberry": {
        "score": 5,
        "radius": 68,
        "color": BLUE,
        "display_name": "Blueberry"
    },
    "melon": {
        "score": 20,
        "radius": 135,
        "color": ORANGE,
        "display_name": "Melon"
    },
    "peach": {
        "score": 15,
        "radius": 104,
        "color": PINK,
        "display_name": "Peach"
    }
}

# Spawning Rates (in seconds)
SPAWN_INTERVALS = {
    "easy": 1.2,
    "medium": 0.8,
    "hard": 0.5
}
