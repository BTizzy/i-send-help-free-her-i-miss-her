#!/usr/bin/env python3
"""
Aggressive blink detector — designed to catch micro-blinks that 
standard EAR threshold detection misses.

Multiple detection strategies combined:
1. Standard EAR threshold (but higher threshold & min 1 frame)
2. EAR derivative (rapid drops = blink onset)  
3. Adaptive threshold (rolling baseline)
4. Peak detection on inverted EAR (scipy find_peaks)

Outputs a comprehensive blinks JSON with all detected events.
"""

import cv2
import dlib
import json
import sys
import numpy as np
from scipy.spatial import distance as dist
from scipy.signal import find_peaks, savgol_filter
from scipy.ndimage import uniform_filter1d
from imutils import face_utils

# ============================================================
def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

# ============================================================
def main():
    video_path = "post.mp4"
    predictor_path = "shape_predictor_68_face_landmarks.dat"
    output_path = "blinks_aggressive.json"
    ear_ts_path = "ear_timeseries_aggressive.csv"

    print("[INFO] Loading face detector and landmark predictor...")
    detector = dlib.get_frontal_face_detector()
    predictor = dlib.shape_predictor(predictor_path)

    (lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
    (rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_dur = 1.0 / fps
    print(f"[INFO] FPS: {fps:.1f}, Total frames: {total_frames}, Duration: {total_frames/fps:.1f}s")

    # ---- Pass 1: Extract per-frame EAR for BOTH eyes separately ----
    print("[INFO] Pass 1: Extracting EAR time series...")
    ear_left_all = []
    ear_right_all = []
    ear_avg_all = []
    times_all = []

    frame_num = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        t = frame_num * frame_dur
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = detector(gray, 0)

        if len(faces) > 0:
            shape = predictor(gray, faces[0])
            shape = face_utils.shape_to_np(shape)
            leftEye = shape[lStart:lEnd]
            rightEye = shape[rStart:rEnd]
            le = eye_aspect_ratio(leftEye)
            re = eye_aspect_ratio(rightEye)
            avg = (le + re) / 2.0
        else:
            # No face — use last known value or NaN
            le = ear_left_all[-1] if ear_left_all else 0.3
            re = ear_right_all[-1] if ear_right_all else 0.3
            avg = (le + re) / 2.0

        ear_left_all.append(le)
        ear_right_all.append(re)
        ear_avg_all.append(avg)
        times_all.append(t)

        frame_num += 1
        if frame_num % 500 == 0:
            print(f"  ... frame {frame_num}/{total_frames}")

    cap.release()

    ear = np.array(ear_avg_all)
    ear_l = np.array(ear_left_all)
    ear_r = np.array(ear_right_all)
    times = np.array(times_all)
    N = len(ear)
    print(f"[INFO] Extracted {N} frames of EAR data")
    print(f"  EAR avg: min={ear.min():.3f} max={ear.max():.3f} mean={ear.mean():.3f} median={np.median(ear):.3f}")

    # Save EAR time series
    with open(ear_ts_path, 'w') as f:
        f.write("frame,time_s,ear_avg,ear_left,ear_right\n")
        for i in range(N):
            f.write(f"{i},{times[i]:.4f},{ear[i]:.4f},{ear_l[i]:.4f},{ear_r[i]:.4f}\n")
    print(f"[INFO] Saved EAR time series to {ear_ts_path}")

    # ---- Strategy 1: Multi-threshold detection ----
    print("\n[STRATEGY 1] Multi-threshold blink detection")
    
    def detect_threshold(ear_signal, threshold, min_frames=1):
        """Detect blinks as contiguous regions below threshold"""
        below = ear_signal < threshold
        blinks = []
        in_blink = False
        start = 0
        for i in range(len(ear_signal)):
            if below[i] and not in_blink:
                in_blink = True
                start = i
            elif not below[i] and in_blink:
                in_blink = False
                dur_frames = i - start
                if dur_frames >= min_frames:
                    blinks.append({
                        'start_frame': start,
                        'end_frame': i,
                        'start_s': float(times[start]),
                        'end_s': float(times[i]),
                        'duration_s': float(times[i] - times[start]),
                        'min_ear': float(ear_signal[start:i].min()),
                        'method': 'threshold'
                    })
                in_blink = False
        return blinks

    for thresh in [0.20, 0.22, 0.24, 0.26, 0.28]:
        for mf in [1, 2]:
            b = detect_threshold(ear, thresh, mf)
            print(f"  thresh={thresh:.2f} min_frames={mf}: {len(b)} blinks")

    # ---- Strategy 2: Peak detection on inverted EAR ----
    print("\n[STRATEGY 2] Peak detection (scipy find_peaks)")
    
    # Light smoothing
    ear_smooth = uniform_filter1d(ear, size=2)
    inv_ear = -ear_smooth

    for prom in [0.02, 0.03, 0.04, 0.05]:
        for dist_val in [2, 3, 4]:
            peaks, props = find_peaks(inv_ear, prominence=prom, distance=dist_val)
            print(f"  prom={prom:.2f} dist={dist_val}: {len(peaks)} dips")

    # ---- Strategy 3: EAR derivative (velocity) ----
    print("\n[STRATEGY 3] EAR derivative (rapid drops)")
    
    ear_deriv = np.diff(ear_smooth)
    # A blink onset is a large negative derivative (EAR dropping fast)
    for deriv_thresh in [-0.02, -0.03, -0.04, -0.05]:
        onsets = np.where(ear_deriv < deriv_thresh)[0]
        # Group consecutive onset frames
        if len(onsets) > 0:
            groups = []
            cur = [onsets[0]]
            for j in range(1, len(onsets)):
                if onsets[j] - onsets[j-1] <= 3:
                    cur.append(onsets[j])
                else:
                    groups.append(cur)
                    cur = [onsets[j]]
            groups.append(cur)
            print(f"  deriv < {deriv_thresh}: {len(groups)} onset events")
    
    # ---- Strategy 4: Adaptive threshold ----
    print("\n[STRATEGY 4] Adaptive threshold (rolling baseline)")
    
    # Rolling mean as baseline (window ~ 2-3 seconds)
    window = int(fps * 2.5)
    ear_baseline = uniform_filter1d(ear, size=window)
    ear_relative = ear - ear_baseline  # negative = below baseline
    
    for rel_thresh in [-0.04, -0.05, -0.06, -0.07, -0.08]:
        b = detect_threshold(-ear_relative, -rel_thresh, min_frames=1)
        for bb in b:
            bb['method'] = 'adaptive'
        print(f"  relative < {rel_thresh}: {len(b)} blinks")

    # ---- COMBINE: Use peak detection as primary (most granular) ----
    # Choose prom=0.03, distance=2 which gave ~129 dips - closest to user's ~150
    # Also add any blinks from threshold method that peak detection missed
    
    print("\n" + "="*60)
    print("COMBINING STRATEGIES")
    print("="*60)
    
    # Primary: peak detection with low prominence
    peaks, props = find_peaks(inv_ear, prominence=0.03, distance=2)
    peak_blinks = []
    for idx, p in enumerate(peaks):
        # Find the extent of each blink (where EAR drops below and recovers)
        prom = props['prominences'][idx]
        
        # Walk left to find blink start (where EAR starts dropping)
        left = p
        while left > 0 and ear_smooth[left] <= ear_smooth[left-1] + 0.005:
            left -= 1
        
        # Walk right to find blink end (where EAR recovers)
        right = p
        while right < N-1 and ear_smooth[right] <= ear_smooth[right+1] + 0.005:
            right += 1
        
        peak_blinks.append({
            'start_frame': int(left),
            'end_frame': int(right),
            'peak_frame': int(p),
            'start_s': float(times[left]),
            'end_s': float(times[right]),
            'peak_s': float(times[p]),
            'duration_s': float(times[right] - times[left]),
            'min_ear': float(ear_smooth[p]),
            'prominence': float(prom),
            'method': 'peak'
        })

    print(f"Peak detection (prom=0.03): {len(peak_blinks)} blinks")
    
    # Secondary: threshold at 0.24, min 1 frame (catches things peaks might miss)
    thresh_blinks = detect_threshold(ear, 0.24, 1)
    print(f"Threshold (0.24, min1): {len(thresh_blinks)} blinks")
    
    # Merge: add threshold blinks that don't overlap with peak blinks
    def overlaps(b1, b2, tolerance=0.05):
        """Check if two blink events overlap in time"""
        return abs(b1['start_s'] - b2['start_s']) < tolerance or \
               abs(b1['end_s'] - b2['end_s']) < tolerance or \
               (b1['start_s'] <= b2['start_s'] <= b1['end_s']) or \
               (b2['start_s'] <= b1['start_s'] <= b2['end_s'])
    
    merged = list(peak_blinks)
    added = 0
    for tb in thresh_blinks:
        has_match = False
        for pb in peak_blinks:
            if overlaps(tb, pb, 0.1):
                has_match = True
                break
        if not has_match:
            merged.append(tb)
            added += 1
    
    merged.sort(key=lambda x: x['start_s'])
    print(f"After merge: {len(merged)} total blinks (+{added} from threshold)")
    
    # Also try: per-eye detection (left and right separately)
    # Sometimes one eye blinks more visibly
    print("\n[BONUS] Per-eye peak detection:")
    ear_l_smooth = uniform_filter1d(ear_l, size=2)
    ear_r_smooth = uniform_filter1d(ear_r, size=2)
    
    peaks_l, _ = find_peaks(-ear_l_smooth, prominence=0.03, distance=2)
    peaks_r, _ = find_peaks(-ear_r_smooth, prominence=0.03, distance=2)
    print(f"  Left eye:  {len(peaks_l)} dips")
    print(f"  Right eye: {len(peaks_r)} dips")
    
    # Union of left and right eye dips (within 2 frames = same blink)
    all_peak_frames = set(peaks.tolist())
    for lp in peaks_l:
        matched = any(abs(lp - ap) <= 2 for ap in all_peak_frames)
        if not matched:
            all_peak_frames.add(lp)
    for rp in peaks_r:
        matched = any(abs(rp - ap) <= 2 for ap in all_peak_frames)
        if not matched:
            all_peak_frames.add(rp)
    
    all_sorted = sorted(all_peak_frames)
    print(f"  Union (avg+left+right): {len(all_sorted)} unique dip frames")
    
    # Build final blink list from union
    final_blinks = []
    for p in all_sorted:
        # Find extent
        left = p
        while left > 0 and ear_smooth[left] <= ear_smooth[left-1] + 0.005:
            left -= 1
        right = p
        while right < N-1 and ear_smooth[right] <= ear_smooth[right+1] + 0.005:
            right += 1
        
        # Check not duplicate (within 0.05s of existing)
        t_peak = times[p]
        is_dup = any(abs(t_peak - fb['peak_s']) < 0.05 for fb in final_blinks)
        if not is_dup:
            final_blinks.append({
                'start_frame': int(left),
                'end_frame': int(right),
                'peak_frame': int(p),
                'start_s': round(float(times[left]), 3),
                'end_s': round(float(times[right]), 3),
                'peak_s': round(float(times[p]), 3),
                'duration_s': round(float(times[right] - times[left]), 3),
                'min_ear': round(float(ear_smooth[min(p, N-1)]), 4),
                'method': 'union'
            })
    
    final_blinks.sort(key=lambda x: x['start_s'])
    print(f"\n*** FINAL BLINK COUNT: {len(final_blinks)} ***")
    
    # Save
    with open(output_path, 'w') as f:
        json.dump(final_blinks, f, indent=2)
    print(f"[INFO] Saved {len(final_blinks)} blinks to {output_path}")
    
    # Print timeline
    print("\nBLINK TIMELINE:")
    print("="*80)
    for i, b in enumerate(final_blinks):
        gap = b['start_s'] - final_blinks[i-1]['end_s'] if i > 0 else 0
        gap_marker = ""
        if gap >= 1.5:
            gap_marker = " ======= WORD ======="
        elif gap >= 0.8:
            gap_marker = " --- letter ---"
        elif gap >= 0.5:
            gap_marker = " - gap -"
        
        dur_class = "SHORT" if b['duration_s'] <= 0.17 else ("MED" if b['duration_s'] <= 0.30 else "LONG")
        print(f"  {i+1:3d}. {b['start_s']:6.3f}-{b['end_s']:6.3f}s  "
              f"dur={b['duration_s']:.3f}s ({dur_class:5s})  "
              f"minEAR={b['min_ear']:.3f}  gap={gap:.3f}s{gap_marker}")

    print(f"\n*** TOTAL: {len(final_blinks)} blinks in {times[-1]:.1f}s ***")
    print(f"*** Rate: {len(final_blinks)/(times[-1]/60):.1f} blinks/min ***")

if __name__ == "__main__":
    main()
