import cv2
import json
from typing import List, Dict

try:
    import mediapipe as mp
except Exception:
    mp = None


def analyze_blinks(video_path: str, fps: float = None, threshold: float = 0.20, min_closed_frames: int = 2) -> List[Dict]:
    if mp is None:
        raise RuntimeError("mediapipe is required. Install with: pip install mediapipe")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {video_path}")

    video_fps = fps or cap.get(cv2.CAP_PROP_FPS) or 30.0
    frame_time = 1.0 / video_fps
    # Try to use MediaPipe FaceMesh; otherwise fall back to a Haar-based eye detector
    use_mediapipe = False
    face_mesh = None
    eye_cascade = None
    try:
        mp_face_mesh = mp.solutions.face_mesh
        face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1,
                                          refine_landmarks=True, min_detection_confidence=0.5)
        use_mediapipe = True
    except Exception:
        eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

    blink_events = []
    closed_counter = 0
    in_blink = False
    blink_start_frame = None
    frame_idx = 0

    # Landmark indices for eye top and bottom from MediaPipe (approximate)
    left_top = 159
    left_bottom = 145
    left_left = 33
    left_right = 133

    right_top = 386
    right_bottom = 374
    right_left = 362
    right_right = 263

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        h, w = frame.shape[:2]
        ear = None

        if use_mediapipe:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb)
            if results.multi_face_landmarks:
                lm = results.multi_face_landmarks[0].landmark
                # Left eye
                lx_top = lm[left_top].y * h
                lx_bottom = lm[left_bottom].y * h
                lx_left = lm[left_left].x * w
                lx_right = lm[left_right].x * w
                left_ear = (lx_bottom - lx_top) / (lx_right - lx_left + 1e-6)

                rx_top = lm[right_top].y * h
                rx_bottom = lm[right_bottom].y * h
                rx_left = lm[right_left].x * w
                rx_right = lm[right_right].x * w
                right_ear = (rx_bottom - rx_top) / (rx_right - rx_left + 1e-6)

                ear = float((left_ear + right_ear) / 2.0)
        else:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            eyes = eye_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
            if len(eyes) >= 2:
                eyes_sorted = sorted(eyes, key=lambda e: e[2] * e[3], reverse=True)[:2]
                heights = [e[3] for e in eyes_sorted]
                widths = [e[2] for e in eyes_sorted]
                ear = float(sum(heights) / len(heights) / (sum(widths) / len(widths) + 1e-6))

        closed = ear is not None and ear < threshold

        if closed:
            closed_counter += 1
            if not in_blink and closed_counter >= min_closed_frames:
                in_blink = True
                blink_start_frame = frame_idx - closed_counter + 1
        else:
            if in_blink:
                blink_end_frame = frame_idx - 1
                start_s = blink_start_frame * frame_time
                end_s = blink_end_frame * frame_time
                blink_events.append({"start_s": start_s, "end_s": end_s, "duration_s": end_s - start_s})
            closed_counter = 0
            in_blink = False

        frame_idx += 1

    if in_blink and blink_start_frame is not None:
        blink_end_frame = frame_idx - 1
        start_s = blink_start_frame * frame_time
        end_s = blink_end_frame * frame_time
        blink_events.append({"start_s": start_s, "end_s": end_s, "duration_s": end_s - start_s})

    cap.release()
    if face_mesh:
        face_mesh.close()
    return blink_events


def save_blinks_json(blink_events: List[Dict], out_path: str):
    with open(out_path, "w") as f:
        json.dump(blink_events, f, indent=2)
