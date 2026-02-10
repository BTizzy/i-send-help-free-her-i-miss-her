#!/usr/bin/env python3
"""
Morse Code Blink Decoder
Analyzes a video for eye blinks and decodes them as Morse code.
Usage: python blink_morse.py --video <path_to_video>
"""

import cv2
import dlib
import argparse
import time
import numpy as np
from scipy.spatial import distance as dist
from imutils import face_utils
from collections import OrderedDict

# ============================================================
# MORSE CODE DICTIONARY
# ============================================================
MORSE_TO_CHAR = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E',
    '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I', '.---': 'J',
    '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O',
    '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T',
    '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y',
    '--..': 'Z', '.----': '1', '..---': '2', '...--': '3',
    '....-': '4', '.....': '5', '-....': '6', '--...': '7',
    '---..': '8', '----.': '9', '-----': '0',
    '.-.-.-': '.', '--..--': ',', '..--..': '?', '.----.': "'",
    '-.-.--': '!', '-..-.': '/', '-.--.': '(', '-.--.-': ')',
    '.-...': '&', '---...': ':', '-.-.-.': ';', '-...-': '=',
    '.-.-.': '+', '-....-': '-', '..--.-': '_', '.-..-.': '"',
    '...-..-': '$', '.--.-.': '@'
}

# ============================================================
# EYE ASPECT RATIO (EAR)
# ============================================================
def eye_aspect_ratio(eye):
    """
    Compute the Eye Aspect Ratio (EAR) given 6 (x,y) landmarks.
    EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)
    """
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

# ============================================================
# CONFIGURABLE THRESHOLDS — TUNE THESE IF NEEDED
# ============================================================
EAR_THRESHOLD = 0.22        # Below this = eyes closed (blink)
DOT_MAX_SEC = 0.4           # Blink duration <= this = dot (.)
DASH_MIN_SEC = 0.4          # Blink duration >  this = dash (-)
LETTER_GAP_SEC = 1.0        # Pause between blinks >= this = new letter
WORD_GAP_SEC = 2.5          # Pause between blinks >= this = new word (space)
MIN_BLINK_FRAMES = 2        # Minimum consecutive closed frames to count as blink

