#!/usr/bin/env python3
"""
Analyze blink data from blinks_raw.json to determine:
1. Are there distinct short/long blink clusters? (dot vs dash)
2. Are there distinct gap clusters? (intra-char vs letter vs word)
3. If yes, decode Morse. If no, say so honestly.
"""
import json
import sys
from collections import Counter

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


def load_blinks(path):
    with open(path) as f:
        return json.load(f)


def analyze(blinks):
    print(f"Total blinks: {len(blinks)}")
    
    durations = [b['duration_s'] for b in blinks]
    gaps = []
    for i in range(1, len(blinks)):
        gap = blinks[i]['start_s'] - blinks[i-1]['end_s']
        gaps.append(gap)

    # ─── Duration analysis ───
    print("\n" + "="*60)
    print("BLINK DURATION ANALYSIS")
    print("="*60)
    
    dur_min = min(durations)
    dur_max = max(durations)
    dur_mean = sum(durations) / len(durations)
    dur_sorted = sorted(durations)
    dur_median = dur_sorted[len(dur_sorted)//2]
    
    print(f"  Min:    {dur_min:.3f}s")
    print(f"  Max:    {dur_max:.3f}s")
    print(f"  Mean:   {dur_mean:.3f}s")
    print(f"  Median: {dur_median:.3f}s")
    
    # Histogram of durations (text-based)
    bins = [0, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 2.0]
    print("\n  Duration histogram:")
    for i in range(len(bins)-1):
        count = sum(1 for d in durations if bins[i] <= d < bins[i+1])
        bar = '#' * count
        print(f"    [{bins[i]:.2f}-{bins[i+1]:.2f}s): {count:3d} {bar}")
    over = sum(1 for d in durations if d >= bins[-1])
    if over:
        print(f"    [>={bins[-1]:.2f}s):     {over:3d} {'#' * over}")

    # ─── Gap analysis ───
    print("\n" + "="*60)
    print("GAP BETWEEN BLINKS ANALYSIS")
    print("="*60)
    
    gap_min = min(gaps)
    gap_max = max(gaps)
    gap_mean = sum(gaps) / len(gaps)
    gap_sorted = sorted(gaps)
    gap_median = gap_sorted[len(gap_sorted)//2]
    
    print(f"  Min:    {gap_min:.3f}s")
    print(f"  Max:    {gap_max:.3f}s")
    print(f"  Mean:   {gap_mean:.3f}s")
    print(f"  Median: {gap_median:.3f}s")
    
    gbins = [0, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0]
    print("\n  Gap histogram:")
    for i in range(len(gbins)-1):
        count = sum(1 for g in gaps if gbins[i] <= g < gbins[i+1])
        bar = '#' * count
        print(f"    [{gbins[i]:.1f}-{gbins[i+1]:.1f}s): {count:3d} {bar}")
    over = sum(1 for g in gaps if g >= gbins[-1])
    if over:
        print(f"    [>={gbins[-1]:.1f}s):     {over:3d} {'#' * over}")

    # ─── Look for bimodal clusters in durations ───
    print("\n" + "="*60)
    print("CLUSTER ANALYSIS")
    print("="*60)
    
    short_blinks = [d for d in durations if d < 0.25]
    long_blinks = [d for d in durations if d >= 0.25]
    print(f"  Short blinks (<0.25s): {len(short_blinks)}")
    print(f"  Long blinks  (>=0.25s): {len(long_blinks)}")
    
    if long_blinks:
        long_mean = sum(long_blinks) / len(long_blinks)
        print(f"  Long blink mean duration: {long_mean:.3f}s")
        print(f"  Long blink durations: {sorted(long_blinks)}")
    
    # In standard Morse, dots are 1 unit, dashes are 3 units
    # So we'd expect a ~3:1 ratio between dash and dot durations
    if short_blinks and long_blinks:
        short_mean = sum(short_blinks) / len(short_blinks)
        ratio = long_mean / short_mean if short_mean > 0 else 0
        print(f"\n  Ratio long/short duration: {ratio:.1f}x")
        print(f"  (Standard Morse expects ~3x ratio)")
        if 1.5 <= ratio <= 6:
            print(f"  ✓ Plausible Morse timing ratio")
        else:
            print(f"  ✗ Ratio doesn't match standard Morse")

    # ─── Look at gap structure ───
    small_gaps = [g for g in gaps if g < 0.3]
    medium_gaps = [g for g in gaps if 0.3 <= g < 1.0]
    large_gaps = [g for g in gaps if g >= 1.0]
    
    print(f"\n  Small gaps (<0.3s):   {len(small_gaps)}  (within-char in Morse)")
    print(f"  Medium gaps (0.3-1s): {len(medium_gaps)}  (between chars)")
    print(f"  Large gaps (>=1.0s):  {len(large_gaps)}  (between words)")

    # ─── Try decoding with multiple threshold sets ───
    print("\n" + "="*60)
    print("MORSE DECODE ATTEMPTS")
    print("="*60)
    
    # The key thresholds:
    # dot_dash_threshold: duration below = dot, above = dash
    # letter_gap: gap above this = new letter
    # word_gap: gap above this = new word (space)
    
    threshold_sets = [
        # (dot_dash_dur, letter_gap, word_gap, label)
        (0.25, 0.6, 1.5, "conservative"),
        (0.25, 0.5, 1.2, "moderate"),
        (0.20, 0.4, 1.0, "tight"),
        (0.30, 0.7, 2.0, "loose"),
        (0.25, 0.8, 2.0, "wide gaps"),
        (0.35, 1.0, 2.5, "very loose"),
        (0.20, 0.3, 0.8, "very tight"),
    ]
    
    for dot_dash, letter_gap, word_gap, label in threshold_sets:
        decoded = decode_morse(blinks, dot_dash, letter_gap, word_gap)
        clean = decoded.strip()
        # Count how many valid chars vs bracketed unknowns
        valid = sum(1 for c in clean if c.isalnum() or c == ' ')
        unknown = clean.count('[')
        print(f"\n  [{label}] dot/dash={dot_dash}s letter_gap={letter_gap}s word_gap={word_gap}s")
        print(f"    Decoded: {clean}")
        print(f"    Valid chars: {valid}, Unknown tokens: {unknown}")

    # ─── Print raw timeline for manual inspection ───
    print("\n" + "="*60)
    print("RAW BLINK TIMELINE (for manual inspection)")
    print("="*60)
    
    for i, b in enumerate(blinks):
        gap_str = ""
        if i > 0:
            gap = b['start_s'] - blinks[i-1]['end_s']
            gap_str = f"  (gap: {gap:.2f}s)"
        print(f"  #{i+1:3d}  {b['start_s']:6.2f}s - {b['end_s']:6.2f}s  dur={b['duration_s']:.3f}s{gap_str}")


def decode_morse(blinks, dot_dash_threshold, letter_gap_threshold, word_gap_threshold):
    """Decode blinks to Morse to text."""
    if not blinks:
        return ""
    
    morse_chars = []  # list of morse strings per letter
    current_morse = ""
    decoded = ""
    
    for i, b in enumerate(blinks):
        # Check gap before this blink
        if i > 0:
            gap = b['start_s'] - blinks[i-1]['end_s']
            if gap >= word_gap_threshold:
                # Flush current letter, add space
                if current_morse:
                    char = MORSE_TO_CHAR.get(current_morse, f'[{current_morse}]')
                    decoded += char
                    current_morse = ""
                decoded += " "
            elif gap >= letter_gap_threshold:
                # Flush current letter
                if current_morse:
                    char = MORSE_TO_CHAR.get(current_morse, f'[{current_morse}]')
                    decoded += char
                    current_morse = ""
        
        # Classify this blink
        symbol = "." if b['duration_s'] < dot_dash_threshold else "-"
        current_morse += symbol
    
    # Flush remaining
    if current_morse:
        char = MORSE_TO_CHAR.get(current_morse, f'[{current_morse}]')
        decoded += char
    
    return decoded


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'blinks_raw.json'
    blinks = load_blinks(path)
    analyze(blinks)
