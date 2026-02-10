#!/usr/bin/env python3
import json
import csv
import os
import cv2

BLINKS_JSON = 'blinks_raw.json'
VIDEO = 'post.mp4'

def main():
    with open(BLINKS_JSON) as f:
        blinks = json.load(f)

    # write CSV
    with open('blinks.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['index','start_s','duration_s','end_s'])
        for i,b in enumerate(blinks, start=1):
            w.writerow([i, b['start_s'], b['duration_s'], b.get('end_s', b['start_s'] + b['duration_s'])])

    # extract frame near each blink midpoint and save images
    os.makedirs('blink_frames', exist_ok=True)
    cap = cv2.VideoCapture(VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    for i,b in enumerate(blinks, start=1):
        mid = b['start_s'] + b['duration_s']/2.0
        frame_idx = int(round(mid * fps))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            continue
        # annotate
        cv2.putText(frame, f"blink {i} t={b['start_s']:.2f}s dur={b['duration_s']:.3f}s", (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0),2)
        outp = os.path.join('blink_frames', f'blink_{i:03d}.png')
        cv2.imwrite(outp, frame)

    cap.release()
    print(f'Wrote blinks.csv and {len(blinks)} frames into blink_frames/')

if __name__ == '__main__':
    main()
