import cv2
import mss
import mediapipe as mp
import numpy as np
from utils.window_capture import get_quest_window, capture_frame
from utils.network import QuestNetworkBridge
from utils.visuals_old import draw_fusion_hud # Import the new helper

WINDOW_NAME = "MetaQuest3 + Unity + MediaPipe Python (Legacy)"
net = QuestNetworkBridge()
net.start()

# MediaPipe Legacy Setup
mp_objectron = mp.solutions.objectron
objectron = mp_objectron.Objectron(
    static_image_mode=False, 
    max_num_objects=1, 
    min_detection_confidence=0.3, 
    model_name='Chair'
)
sct = mss.mss()
win = None

try:
    while True:
        if not win: win = get_quest_window(WINDOW_NAME)
        frame = capture_frame(sct, win)

        if frame is None:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "SEARCHING FOR SOURCE...", (50, 240), 1, 1, (0,0,255), 2)
        else:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False # Optimization
            results = objectron.process(rgb)
            rgb.flags.writeable = True

            # 1. Update Unity Feedback
            if results.detected_objects:
                for obj in results.detected_objects:
                    # Use a high-precision string for the corners
                    # landmarks_3d gives coordinates in Camera-Space
                    corners = []
                    for i in range(1, 9):  # Points 1 through 8
                        pt = obj.landmarks_3d.landmark[i]
                        corners.append(f"{pt.x:.4f},{pt.y:.4f},{pt.z:.4f}")
                    
                    # Send to Unity
                    msg = "CHAIR_BOX:" + "|".join(corners)
                    print("Sending to Unity:", msg)  # Debug print
                    net.send_to_unity(msg)

            # 2. Render all indicators (Box + Axis + HUD)
            frame = draw_fusion_hud(frame, results, net.telemetry)

        cv2.imshow(WINDOW_NAME, frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break
finally:
    objectron.close()
    cv2.destroyAllWindows()