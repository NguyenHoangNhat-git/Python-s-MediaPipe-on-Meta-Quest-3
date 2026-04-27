import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision import drawing_utils as mp_drawing
from mediapipe.tasks.python.vision import drawing_styles as mp_drawing_styles

def draw_hand_skeletons(frame, gesture_result):
    """
    Draws hand skeletons using the official vision constants for connections.
    """
    if not gesture_result or not gesture_result.hand_landmarks:
        return frame

    # Loop through each detected hand
    for hand_landmarks in gesture_result.hand_landmarks:
        # The modern API uses HandLandmarkerConnections.HAND_CONNECTIONS 
        # as the official skeleton map
        mp_drawing.draw_landmarks(
            frame,
            hand_landmarks,
            vision.HandLandmarksConnections.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style()
        )
    return frame

def draw_gesture_hud(frame, gesture_result, telemetry):
    """
    Standard HUD for fusion visualization.
    """
    h, w, _ = frame.shape
    
    # 1. AI Detected Gestures
    if gesture_result.gestures:
        for i, hand_gestures in enumerate(gesture_result.gestures):
            category = hand_gestures[0].category_name
            score = hand_gestures[0].score
            cv2.putText(frame, f"AI {i}: {category} ({score:.2f})", (20, 50 + (i * 40)), 
                        cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 255, 0), 2)

    # 2. Telemetry HUD
    for i, (label, data) in enumerate(telemetry.items()):
        y_pos = h - 40 - (i * 45)
        color = (0, 0, 255) if data["is_grab"] else (0, 255, 255) if data["point"] else (255, 255, 255)
        status = "GRAB" if data["is_grab"] else "POINT" if data["point"] else "IDLE"

        msg = f"UNITY {label}: {status}"
        (tw, th), _ = cv2.getTextSize(msg, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (10, y_pos - th - 10), (20 + tw, y_pos + 10), (40, 40, 40), -1)
        cv2.putText(frame, msg, (15, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    return frame