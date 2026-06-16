# game/hand_tracker.py

import cv2
import mediapipe as mp
import threading
import time
import pygame
import math
from game.constants import WIDTH, HEIGHT, TRAIL_LENGTH, SMOOTHING_FACTOR, SWIPE_THRESHOLD, WHITE

class HandTracker:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        
        # Initialize MediaPipe Hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.cap = cv2.VideoCapture(0)
        
        # Check if camera opened successfully
        if not self.cap.isOpened():
            print("WARNING: Webcam could not be initialized. Falling back to MOUSE control.")
            self.use_mouse = True
        else:
            self.use_mouse = False
            
        self.smoothed_pos = None
        self.trail = []
        self.swipe_speed = 0.0
        self.raw_pos = None
        self.latest_frame = None
        self.pip_surface = None  # Surface for picture-in-picture preview
        
        # Thread control
        self.running = True
        self.lock = threading.Lock()
        
        if not self.use_mouse:
            self.capture_thread = threading.Thread(target=self._update_loop, daemon=True)
            self.capture_thread.start()

    def _update_loop(self):
        """Background thread to capture frames and run hand tracking."""
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.01)
                continue
                
            # OpenCV captures BGR, MediaPipe needs RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)
            
            # Flip frame horizontally for natural mirroring
            flipped_frame = cv2.flip(frame, 1)
            h_cam, w_cam, _ = flipped_frame.shape
            
            found_hand = False
            raw_x, raw_y = 0.0, 0.0
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Draw landmarks on the flipped BGR frame for PiP preview
                    # Note: Since the frame is flipped, landmarks are drawn on the flipped coordinate system
                    # mp_draw handles normal mapping, but since we flipped frame, we process manually or draw on flipped
                    # The easiest way: flip landmarks coordinates for drawing, or let MediaPipe draw on BGR before flipping
                    # Let's draw landmarks on the original frame, then flip the frame.
                    # That is mathematically perfect and prevents displacement!
                    self.mp_draw.draw_landmarks(
                        frame, 
                        hand_landmarks, 
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(255, 255, 255), thickness=2, circle_radius=2),
                        self.mp_draw.DrawingSpec(color=(0, 230, 118), thickness=2, circle_radius=2)
                    )
                    
                    # Track Index Finger Tip (landmark index 8)
                    pt = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]
                    raw_x = pt.x
                    raw_y = pt.y
                    found_hand = True
            
            # Re-flip frame after drawing landmarks for preview
            flipped_frame = cv2.flip(frame, 1)
            
            # Convert flipped BGR frame to Pygame Surface for PiP
            pip_w, pip_h = 240, 180
            resized_frame = cv2.resize(flipped_frame, (pip_w, pip_h))
            rgb_resized = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
            
            # Create pygame surface from buffer
            pip_surf = pygame.image.frombuffer(rgb_resized.tobytes(), (pip_w, pip_h), 'RGB')
            
            with self.lock:
                self.pip_surface = pip_surf
                if found_hand:
                    # Map to screen dimensions (mirroring: X is inverted)
                    screen_x = int((1.0 - raw_x) * WIDTH)
                    screen_y = int(raw_y * HEIGHT)
                    self.raw_pos = (screen_x, screen_y)
                else:
                    self.raw_pos = None
                    
            time.sleep(0.01) # Cap thread speed slightly to reduce CPU usage

    def update(self):
        """Updates finger position, smoothing, trail, and swipe speed. Call this in main thread game loop."""
        if self.use_mouse:
            # Use mouse coordinates as raw pos
            mx, my = pygame.mouse.get_pos()
            self._add_to_trail((mx, my))
            return
            
        with self.lock:
            pos = self.raw_pos
            
        if pos is not None:
            self._add_to_trail(pos)
        else:
            # Decay trail if no hand is detected
            if self.trail:
                self.trail.pop(0)
            self.swipe_speed = 0.0
            self.smoothed_pos = None

    def _add_to_trail(self, pos):
        # Apply Exponential Smoothing
        if self.smoothed_pos is None:
            self.smoothed_pos = pos
        else:
            sx = self.smoothed_pos[0] + SMOOTHING_FACTOR * (pos[0] - self.smoothed_pos[0])
            sy = self.smoothed_pos[1] + SMOOTHING_FACTOR * (pos[1] - self.smoothed_pos[1])
            self.smoothed_pos = (int(sx), int(sy))
            
        self.trail.append(self.smoothed_pos)
        if len(self.trail) > TRAIL_LENGTH:
            self.trail.pop(0)
            
        # Calculate swipe speed
        if len(self.trail) >= 2:
            dx = self.trail[-1][0] - self.trail[-2][0]
            dy = self.trail[-1][1] - self.trail[-2][1]
            self.swipe_speed = math.hypot(dx, dy)
        else:
            self.swipe_speed = 0.0

    def get_finger_position(self):
        """Returns the current smoothed fingertip position (x, y) or None."""
        return self.smoothed_pos

    def get_swipe_speed(self):
        """Returns the current swipe speed (pixels per frame)."""
        return self.swipe_speed

    def get_trail(self):
        """Returns the list of points in the sword trail."""
        return self.trail

    def draw_landmarks(self, screen):
        """Draws the picture-in-picture camera feed preview in the bottom left corner."""
        if self.use_mouse:
            return
            
        with self.lock:
            pip_surf = self.pip_surface
            
        if pip_surf is not None:
            # Draw border
            border_rect = pygame.Rect(18, HEIGHT - 200, 244, 184)
            pygame.draw.rect(screen, WHITE, border_rect, 2, border_radius=4)
            # Draw camera feed
            screen.blit(pip_surf, (20, HEIGHT - 198))

    def release(self):
        """Releases the camera capture."""
        self.running = False
        if not self.use_mouse:
            self.capture_thread.join(timeout=1.0)
            if self.cap.isOpened():
                self.cap.release()
        self.hands.close()
