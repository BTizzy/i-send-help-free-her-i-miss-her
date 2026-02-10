"""Extract per-eye EAR from video using dlib 68-point landmarks."""
import cv2
import dlib
import csv
import numpy as np
from imutils import face_utils
from scipy.spatial import distance as dist

def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

(lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
(rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

cap = cv2.VideoCapture("post.mp4")
fps = cap.get(cv2.CAP_PROP_FPS)
total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"Video: {fps:.0f} FPS, {total} frames")

rows = []
frame_num = 0
last_shape = None

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    rects = detector(gray, 0)
    
    if len(rects) > 0:
        shape = predictor(gray, rects[0])
        shape = face_utils.shape_to_np(shape)
        last_shape = shape
    elif last_shape is not None:
        shape = last_shape
    else:
        frame_num += 1
        continue
    
    leftEye = shape[lStart:lEnd]
    rightEye = shape[rStart:rEnd]
    
    leftEAR = eye_aspect_ratio(leftEye)
    rightEAR = eye_aspect_ratio(rightEye)
    avgEAR = (leftEAR + rightEAR) / 2.0
    
    rows.append({
        'frame': frame_num,
        'time_s': round(frame_num / fps, 4),
        'ear_left': round(leftEAR, 5),
        'ear_right': round(rightEAR, 5),
        'ear_avg': round(avgEAR, 5),
    })
    
    if frame_num % 200 == 0:
        print(f"  Frame {frame_num}/{total} ({100*frame_num/total:.0f}%)")
    
    frame_num += 1

cap.release()

with open('ear_pereye.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['frame', 'time_s', 'ear_left', 'ear_right', 'ear_avg'])
    writer.writeheader()
    writer.writerows(rows)

print(f"\nDone. Wrote {len(rows)} rows to ear_pereye.csv")
