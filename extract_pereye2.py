"""Extract per-eye EAR from video using dlib - streaming write."""
import cv2, dlib, csv, sys
import numpy as np
from imutils import face_utils
from scipy.spatial import distance as dist

def ear(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
(lS, lE) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
(rS, rE) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

cap = cv2.VideoCapture("post.mp4")
fps = cap.get(cv2.CAP_PROP_FPS)
total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"Video: {fps:.0f} FPS, {total} frames", flush=True)

f = open('ear_pereye.csv', 'w', newline='')
w = csv.writer(f)
w.writerow(['frame','time_s','ear_left','ear_right','ear_avg'])

fn = 0
last_s = None
while True:
    ret, frame = cap.read()
    if not ret:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    rects = detector(gray, 0)
    if len(rects) > 0:
        s = predictor(gray, rects[0])
        s = face_utils.shape_to_np(s)
        last_s = s
    elif last_s is not None:
        s = last_s
    else:
        fn += 1
        continue
    
    le = ear(s[lS:lE])
    re = ear(s[rS:rE])
    ae = (le + re) / 2.0
    w.writerow([fn, round(fn/fps, 4), round(le, 5), round(re, 5), round(ae, 5)])
    
    if fn % 500 == 0:
        f.flush()
        print(f"  {fn}/{total} ({100*fn/total:.0f}%)", flush=True)
    fn += 1

f.close()
cap.release()
print(f"Done. {fn} frames.", flush=True)
