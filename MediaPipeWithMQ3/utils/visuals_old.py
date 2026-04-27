import cv2
import mediapipe as mp

mp_drawing = mp.solutions.drawing_utils
mp_objectron = mp.solutions.objectron

def draw_fusion_hud(frame, obj_results, telemetry):
    h, w = frame.shape[:2]

    # 1. Draw Objectron 3D Bounding Boxes & Axes
    if obj_results.detected_objects:
        for obj in obj_results.detected_objects:
            # Draw the 3D Box connections
            mp_drawing.draw_landmarks(
                frame,
                obj.landmarks_2d,
                mp_objectron.BOX_CONNECTIONS,
                landmark_drawing_spec=mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                connection_drawing_spec=mp_drawing.DrawingSpec(color=(255, 144, 30), thickness=2)
            )
            # Draw the rotation/translation axis
            mp_drawing.draw_axis(frame, obj.rotation, obj.translation)

    # 2. Draw Unity Telemetry Indicators
    for label, data in telemetry.items():
        y_off = 320 if label == "R" else 370
        
        # Determine Color based on state
        if data["is_grab"]:
            color = (0, 0, 255) # Red for Grab
            status = "GRABBING"
        elif data["point"]:
            color = (0, 255, 255) # Yellow for Point
            status = "POINTING"
        else:
            color = (255, 255, 255) # White for Idle
            status = "IDLE"

        txt = f"UNITY {label}: {status} (P:{data['pinch']:.1f} G:{data['grab']:.1f})"
        
        # UI Styling: Background shadow for readability
        (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (15, y_off - th - 8), (25 + tw, y_off + 8), (20, 20, 20), -1)
        cv2.putText(frame, txt, (20, y_off), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    return frame