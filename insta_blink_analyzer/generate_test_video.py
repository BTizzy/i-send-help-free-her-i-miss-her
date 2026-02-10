import cv2
import numpy as np
from typing import List, Tuple


def generate_video(path: str, duration_s: float = 5.0, fps: int = 30,
                   blinks: List[Tuple[float, float]] = None, size=(640, 480)):
    if blinks is None:
        blinks = [(0.5, 0.1), (1.2, 0.3), (2.0, 0.12), (3.0, 0.4)]

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(path, fourcc, fps, size)

    total_frames = int(duration_s * fps)
    blink_frames = []
    for s, d in blinks:
        start = int(round(s * fps))
        count = max(1, int(round(d * fps)))
        for f in range(start, start + count):
            blink_frames.append(f)

    for i in range(total_frames):
        frame = np.zeros((size[1], size[0], 3), dtype=np.uint8)
        center = (size[0] // 2, size[1] // 2)
        cv2.circle(frame, center, 140, (200, 180, 160), -1)

        eye_y = center[1] - 30
        left_x = center[0] - 60
        right_x = center[0] + 60

        if i in blink_frames:
            cv2.rectangle(frame, (left_x - 20, eye_y - 5), (left_x + 20, eye_y + 5), (10, 10, 10), -1)
            cv2.rectangle(frame, (right_x - 20, eye_y - 5), (right_x + 20, eye_y + 5), (10, 10, 10), -1)
        else:
            cv2.ellipse(frame, (left_x, eye_y), (20, 12), 0, 0, 360, (255, 255, 255), -1)
            cv2.ellipse(frame, (right_x, eye_y), (20, 12), 0, 0, 360, (255, 255, 255), -1)
            cv2.circle(frame, (left_x, eye_y), 6, (10, 10, 10), -1)
            cv2.circle(frame, (right_x, eye_y), 6, (10, 10, 10), -1)

        out.write(frame)

    out.release()