# ============================================================
# MAIN
# ============================================================
def main():
    parser = argparse.ArgumentParser(description="Decode Morse code from eye blinks in a video.")
    parser.add_argument("--video", required=True, help="Path to input video file")
    parser.add_argument("--predictor", default="shape_predictor_68_face_landmarks.dat",
                        help="Path to dlib shape predictor model")
    parser.add_argument("--show", action="store_true", help="Show video playback with annotations")
    parser.add_argument("--debug", action="store_true", help="Print per-frame EAR values")
    parser.add_argument("--out-blinks", help="Write detected blinks as JSON (start_s,end_s,duration_s)")
    args = parser.parse_args()

    # Load dlib face detector + landmark predictor
    print("[INFO] Loading face detector and landmark predictor...")
    detector = dlib.get_frontal_face_detector()
    predictor = dlib.shape_predictor(args.predictor)

    # Grab eye landmark indices
    (lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
    (rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

    # Open video
    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        print(f"[ERROR] Cannot open video: {args.video}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0:
        fps = 30.0  # fallback
    frame_duration = 1.0 / fps
    print(f"[INFO] Video FPS: {fps:.1f}")

    # State tracking
    blink_active = False
    blink_start_frame = 0
    blink_frame_count = 0
    last_blink_end_time = 0.0
    current_morse = ""       # dots and dashes for current letter
    decoded_text = ""        # final decoded string
    blink_log = []           # list of (start_time, duration, dot_or_dash)
    raw_blinks = []          # list of dicts {start_s, duration_s, end_s}
    frame_num = 0

    print("[INFO] Processing frames...")
    print("=" * 60)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        current_time = frame_num * frame_duration
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = detector(gray, 0)

        ear = None
        if len(faces) > 0:
            # Use the first/largest face
            face = faces[0]
            shape = predictor(gray, face)
            shape = face_utils.shape_to_np(shape)

            leftEye = shape[lStart:lEnd]
            rightEye = shape[rStart:rEnd]
            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)
            ear = (leftEAR + rightEAR) / 2.0

            if args.debug and frame_num % 5 == 0:
                print(f"  Frame {frame_num:5d} | Time {current_time:6.2f}s | EAR: {ear:.3f} {'<< CLOSED' if ear < EAR_THRESHOLD else ''}")

            # --- Blink state machine ---
            if ear < EAR_THRESHOLD:
                if not blink_active:
                    blink_active = True
                    blink_start_frame = frame_num
                    blink_frame_count = 0
                blink_frame_count += 1
            else:
                if blink_active and blink_frame_count >= MIN_BLINK_FRAMES:
                    # Blink just ended
                    blink_duration = blink_frame_count * frame_duration
                    blink_start_time = blink_start_frame * frame_duration
                    gap_since_last = blink_start_time - last_blink_end_time if last_blink_end_time > 0 else 0

                    # Check gaps first (before adding new symbol)
                    if last_blink_end_time > 0:
                        if gap_since_last >= WORD_GAP_SEC:
                            # Decode current letter, add space
                            if current_morse:
                                char = MORSE_TO_CHAR.get(current_morse, f'[{current_morse}]')
                                decoded_text += char
                                print(f"  >> Letter: '{current_morse}' -> {char}")
                                current_morse = ""
                            decoded_text += " "
                            print(f"  >> [WORD GAP {gap_since_last:.2f}s]")
                        elif gap_since_last >= LETTER_GAP_SEC:
                            # Decode current letter
                            if current_morse:
                                char = MORSE_TO_CHAR.get(current_morse, f'[{current_morse}]')
                                decoded_text += char
                                print(f"  >> Letter: '{current_morse}' -> {char}")
                                current_morse = ""

                    # Classify this blink (symbol) but also record raw timings
                    symbol = "." if blink_duration <= DOT_MAX_SEC else "-"
                    current_morse += symbol
                    blink_log.append((blink_start_time, blink_duration, symbol))
                    raw_blinks.append({"start_s": blink_start_time, "duration_s": blink_duration, "end_s": blink_start_time + blink_duration})
                    print(f"  BLINK @ {blink_start_time:6.2f}s | Duration: {blink_duration:.3f}s | Symbol: {symbol} | Gap: {gap_since_last:.2f}s")

                    last_blink_end_time = current_time

                blink_active = False
                blink_frame_count = 0

            # Draw annotations if showing
            if args.show:
                leftHull = cv2.convexHull(leftEye)
                rightHull = cv2.convexHull(rightEye)
                cv2.drawContours(frame, [leftHull], -1, (0, 255, 0), 1)
                cv2.drawContours(frame, [rightHull], -1, (0, 255, 0), 1)
                cv2.putText(frame, f"EAR: {ear:.2f}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                cv2.putText(frame, f"Morse: {current_morse}", (10, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
                cv2.putText(frame, f"Text: {decoded_text}", (10, 90),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        if args.show:
            cv2.imshow("Blink Morse Decoder", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        frame_num += 1

    # Flush remaining morse buffer
    if current_morse:
        char = MORSE_TO_CHAR.get(current_morse, f'[{current_morse}]')
        decoded_text += char
        print(f"  >> Letter: '{current_morse}' -> {char}")

    cap.release()
    if args.show:
        cv2.destroyAllWindows()

    # ============================================================
    # RESULTS
    # ============================================================
    print("=" * 60)
    print(f"\n[RESULTS]")
    print(f"  Total frames processed: {frame_num}")
    print(f"  Total blinks detected:  {len(blink_log)}")
    print(f"  Video duration:         {frame_num * frame_duration:.1f}s")
    print(f"\n  Blink Log:")
    for i, (t, dur, sym) in enumerate(blink_log):
        print(f"    {i+1:3d}. t={t:6.2f}s  dur={dur:.3f}s  {'DOT' if sym == '.' else 'DASH'}")
    print(f"\n  *** DECODED MESSAGE: {decoded_text.strip()} ***\n")

    # Also dump raw morse
    print(f"  Raw Morse sequence (by letter): ", end="")
    # reconstruct from log with gaps
    # (for reference)
    print("See blink log above for full detail.")

    # Optionally write raw blinks to JSON for external processing
    if args.out_blinks:
        import json
        with open(args.out_blinks, 'w') as f:
            json.dump(raw_blinks, f, indent=2)
        print(f"Wrote {len(raw_blinks)} raw blink events to {args.out_blinks}")


if __name__ == "__main__":
    main()
