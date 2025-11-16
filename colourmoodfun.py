import cv2
import mediapipe as mp
import numpy as np
import pyautogui
pyautogui.FAILSAFE = False

# Screen size for cursor mode
screen_w, screen_h = pyautogui.size()

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

cam = cv2.VideoCapture(0)

# Canvas for drawing
canvas = np.zeros((480, 640, 3), dtype=np.uint8)

# Default drawing settings
draw_color = (0, 0, 255)  # Red initially
draw_thickness = 8
eraser_thickness = 40

mode = "cursor"  # cursor / draw

# -----------------------------------------------------------
# Gesture Recognition Helpers
# -----------------------------------------------------------

def fingers_up(lm):
    """Returns a list of 5 booleans showing which fingers are up."""
    tips = [4, 8, 12, 16, 20]

    fingers = []

    # Thumb (x-coordinate comparison)
    fingers.append(lm[4].x < lm[3].x)

    # Other 4 fingers (y-coordinate comparison)
    for tip in tips[1:]:
        fingers.append(lm[tip].y < lm[tip - 2].y)

    return fingers  # [thumb, index, middle, ring, pinky]

# -----------------------------------------------------------
# Main Loop
# -----------------------------------------------------------

prev_x, prev_y = 0, 0

while True:
    ret, frame = cam.read()
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:

        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            lm = hand_landmarks.landmark

            # Get fingertip of index finger
            x = int(lm[8].x * w)
            y = int(lm[8].y * h)

            fingers = fingers_up(lm)

            # ---------------------------------------------------
            # 1. GESTURE CONTROL FOR COLORS + ERASER + MODES
            # ---------------------------------------------------

            # ✌ Two fingers up → RED
            if fingers[1] and fingers[2] and not fingers[3] and not fingers[4]:
                draw_color = (0, 0, 255)  # Red
                mode = "draw"

            # 🤟 Index + Pinky → BLUE
            if fingers[1] and not fingers[2] and not fingers[3] and fingers[4]:
                draw_color = (255, 0, 0)  # Blue
                mode = "draw"

            # 🖐 Open palm → Eraser
            if all(fingers):
                draw_color = (0, 0, 0)  # Black for erasing
                mode = "draw"

            # ✊ Fist → Cursor Mode
            if not any(fingers):
                mode = "cursor"

            # ---------------------------------------------------
            # 2. CURSOR MODE
            # ---------------------------------------------------
            if mode == "cursor":
                screen_x = int(lm[8].x * screen_w)
                screen_y = int(lm[8].y * screen_h)
                pyautogui.moveTo(screen_x, screen_y)

            # ---------------------------------------------------
            # 3. DRAWING MODE
            # ---------------------------------------------------
            if mode == "draw":
                if prev_x == 0 and prev_y == 0:
                    prev_x, prev_y = x, y

                # Eraser or Brush
                thickness = eraser_thickness if draw_color == (0, 0, 0) else draw_thickness

                cv2.line(canvas, (prev_x, prev_y), (x, y), draw_color, thickness)
                prev_x, prev_y = x, y
            else:
                prev_x, prev_y = 0, 0

    # Merge drawing with camera feed
    frame = cv2.addWeighted(frame, 0.7, canvas, 0.3, 0)

    # Information Display
    cv2.putText(frame, f"Mode: {mode}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.putText(frame, f"Color: {draw_color}", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("Air Paint + Cursor", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()
