import os
import math
import struct
import wave

# Force pygame to run headlessly so it doesn't try to open a window during asset generation
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

def setup_directories():
    os.makedirs("assets/fruits", exist_ok=True)
    os.makedirs("assets/sounds", exist_ok=True)

def generate_sounds():
    print("Generating synthesized sounds...")
    sample_rate = 44100

    # 1. Slice sound: high frequency whoosh (pitch sweep down)
    slice_samples = []
    duration = 0.15 # seconds
    num_samples = int(duration * sample_rate)
    for i in range(num_samples):
        t = i / sample_rate
        freq = 2500 * math.exp(-2.0 * (t / duration))
        env = 1.0 - (t / duration)
        val = math.sin(2 * math.pi * freq * t) * env * 0.5
        slice_samples.append(val)
    save_wav("assets/sounds/slice.wav", slice_samples, sample_rate)

    # 2. Splat sound: squishy sound (low frequency sweep with noise)
    splat_samples = []
    duration = 0.2
    num_samples = int(duration * sample_rate)
    rand_state = 12345
    for i in range(num_samples):
        t = i / sample_rate
        freq = 300 * math.exp(-4.0 * (t / duration)) + 50
        rand_state = (rand_state * 1103515245 + 12345) & 0x7fffffff
        noise = ((rand_state % 2000) - 1000) / 1000.0
        env = (1.0 - (t / duration)) ** 2
        val = (math.sin(2 * math.pi * freq * t) * 0.7 + noise * 0.3) * env * 0.5
        splat_samples.append(val)
    save_wav("assets/sounds/splat.wav", splat_samples, sample_rate)

    # 3. Combo sound: ascending musical chime (triad arpeggio)
    combo_samples = []
    duration = 0.4
    num_samples = int(duration * sample_rate)
    for i in range(num_samples):
        t = i / sample_rate
        if t < 0.1:
            freq = 523.25 # C5
        elif t < 0.2:
            freq = 659.25 # E5
        elif t < 0.3:
            freq = 783.99 # G5
        else:
            freq = 1046.50 # C6
        env = math.exp(-4.0 * (t % 0.1)) if t < 0.3 else math.exp(-8.0 * (t - 0.3))
        val = math.sin(2 * math.pi * freq * t) * env * 0.4
        combo_samples.append(val)
    save_wav("assets/sounds/combo.wav", combo_samples, sample_rate)

    # 4. Explosion sound: low frequency rumble decay
    explosion_samples = []
    duration = 1.0
    num_samples = int(duration * sample_rate)
    rand_state = 54321
    for i in range(num_samples):
        t = i / sample_rate
        rand_state = (rand_state * 1103515245 + 12345) & 0x7fffffff
        noise = ((rand_state % 2000) - 1000) / 1000.0
        rumble = math.sin(2 * math.pi * 50 * t) + math.sin(2 * math.pi * 90 * t)
        env = math.exp(-3.0 * t)
        val = (noise * 0.6 + rumble * 0.4) * env * 0.8
        explosion_samples.append(val)
    save_wav("assets/sounds/explosion.wav", explosion_samples, sample_rate)

    # 5. Click sound: soft wooden click
    click_samples = []
    duration = 0.05
    num_samples = int(duration * sample_rate)
    for i in range(num_samples):
        t = i / sample_rate
        freq = 1200 * math.exp(-15.0 * t)
        env = math.exp(-20.0 * t)
        val = math.sin(2 * math.pi * freq * t) * env * 0.3
        click_samples.append(val)
    save_wav("assets/sounds/click.wav", click_samples, sample_rate)

