# Computer Vision Fruit Ninja (Webcam Edition)

A complete, high-quality, flat cartoon-style clone of Fruit Ninja for macOS using Python, OpenCV, MediaPipe, and Pygame. Control the virtual blade using your hand via the webcam, or slice using your mouse as a fallback.

## Technology Stack

- **Graphics & Audio**: Pygame
- **Computer Vision**: OpenCV, MediaPipe (Hands tracking)
- **Math**: NumPy

---

## Installation & Setup Instructions

### 1. Prerequisites
Ensure you have **Python 3.10+** installed on your macOS. You can verify this in your terminal:
```bash
python3 --version
```

### 2. Install Dependencies
Navigate to the project root directory and run:
```bash
pip3 install -r requirements.txt
```

### 3. macOS Camera Permissions (CRITICAL)
Since the game accesses the webcam, macOS security settings require that the application running it (e.g., **Terminal**, **iTerm2**, **VS Code**, or **Cursor**) has permission to access the camera:
1. Open **System Settings** on your Mac.
2. Navigate to **Privacy & Security** -> **Camera**.
3. Toggle the switch to **ON** for your terminal / IDE application.
4. Restart your terminal if necessary.

> [!NOTE]
> **No Webcam? No Problem!**
> If a camera is not found, blocked by system permissions, or if you're running in a virtual machine, the game will **automatically fall back to mouse control**. Move your mouse cursor across the screen to slice!

---

## How to Play

Run the launcher script:
```bash
python3 main.py
```

### Game Controls
- **Index Finger (Webcam)**: Raise one hand in front of your camera. Track your index fingertip. Sweep your hand quickly through items on screen to slice.
- **Mouse Cursor (Fallback)**: Move your cursor across the screen to slice.
- **Swipe Speed Gate**: Slice only occurs when the blade moves faster than the threshold velocity. This prevents accidental cutting and mimics real swinging motion.
- **Quit / Back to Menu**: Press the **Escape** key.

---

## Game Modes

1. **Classic Mode**:
   - Three lives (red hearts in HUD).
   - Missing a fruit costs a life.
   - Slicing a black **bomb** causes an explosion and immediate Game Over!
2. **Zen Mode**:
   - 90-second countdown timer.
   - No bombs, no lives. Just relax and slice!
3. **Arcade Mode**:
   - 60-second countdown timer.
   - Bombs are present but do not end the game. Instead, slicing a bomb deducts **10 points** and **3 seconds** from the clock.

---

## Scoring & Combos

- **Fruits**:
  - Apple: 10 pts
  - Orange: 10 pts
  - Kiwi: 15 pts
  - Peach: 15 pts
  - Banana: 15 pts
  - Strawberry: 15 pts
  - Pineapple: 20 pts
  - Melon: 20 pts
  - Watermelon: 25 pts
  - Dragonfruit (Rare): 30 pts
  - Blueberry: 5 pts
- **Combo System**:
  - Slice multiple fruits in a single swipe/frame to trigger combos!
  - 2 fruits: **x2 Score**
  - 3 fruits: **x3 Score** (triggers slight camera shake)
  - 4+ fruits: **x5 Score** (triggers camera shake)
