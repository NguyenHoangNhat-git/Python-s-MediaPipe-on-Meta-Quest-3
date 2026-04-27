import cv2
import mss
import mediapipe as mp
import numpy as np
import time
from utils.window_capture import get_quest_window, capture_frame
from utils.network import QuestNetworkBridge
from utils.visuals import draw_hand_skeletons, draw_gesture_hud

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

WINDOW_NAME = "Quest 3 MediaPipe Receiver"
net = QuestNetworkBridge()
net.start()

def get_finger_states(landmarks):
    # landmarks is a list of 21 NormalizedLandmark objects
    # Returns a list of booleans [Thumb, Index, Middle, Ring, Pinky]
    states = []
    
    # Thumb (Horizontal check)
    # Compare tip (4) to the MCP joint (2)
    states.append(landmarks[4].x < landmarks[2].x) # Depends on hand (L/R)
    
    # Other 4 fingers (Vertical check)
    for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
        states.append(landmarks[tip].y < landmarks[pip].y)
        
    return states

# --- MEDIAPIPE TASKS SETUP ---
base_options = python.BaseOptions(model_asset_path='gesture_recognizer.task')
# We use IMAGE mode for a simple loop, or LIVE_STREAM for better performance
options = vision.GestureRecognizerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.IMAGE,
    num_hands=2
)
recognizer = vision.GestureRecognizer.create_from_options(options)

sct = mss.mss()
win = None

try:
    while True:
        if not win: win = get_quest_window(WINDOW_NAME)
        frame = capture_frame(sct, win)

        if frame is None:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "SEARCHING FOR SOURCE...", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
        else:
            # 1. Convert to MediaPipe Image
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

            # 2. Run Inference
            gesture_result = recognizer.recognize(mp_image)

            # 3. Process Gestures and override net.telemetry
            # This allows us to use your existing draw_fusion_hud function!
            if gesture_result.gestures:
                for i, hand_gestures in enumerate(gesture_result.gestures):
                    # MediaPipe doesn't always know L/R reliably in Task API without extra logic
                    # For now, we'll map index 0 to 'L' and 1 to 'R' for the HUD
                    label = "L" if i == 0 else "R"
                    top_gesture = hand_gestures[0].category_name
                    
                    # Update local telemetry state based on Python detection
                    net.telemetry[label]["is_pinch"] = 1 if top_gesture == "Closed_Fist" else 0
                    net.telemetry[label]["point"] = 1 if top_gesture == "Pointing_Up" else 0
                    net.telemetry[label]["is_grab"] = 1 if top_gesture == "Victory" else 0 # Example mapping

            # 4. Render (Pass dummy/empty objectron results if not using it in this script)
            # Or you can re-add Objectron initialization if you want both.
            frame = draw_hand_skeletons(frame, gesture_result)
            frame = draw_gesture_hud(frame, gesture_result, net.telemetry)

            if gesture_result.hand_landmarks:
                for hand_lms in gesture_result.hand_landmarks:
                    fingers = get_finger_states(hand_lms)
                    
                    # Logic Mapping
                    if all(fingers):
                        gesture = "OPEN_PALM"
                    elif not any(fingers[1:]): # Index to Pinky closed
                        gesture = "FIST"
                    elif fingers[1] and not any(fingers[2:]):
                        gesture = "POINTING"
                    else:
                        gesture = "UNKNOWN"
                        
                    print(f"Hand State: {gesture}")

        cv2.imshow(WINDOW_NAME, frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

finally:
    recognizer.close()
    cv2.destroyAllWindows()