def save_wav(filename, samples, sample_rate):
    with wave.open(filename, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        for sample in samples:
            val = max(-32768, min(32767, int(sample * 32767)))
            w.writeframesraw(struct.pack('<h', val))

def draw_flat_fruit_sprites():
    print("Generating fruit and bomb sprites...")
    pygame.init()

    # Colors
    C_RED = (211, 47, 47)          # Apple red
    C_ORANGE = (245, 124, 0)        # Orange / Cantaloupe flesh
    C_YELLOW = (251, 192, 45)       # Banana / Pineapple / Melon rind
    C_GREEN = (46, 125, 50)         # Watermelon rind green / Kiwi flesh
    C_PINK = (255, 82, 82)          # Watermelon flesh pink
    C_CREAM = (255, 249, 196)       # Apple/Banana/Pineapple flesh
    C_BROWN = (93, 64, 37)          # Stems / Kiwi skin / Pit brown
    C_LEAF = (56, 142, 60)          # Leaves
    C_BOMB = (33, 33, 33)           # Bomb body
    C_BOMB_GLOW = (66, 66, 66)      # Bomb highlight
    C_SPARK = (255, 167, 38)        # Spark core
    C_SPARK_OUTER = (255, 235, 59)   # Spark outer
    
    # New Fruit Colors
    C_DRAGON_PINK = (233, 30, 99)   # Dragonfruit pink skin
    C_DRAGON_LEAF = (139, 195, 74)  # Dragonfruit scales green
    C_BLUEBERRY = (40, 53, 147)      # Blueberry dark blue
    C_BLUEBERRY_FLESH = (220, 237, 200) # Blueberry inside pale green
    C_MELON_RIND = (197, 225, 165)  # Melon light green skin
    C_MELON_FLESH = (255, 183, 77)  # Melon cantaloupe orange
    C_PEACH = (255, 112, 67)        # Peach soft pink-orange
    C_PEACH_FLESH = (255, 183, 77)  # Peach yellow-orange inside
    C_PEACH_PIT = (78, 52, 46)      # Peach dark pit

    size = 128
    half_size = size // 2

    # Helper to create transparent surface
    def make_surf(w=size, h=size):
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        return surf

    # 1. APPLE
    # Whole
    apple = make_surf()
    pygame.draw.circle(apple, C_RED, (half_size - 14, half_size + 5), 32)
    pygame.draw.circle(apple, C_RED, (half_size + 14, half_size + 5), 32)
    pygame.draw.circle(apple, C_RED, (half_size, half_size + 16), 26)
    pygame.draw.arc(apple, C_BROWN, (half_size - 10, half_size - 42, 20, 25), 0.2, 1.8, 4)
    pygame.draw.ellipse(apple, C_LEAF, (half_size + 2, half_size - 38, 18, 10))
    pygame.draw.circle(apple, (255, 138, 128), (half_size - 18, half_size - 8), 8)
    pygame.image.save(apple, "assets/fruits/apple.png")

    # Sliced A
    apple_a = make_surf()
    pygame.draw.circle(apple_a, C_RED, (half_size - 10, half_size + 5), 32)
    # Correctly clear right half to transparent
    apple_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.ellipse(apple_a, C_CREAM, (half_size - 30, half_size - 22, 30, 54))
    pygame.draw.circle(apple_a, C_BROWN, (half_size - 12, half_size + 4), 3)
    pygame.draw.line(apple_a, C_BROWN, (half_size - 2, half_size - 22), (half_size - 6, half_size - 38), 3)
    pygame.image.save(apple_a, "assets/fruits/apple_half_a.png")

    # Sliced B
    apple_b = make_surf()
    pygame.draw.circle(apple_b, C_RED, (half_size + 10, half_size + 5), 32)
    # Correctly clear left half to transparent
    apple_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.ellipse(apple_b, C_CREAM, (half_size, half_size - 22, 30, 54))
    pygame.draw.circle(apple_b, C_BROWN, (half_size + 12, half_size + 4), 3)
    pygame.draw.ellipse(apple_b, C_LEAF, (half_size + 2, half_size - 32, 14, 8))
    pygame.image.save(apple_b, "assets/fruits/apple_half_b.png")


    # 2. WATERMELON
    wm = make_surf()
    pygame.draw.ellipse(wm, C_GREEN, (half_size - 48, half_size - 36, 96, 72))
    pygame.image.save(wm, "assets/fruits/watermelon.png")

    # Sliced A
    wm_a = make_surf()
    pygame.draw.ellipse(wm_a, C_GREEN, (half_size - 48, half_size - 36, 96, 72))
    wm_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.ellipse(wm_a, C_PINK, (half_size - 40, half_size - 30, 80, 60))
    wm_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.arc(wm_a, (255, 255, 255), (half_size - 43, half_size - 33, 86, 66), 1.57, 4.71, 3)
    pygame.draw.circle(wm_a, C_BOMB, (half_size - 18, half_size - 10), 3)
    pygame.draw.circle(wm_a, C_BOMB, (half_size - 24, half_size + 5), 3)
    pygame.draw.circle(wm_a, C_BOMB, (half_size - 12, half_size + 15), 3)
    pygame.image.save(wm_a, "assets/fruits/watermelon_half_a.png")

    # Sliced B
    wm_b = make_surf()
    pygame.draw.ellipse(wm_b, C_GREEN, (half_size - 48, half_size - 36, 96, 72))
    wm_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.ellipse(wm_b, C_PINK, (half_size - 40, half_size - 30, 80, 60))
    wm_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.arc(wm_b, (255, 255, 255), (half_size - 43, half_size - 33, 86, 66), 4.71, 1.57, 3)
    pygame.draw.circle(wm_b, C_BOMB, (half_size + 18, half_size - 10), 3)
    pygame.draw.circle(wm_b, C_BOMB, (half_size + 24, half_size + 5), 3)
    pygame.draw.circle(wm_b, C_BOMB, (half_size + 12, half_size + 15), 3)
    pygame.image.save(wm_b, "assets/fruits/watermelon_half_b.png")


    # 3. ORANGE
    # Whole
    org = make_surf()
    pygame.draw.circle(org, C_ORANGE, (half_size, half_size), 38)
    pygame.draw.ellipse(org, C_LEAF, (half_size - 6, half_size - 46, 12, 10))
    pygame.draw.circle(org, (255, 179, 0), (half_size - 14, half_size - 14), 8)
    pygame.image.save(org, "assets/fruits/orange.png")

    # Sliced A
    org_a = make_surf()
    pygame.draw.circle(org_a, C_ORANGE, (half_size, half_size), 38)
    org_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.circle(org_a, (255, 224, 178), (half_size, half_size), 34)
    org_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    for angle in [120, 150, 180, 210, 240]:
        rad = math.radians(angle)
        ex = half_size + int(32 * math.cos(rad))
        ey = half_size + int(32 * math.sin(rad))
        pygame.draw.line(org_a, C_ORANGE, (half_size, half_size), (ex, ey), 3)
    pygame.image.save(org_a, "assets/fruits/orange_half_a.png")

    # Sliced B
    org_b = make_surf()
    pygame.draw.circle(org_b, C_ORANGE, (half_size, half_size), 38)
    org_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.circle(org_b, (255, 224, 178), (half_size, half_size), 34)
    org_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    for angle in [-60, -30, 0, 30, 60]:
        rad = math.radians(angle)
        ex = half_size + int(32 * math.cos(rad))
        ey = half_size + int(32 * math.sin(rad))
        pygame.draw.line(org_b, C_ORANGE, (half_size, half_size), (ex, ey), 3)
    pygame.image.save(org_b, "assets/fruits/orange_half_b.png")


    # 4. STRAWBERRY
    # Whole
    sb = make_surf()
    pts = [
        (half_size, half_size + 42),      # Tip
        (half_size - 28, half_size - 8),  # Left shoulder
        (half_size - 18, half_size - 26), # Upper left
        (half_size, half_size - 18),      # Top center dip
        (half_size + 18, half_size - 26), # Upper right
        (half_size + 28, half_size - 8)   # Right shoulder
    ]
    pygame.draw.polygon(sb, C_RED, pts)
    for sx, sy in [(half_size-12, half_size), (half_size+12, half_size), (half_size-6, half_size+15), (half_size+6, half_size+15), (half_size, half_size+28), (half_size-16, half_size-8), (half_size+16, half_size-8)]:
        pygame.draw.circle(sb, C_YELLOW, (sx, sy), 2)
    pygame.draw.polygon(sb, C_LEAF, [(half_size, half_size - 18), (half_size - 22, half_size - 30), (half_size - 10, half_size - 22), (half_size, half_size - 38), (half_size + 10, half_size - 22), (half_size + 22, half_size - 30)])
    pygame.image.save(sb, "assets/fruits/strawberry.png")

    # Sliced A
    sb_a = make_surf()
    pygame.draw.polygon(sb_a, C_RED, pts)
    sb_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.polygon(sb_a, C_LEAF, [(half_size, half_size - 18), (half_size - 22, half_size - 30), (half_size - 10, half_size - 22), (half_size, half_size - 38)])
    sb_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.ellipse(sb_a, (255, 235, 235), (half_size - 16, half_size - 10, 16, 36))
    pygame.image.save(sb_a, "assets/fruits/strawberry_half_a.png")

    # Sliced B
    sb_b = make_surf()
    pygame.draw.polygon(sb_b, C_RED, pts)
    sb_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.polygon(sb_b, C_LEAF, [(half_size, half_size - 18), (half_size, half_size - 38), (half_size + 10, half_size - 22), (half_size + 22, half_size - 30)])
    sb_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.ellipse(sb_b, (255, 235, 235), (half_size, half_size - 10, 16, 36))
    pygame.image.save(sb_b, "assets/fruits/strawberry_half_b.png")


    # 5. BANANA
    ban = make_surf()
    ban_pts = []
    for i in range(11):
        t = i / 10.0
        x = (1-t)**2 * 25 + 2*(1-t)*t * 60 + t**2 * 105
        y = (1-t)**2 * 45 + 2*(1-t)*t * 115 + t**2 * 55
        ban_pts.append((int(x), int(y)))
    for i in range(11):
        t = i / 10.0
        x = (1-t)**2 * 105 + 2*(1-t)*t * 65 + t**2 * 32
        y = (1-t)**2 * 55 + 2*(1-t)*t * 85 + t**2 * 42
        ban_pts.append((int(x), int(y)))
    
    pygame.draw.polygon(ban, C_YELLOW, ban_pts)
    pygame.draw.circle(ban, C_BROWN, (30, 43), 4)
    pygame.draw.circle(ban, (40, 40, 40), (104, 56), 3)
    pygame.image.save(ban, "assets/fruits/banana.png")

    # Sliced A
    ban_a = make_surf()
    pygame.draw.polygon(ban_a, C_YELLOW, ban_pts)
    ban_a.fill((0,0,0,0), pygame.Rect(half_size + 4, 0, half_size, size))
    pygame.draw.circle(ban_a, C_CREAM, (half_size + 4, half_size + 12), 7)
    pygame.draw.circle(ban_a, C_BROWN, (30, 43), 4)
    pygame.image.save(ban_a, "assets/fruits/banana_half_a.png")

    # Sliced B
    ban_b = make_surf()
    pygame.draw.polygon(ban_b, C_YELLOW, ban_pts)
    ban_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size + 4, size))
    pygame.draw.circle(ban_b, C_CREAM, (half_size + 4, half_size + 12), 7)
    pygame.draw.circle(ban_b, (40, 40, 40), (104, 56), 3)
    pygame.image.save(ban_b, "assets/fruits/banana_half_b.png")


    # 6. PINEAPPLE
    # Whole
    pa = make_surf()
    pygame.draw.ellipse(pa, C_ORANGE, (half_size - 26, half_size - 22, 52, 68))
    pygame.draw.ellipse(pa, C_YELLOW, (half_size - 22, half_size - 18, 44, 60))
    for offset in range(-20, 21, 10):
        pygame.draw.line(pa, C_BROWN, (half_size - 22, half_size - 18 + offset), (half_size + 22, half_size + 10 + offset), 2)
        pygame.draw.line(pa, C_BROWN, (half_size + 22, half_size - 18 + offset), (half_size - 22, half_size + 10 + offset), 2)
    pygame.draw.ellipse(pa, C_BROWN, (half_size - 26, half_size - 22, 52, 68), 3)
    pygame.draw.polygon(pa, C_LEAF, [(half_size, half_size - 20), (half_size - 16, half_size - 46), (half_size - 6, half_size - 32), (half_size, half_size - 54), (half_size + 6, half_size - 32), (half_size + 16, half_size - 46)])
    pygame.image.save(pa, "assets/fruits/pineapple.png")

    # Sliced A
    pa_a = make_surf()
    pygame.draw.ellipse(pa_a, C_ORANGE, (half_size - 26, half_size - 22, 52, 68))
    pygame.draw.ellipse(pa_a, C_YELLOW, (half_size - 22, half_size - 18, 44, 60))
    pygame.draw.ellipse(pa_a, C_BROWN, (half_size - 26, half_size - 22, 52, 68), 3)
    pa_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.ellipse(pa_a, C_CREAM, (half_size - 20, half_size - 16, 20, 56))
    pygame.draw.polygon(pa_a, C_LEAF, [(half_size, half_size - 20), (half_size - 16, half_size - 46), (half_size - 6, half_size - 32)])
    pa_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.image.save(pa_a, "assets/fruits/pineapple_half_a.png")

    # Sliced B
    pa_b = make_surf()
    pygame.draw.ellipse(pa_b, C_ORANGE, (half_size - 26, half_size - 22, 52, 68))
    pygame.draw.ellipse(pa_b, C_YELLOW, (half_size - 22, half_size - 18, 44, 60))
    pygame.draw.ellipse(pa_b, C_BROWN, (half_size - 26, half_size - 22, 52, 68), 3)
    pa_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.ellipse(pa_b, C_CREAM, (half_size, half_size - 16, 20, 56))
    pygame.draw.polygon(pa_b, C_LEAF, [(half_size, half_size - 20), (half_size, half_size - 54), (half_size + 6, half_size - 32), (half_size + 16, half_size - 46)])
    pa_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.image.save(pa_b, "assets/fruits/pineapple_half_b.png")


    # 7. DRAGONFRUIT
    df = make_surf()
    pygame.draw.ellipse(df, C_DRAGON_PINK, (half_size - 30, half_size - 42, 60, 84))
    scale_points = [
        [(half_size, half_size - 42), (half_size - 10, half_size - 25), (half_size + 10, half_size - 25)],
        [(half_size - 20, half_size - 20), (half_size - 32, half_size - 5), (half_size - 15, half_size - 5)],
        [(half_size + 20, half_size - 20), (half_size + 32, half_size - 5), (half_size + 15, half_size - 5)],
        [(half_size - 15, half_size + 5), (half_size - 25, half_size + 20), (half_size - 8, half_size + 20)],
        [(half_size + 15, half_size + 5), (half_size + 25, half_size + 20), (half_size + 8, half_size + 20)]
    ]
    for pts in scale_points:
        pygame.draw.polygon(df, C_DRAGON_LEAF, pts)
    pygame.image.save(df, "assets/fruits/dragonfruit.png")

    # Sliced A
    df_a = make_surf()
    pygame.draw.ellipse(df_a, C_DRAGON_PINK, (half_size - 30, half_size - 42, 60, 84))
    df_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.ellipse(df_a, (255, 255, 255), (half_size - 25, half_size - 37, 25, 74))
    df_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    for sx, sy in [(half_size-10, half_size-20), (half_size-18, half_size-10), (half_size-8, half_size), (half_size-16, half_size+10), (half_size-10, half_size+20), (half_size-4, half_size-5)]:
        pygame.draw.circle(df_a, C_BOMB, (sx, sy), 2)
    for pts in [scale_points[0], scale_points[1], scale_points[3]]:
        pygame.draw.polygon(df_a, C_DRAGON_LEAF, pts)
    df_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.image.save(df_a, "assets/fruits/dragonfruit_half_a.png")

    # Sliced B
    df_b = make_surf()
    pygame.draw.ellipse(df_b, C_DRAGON_PINK, (half_size - 30, half_size - 42, 60, 84))
    df_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.ellipse(df_b, (255, 255, 255), (half_size, half_size - 37, 25, 74))
    df_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    for sx, sy in [(half_size+10, half_size-20), (half_size+18, half_size-10), (half_size+8, half_size), (half_size+16, half_size+10), (half_size+10, half_size+20), (half_size+4, half_size-5)]:
        pygame.draw.circle(df_b, C_BOMB, (sx, sy), 2)
    for pts in [scale_points[0], scale_points[2], scale_points[4]]:
        pygame.draw.polygon(df_b, C_DRAGON_LEAF, pts)
    df_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.image.save(df_b, "assets/fruits/dragonfruit_half_b.png")


    # 8. KIWI
    kiwi = make_surf()
    pygame.draw.ellipse(kiwi, C_BROWN, (half_size - 34, half_size - 26, 68, 52))
    pygame.draw.arc(kiwi, (141, 110, 99), (half_size - 28, half_size - 20, 56, 40), 0.5, 4.0, 2)
    pygame.image.save(kiwi, "assets/fruits/kiwi.png")

    # Sliced A
    kiwi_a = make_surf()
    pygame.draw.ellipse(kiwi_a, C_BROWN, (half_size - 34, half_size - 26, 68, 52))
    kiwi_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.ellipse(kiwi_a, C_GREEN, (half_size - 31, half_size - 23, 31, 46))
    pygame.draw.ellipse(kiwi_a, C_CREAM, (half_size - 10, half_size - 10, 10, 20))
    for angle in [100, 125, 150, 180, 210, 235, 260]:
        rad = math.radians(angle)
        sx = half_size + int(16 * math.cos(rad))
        sy = half_size + int(13 * math.sin(rad))
        pygame.draw.circle(kiwi_a, C_BOMB, (sx, sy), 2)
    pygame.image.save(kiwi_a, "assets/fruits/kiwi_half_a.png")

    # Sliced B
    kiwi_b = make_surf()
    pygame.draw.ellipse(kiwi_b, C_BROWN, (half_size - 34, half_size - 26, 68, 52))
    kiwi_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.ellipse(kiwi_b, C_GREEN, (half_size, half_size - 23, 31, 46))
    pygame.draw.ellipse(kiwi_b, C_CREAM, (half_size, half_size - 10, 10, 20))
    for angle in [-80, -55, -30, 0, 30, 55, 80]:
        rad = math.radians(angle)
        sx = half_size + int(16 * math.cos(rad))
        sy = half_size + int(13 * math.sin(rad))
        pygame.draw.circle(kiwi_b, C_BOMB, (sx, sy), 2)
    pygame.image.save(kiwi_b, "assets/fruits/kiwi_half_b.png")


    # 9. BLUEBERRY
    bb = make_surf()
    pygame.draw.circle(bb, C_BLUEBERRY, (half_size, half_size), 26)
    pygame.draw.polygon(bb, (26, 35, 126), [(half_size - 6, half_size - 22), (half_size, half_size - 29), (half_size + 6, half_size - 22), (half_size + 11, half_size - 27), (half_size, half_size - 24), (half_size - 11, half_size - 27)])
    pygame.image.save(bb, "assets/fruits/blueberry.png")

    # Sliced A
    bb_a = make_surf()
    pygame.draw.circle(bb_a, C_BLUEBERRY, (half_size, half_size), 26)
    bb_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.circle(bb_a, C_BLUEBERRY_FLESH, (half_size, half_size), 22)
    bb_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.image.save(bb_a, "assets/fruits/blueberry_half_a.png")

    # Sliced B
    bb_b = make_surf()
    pygame.draw.circle(bb_b, C_BLUEBERRY, (half_size, half_size), 26)
    bb_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.circle(bb_b, C_BLUEBERRY_FLESH, (half_size, half_size), 22)
    bb_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.image.save(bb_b, "assets/fruits/blueberry_half_b.png")


    # 10. MELON
    melon = make_surf()
    pygame.draw.circle(melon, C_MELON_RIND, (half_size, half_size + 6), 40)
    pygame.draw.arc(melon, (165, 214, 167), (half_size - 34, half_size - 28, 68, 68), 0.5, 4.5, 2)
    pygame.draw.arc(melon, C_BROWN, (half_size - 10, half_size - 48, 16, 20), 0.1, 2.2, 4)
    pygame.image.save(melon, "assets/fruits/melon.png")

    # Sliced A
    melon_a = make_surf()
    pygame.draw.circle(melon_a, C_MELON_RIND, (half_size, half_size + 6), 40)
    melon_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.circle(melon_a, C_MELON_FLESH, (half_size, half_size + 6), 35)
    melon_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.ellipse(melon_a, (255, 224, 130), (half_size - 20, half_size - 10, 20, 32))
    for sx, sy in [(half_size - 10, half_size - 2), (half_size - 15, half_size + 8), (half_size - 8, half_size + 14)]:
        pygame.draw.circle(melon_a, (255, 236, 179), (sx, sy), 2)
    pygame.image.save(melon_a, "assets/fruits/melon_half_a.png")

    # Sliced B
    melon_b = make_surf()
    pygame.draw.circle(melon_b, C_MELON_RIND, (half_size, half_size + 6), 40)
    melon_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.circle(melon_b, C_MELON_FLESH, (half_size, half_size + 6), 35)
    melon_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.ellipse(melon_b, (255, 224, 130), (half_size, half_size - 10, 20, 32))
    for sx, sy in [(half_size + 10, half_size - 2), (half_size + 15, half_size + 8), (half_size + 8, half_size + 14)]:
        pygame.draw.circle(melon_b, (255, 236, 179), (sx, sy), 2)
    pygame.image.save(melon_b, "assets/fruits/melon_half_b.png")


    # 11. PEACH
    peach = make_surf()
    pygame.draw.circle(peach, C_PEACH, (half_size - 12, half_size + 8), 28)
    pygame.draw.circle(peach, C_PEACH, (half_size + 12, half_size + 8), 28)
    pygame.draw.polygon(peach, C_PEACH, [(half_size - 15, half_size + 24), (half_size, half_size + 40), (half_size + 15, half_size + 24)])
    pygame.draw.ellipse(peach, C_LEAF, (half_size + 2, half_size - 32, 14, 10))
    pygame.draw.line(peach, C_BROWN, (half_size, half_size - 8), (half_size + 4, half_size - 24), 3)
    pygame.draw.line(peach, (255, 138, 101), (half_size, half_size - 8), (half_size, half_size + 30), 2)
    pygame.image.save(peach, "assets/fruits/peach.png")

    # Sliced A
    peach_a = make_surf()
    pygame.draw.circle(peach_a, C_PEACH, (half_size - 12, half_size + 8), 28)
    pygame.draw.polygon(peach_a, C_PEACH, [(half_size - 15, half_size + 24), (half_size, half_size + 40), (half_size, half_size + 24)])
    peach_a.fill((0,0,0,0), pygame.Rect(half_size, 0, half_size, size))
    pygame.draw.ellipse(peach_a, C_PEACH_FLESH, (half_size - 22, half_size - 12, 22, 44))
    pygame.draw.ellipse(peach_a, C_PEACH_PIT, (half_size - 10, half_size + 2, 10, 16))
    pygame.image.save(peach_a, "assets/fruits/peach_half_a.png")

    # Sliced B
    peach_b = make_surf()
    pygame.draw.circle(peach_b, C_PEACH, (half_size + 12, half_size + 8), 28)
    pygame.draw.polygon(peach_b, C_PEACH, [(half_size, half_size + 24), (half_size, half_size + 40), (half_size + 15, half_size + 24)])
    peach_b.fill((0,0,0,0), pygame.Rect(0, 0, half_size, size))
    pygame.draw.ellipse(peach_b, C_PEACH_FLESH, (half_size, half_size - 12, 22, 44))
    pygame.draw.ellipse(peach_b, (141, 110, 99), (half_size, half_size + 2, 10, 16))
    pygame.image.save(peach_b, "assets/fruits/peach_half_b.png")


    # 12. BOMB
    bomb = make_surf()
    pygame.draw.circle(bomb, C_BOMB, (half_size, half_size + 8), 35)
    pygame.draw.circle(bomb, C_BOMB_GLOW, (half_size - 10, half_size - 2), 26, 3)
    pygame.draw.rect(bomb, C_BROWN, (half_size - 6, half_size - 35, 12, 8))
    pygame.draw.arc(bomb, (224, 224, 224), (half_size - 4, half_size - 55, 30, 25), 0.5, 3.0, 3)
    pygame.image.save(bomb, "assets/fruits/bomb.png")

    # Spark
    spark = make_surf(32, 32)
    sp_half = 16
    pygame.draw.line(spark, C_SPARK_OUTER, (sp_half, 0), (sp_half, 32), 3)
    pygame.draw.line(spark, C_SPARK_OUTER, (0, sp_half), (32, sp_half), 3)
    pygame.draw.line(spark, C_SPARK_OUTER, (4, 4), (28, 28), 3)
    pygame.draw.line(spark, C_SPARK_OUTER, (4, 28), (28, 4), 3)
    pygame.draw.circle(spark, C_SPARK, (sp_half, sp_half), 6)
    pygame.draw.circle(spark, (255, 255, 255), (sp_half, sp_half), 3)
    pygame.image.save(spark, "assets/fruits/spark.png")

    print("Sprites generated successfully!")
    pygame.quit()

if __name__ == "__main__":
    setup_directories()
    generate_sounds()
    draw_flat_fruit_sprites()
