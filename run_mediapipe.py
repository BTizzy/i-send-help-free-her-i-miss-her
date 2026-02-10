#!/usr/bin/env python3
"""Detect blinks using MediaPipe FaceMesh and export blink events.

Produces `blinks_mediapipe.json` and an optional CSV of EAR over time.
"""
import json
import math
import sys
import numpy as np
import cv2

try:
    import mediapipe as mp
except Exception as e:
    raise RuntimeError("mediapipe is required in the venv") from e


def two_means(vals):
    if not vals:
        return None
    a = min(vals)
    b = max(vals)
    for _ in range(50):
        g1 = [v for v in vals if abs(v - a) <= abs(v - b)]
        g2 = [v for v in vals if abs(v - a) > abs(v - b)]
        if not g1 or not g2:
            break
        na = sum(g1) / len(g1)
        nb = sum(g2) / len(g2)
        if abs(na - a) < 1e-6 and abs(nb - b) < 1e-6:
            break
        a, b = na, nb
    return min(a, b), max(a, b)


def analyze(video_path: str, out_json: str = "blinks_mediapipe.json", ear_csv: str = "ear_timeseries.csv"):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    # Prefer the Tasks API (FaceLandmarker). If unavailable, fall back to
    # the legacy solutions.face_mesh API.
    ears = []  # (frame_idx, time_s, ear)
    frame_idx = 0

    try:
        # Tasks API
        from mediapipe.tasks import python as mp_tasks_python
        from mediapipe.tasks.python import vision as mp_vision

        # Ensure a local model is available; download if missing
        model_path = 'face_landmarker.task'
        model_url = 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task'
        import os
        if not os.path.exists(model_path):
            print('Downloading MediaPipe face_landmarker model...')
            import urllib.request
            urllib.request.urlretrieve(model_url, model_path)

        BaseOptions = mp_tasks_python.BaseOptions
        FaceLandmarkerOptions = mp_vision.FaceLandmarkerOptions
        RunningMode = mp_vision.RunningMode

        options = FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=model_path),
                                        running_mode=RunningMode.VIDEO,
                                        num_faces=1,
                                        min_face_detection_confidence=0.5,
                                        min_tracking_confidence=0.5)

        # Use the context manager to ensure resources are freed
        with mp_vision.FaceLandmarker.create_from_options(options) as landmarker:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                h, w = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # Create mediapipe Image from numpy array
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                ts_ms = int(round((frame_idx / fps) * 1000.0))
                result = landmarker.detect_for_video(mp_image, ts_ms)
                if result and result.face_landmarks:
                    lm = result.face_landmarks[0].landmark
                    # Use common face-mesh eye indices
                    left_idxs = [33, 160, 158, 133, 153, 144]
                    right_idxs = [263, 387, 385, 362, 380, 373]

                    def get_point(idx):
                        p = lm[idx]
                        return (p.x * w, p.y * h)

                    lpts = [get_point(i) for i in left_idxs]
                    rpts = [get_point(i) for i in right_idxs]

                    def ear_from_pts(pts):
                        # EAR = (||p2-p6|| + ||p3-p5||) / (2*||p1-p4||)
                        import math
                        p1, p2, p3, p4, p5, p6 = pts
                        def d(a, b):
                            return math.hypot(a[0]-b[0], a[1]-b[1])
                        return (d(p2, p6) + d(p3, p5)) / (2.0 * (d(p1, p4) + 1e-6))

                    left_ear = ear_from_pts(lpts)
                    right_ear = ear_from_pts(rpts)
                    ear = float((left_ear + right_ear) / 2.0)
                    ears.append((frame_idx, frame_idx / fps, ear))
                frame_idx += 1
            cap.release()

    except Exception:
        # Fallback: legacy face_mesh API (older mediapipe installs)
        try:
            mp_face_mesh = mp.solutions.face_mesh
            fm = mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1,
                                       refine_landmarks=True, min_detection_confidence=0.5,
                                       min_tracking_confidence=0.5)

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
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = fm.process(rgb)
                if res.multi_face_landmarks:
                    lm = res.multi_face_landmarks[0].landmark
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
                    ears.append((frame_idx, frame_idx / fps, ear))
                frame_idx += 1

            cap.release()
            try:
                fm.close()
            except Exception:
                pass
        except Exception:
            raise RuntimeError('MediaPipe FaceLandmarker/methods are not available in this environment')

    if not ears:
        raise RuntimeError("No faces detected in video frames; MediaPipe failed to find a face")

    ear_vals = [e for (_, _, e) in ears]
    centers = two_means(ear_vals)
    if centers:
        thresh = (centers[0] + centers[1]) / 2.0
    else:
        thresh = np.median(ear_vals) * 0.6

    # Build blink events by thresholding
    min_closed_frames = max(1, int(round(0.05 * fps)))
    merge_gap_s = 0.08

    blink_events = []
    closed_count = 0
    in_blink = False
    blink_start_frame = None
    # create a map from frame idx -> ear
    ear_map = {fi: val for (fi, _, val) in ears}
    last_frame = ears[-1][0]
    for fi in range(0, last_frame + 1):
        ear = ear_map.get(fi, None)
        closed = ear is not None and ear < thresh
        if closed:
            closed_count += 1
            if not in_blink and closed_count >= min_closed_frames:
                in_blink = True
                blink_start_frame = fi - closed_count + 1
        else:
            if in_blink:
                blink_end_frame = fi - 1
                start_s = blink_start_frame / fps
                end_s = blink_end_frame / fps
                blink_events.append({"start_s": start_s, "end_s": end_s, "duration_s": end_s - start_s})
            in_blink = False
            closed_count = 0

    if in_blink and blink_start_frame is not None:
        blink_end_frame = last_frame
        start_s = blink_start_frame / fps
        end_s = blink_end_frame / fps
        blink_events.append({"start_s": start_s, "end_s": end_s, "duration_s": end_s - start_s})

    # merge very close blinks
    merged = []
    cur = None
    for b in blink_events:
        if cur is None:
            cur = dict(**b)
        else:
            if b['start_s'] - cur['end_s'] <= merge_gap_s:
                cur['end_s'] = b['end_s']
                cur['duration_s'] = cur['end_s'] - cur['start_s']
            else:
                merged.append(cur)
                cur = dict(**b)
    if cur:
        merged.append(cur)

    # Save
    with open(out_json, 'w') as f:
        json.dump(merged, f, indent=2)

    # Save ear timeseries CSV
    with open(ear_csv, 'w') as f:
        f.write('frame_idx,time_s,ear\n')
        for fi, t, e in ears:
            f.write(f"{fi},{t:.6f},{e:.6f}\n")

    print(f"Wrote {len(merged)} blink events to {out_json} (threshold={thresh:.4f})")
    return merged


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('video')
    p.add_argument('--out', default='blinks_mediapipe.json')
    p.add_argument('--ear-csv', default='ear_timeseries.csv')
    args = p.parse_args()
    analyze(args.video, args.out, args.ear_csv)
