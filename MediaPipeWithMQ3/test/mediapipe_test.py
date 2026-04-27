import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

# ── Model ─────────────────────────────────────────────────────────────────────
MODEL_URL  = (
    "https://storage.googleapis.com/mediapipe-models/object_detector/"
    "efficientdet_lite0/int8/1/efficientdet_lite0.tflite"
)
MODEL_PATH = Path("efficientdet_lite0.tflite")

if not MODEL_PATH.exists():
    print("Downloading EfficientDet-Lite0 model …")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("Done.")

# ── Palette – one colour per class index (cycles if > 20 classes) ─────────────
PALETTE = [
    (255,  82,  82), (255, 168,  50), ( 50, 205, 154), ( 50, 153, 255),
    (178,  50, 255), (255,  50, 178), ( 50, 255,  82), (255, 230,  50),
    ( 50, 230, 255), (255, 130, 130), (130, 255, 130), (130, 130, 255),
    (255, 200,   0), (  0, 255, 200), (200,   0, 255), (255,   0, 100),
    (  0, 200, 255), (200, 255,   0), (100,   0, 255), (  0, 100, 255),
]

_label_colour_cache: dict[str, tuple] = {}

def colour_for(label: str) -> tuple:
    if label not in _label_colour_cache:
        idx = len(_label_colour_cache) % len(PALETTE)
        _label_colour_cache[label] = PALETTE[idx]
    return _label_colour_cache[label]


# ── Drawing ───────────────────────────────────────────────────────────────────
def draw_detection(frame, detection) -> None:
    h, w = frame.shape[:2]
    bbox   = detection.bounding_box
    cat    = detection.categories[0]
    label  = cat.category_name or f"cls{cat.index}"
    score  = cat.score
    colour = colour_for(label)

    x1 = int(bbox.origin_x)
    y1 = int(bbox.origin_y)
    x2 = int(bbox.origin_x + bbox.width)
    y2 = int(bbox.origin_y + bbox.height)

    # Bounding box
    cv2.rectangle(frame, (x1, y1), (x2, y2), colour, 2)

    # Label badge
    text      = f"{label}  {score:.0%}"
    font      = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.55
    thickness  = 1
    (tw, th), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    pad = 4
    by1 = max(y1 - th - pad * 2, 0)
    by2 = y1
    cv2.rectangle(frame, (x1, by1), (x1 + tw + pad * 2, by2), colour, -1)
    cv2.putText(frame, text, (x1 + pad, by2 - pad // 2),
                font, font_scale, (0, 0, 0), thickness, cv2.LINE_AA)

    # Centre dot
    cx = (x1 + x2) // 2
    cy = (y1 + y2) // 2
    cv2.circle(frame, (cx, cy), 4, colour, -1)


def draw_hud(frame, fps: float, n_objects: int) -> None:
    cv2.rectangle(frame, (8, 8), (210, 42), (20, 20, 20), -1)
    cv2.putText(frame,
                f"FPS {fps:5.1f}   objects {n_objects}",
                (14, 32), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 1, cv2.LINE_AA)


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    options = mp_vision.ObjectDetectorOptions(
        base_options=mp_python.BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=mp_vision.RunningMode.VIDEO,
        max_results=10,
        score_threshold=0.4,
    )

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Cannot open webcam.")

    prev = time.time()

    with mp_vision.ObjectDetector.create_from_options(options) as detector:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Inference
            rgb        = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image   = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp  = int(time.time() * 1000)
            result     = detector.detect_for_video(mp_image, timestamp)

            # Draw
            for det in result.detections:
                draw_detection(frame, det)

            now  = time.time()
            fps  = 1.0 / max(now - prev, 1e-6)
            prev = now
            draw_hud(frame, fps, len(result.detections))

            cv2.imshow("MediaPipe Object Detection  [q = quit]", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()