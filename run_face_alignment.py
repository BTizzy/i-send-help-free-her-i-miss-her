#!/usr/bin/env python3
"""Detect blinks using the face_alignment library's landmarks."""
import json
import face_alignment
import cv2
import numpy as np


def eye_aspect_ratio(eye):
    A = np.linalg.norm(eye[1] - eye[5])
    B = np.linalg.norm(eye[2] - eye[4])
    C = np.linalg.norm(eye[0] - eye[3])
    return (A + B) / (2.0 * C)


def analyze(video_path, out_json='blinks_fa.json'):
    fa = face_alignment.FaceAlignment(face_alignment.LandmarksType._2D, flip_input=False, device='cpu')
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    blink_events = []
    closed_count = 0
    in_blink = False
    blink_start = None
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        preds = fa.get_landmarks(img)
        ear = None
        if preds and preds[0] is not None:
            lm = preds[0]
            leftEye = lm[36:42]
            rightEye = lm[42:48]
            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)
            ear = (leftEAR + rightEAR) / 2.0

        # simple thresholding: compute median EAR after some frames
        if frame_idx < 30:
            # accumulate
            if frame_idx == 29:
                # compute base threshold
                pass

        if ear is not None and ear < 0.22:
            closed_count += 1
            if not in_blink and closed_count >= 2:
                in_blink = True
                blink_start = frame_idx
        else:
            if in_blink:
                blink_end = frame_idx - 1
                start_s = blink_start / fps
                end_s = blink_end / fps
                blink_events.append({"start_s": start_s, "end_s": end_s, "duration_s": end_s - start_s})
            in_blink = False
            closed_count = 0

        frame_idx += 1

    cap.release()
    with open(out_json, 'w') as f:
        json.dump(blink_events, f, indent=2)
    print(f'Wrote {len(blink_events)} blinks to {out_json}')
    return blink_events


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('video')
    p.add_argument('--out', default='blinks_fa.json')
    args = p.parse_args()
    analyze(args.video, args.out)
