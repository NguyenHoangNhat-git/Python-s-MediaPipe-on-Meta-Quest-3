import cv2
import mediapipe as mp

mp_objectron = mp.solutions.objectron
mp_drawing = mp.solutions.drawing_utils

# Initialize Objectron
objectron = mp_objectron.Objectron(
    static_image_mode=False,
    max_num_objects=2,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.8,
    model_name='Chair'  # Options: 'Shoe', 'Chair', 'Cup', 'Camera'
)

cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Convert BGR to RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = objectron.process(rgb)

    if results.detected_objects:
        for detected_object in results.detected_objects:
            # Draw 3D bounding box
            mp_drawing.draw_landmarks(
                frame,
                detected_object.landmarks_2d,
                mp_objectron.BOX_CONNECTIONS
            )

            # Draw axis (pose orientation)
            mp_drawing.draw_axis(
                frame,
                detected_object.rotation,
                detected_object.translation
            )

    cv2.imshow("Object Pose (Objectron)", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()