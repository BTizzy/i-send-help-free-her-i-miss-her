#!/usr/bin/env python3
"""
Random baseline comparison: Is the real blink stream special compared to random streams?
Optimized: uses pre-grouped morse by length and early-exit matching.
"""
import random, time, statistics, json, sys
from collections import defaultdict

# --- Morse table ---
MORSE = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
    'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
    'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
    'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..',
}

def word_to_morse(w):
    try:
        return ''.join(MORSE[c] for c in w.upper())
    except KeyError:
        return None

# --- Real stream ---
REAL = "......-.-.....-......---.---.-..-..-..--.-.....-.........-.-----.-...---..--.-.--.-.------.--.--........"
STREAM_LEN = len(REAL)
DOT_COUNT = REAL.count('.')
DASH_COUNT = REAL.count('-')

print(f"Stream length: {STREAM_LEN}, dots: {DOT_COUNT}, dashes: {DASH_COUNT}")
sys.stdout.flush()

# --- Load dictionary, convert to morse, group by length ---
t0 = time.time()
words = set()
with open('/usr/share/dict/words') as f:
    for line in f:
        w = line.strip().lower()
        if w.isalpha() and 2 <= len(w) <= 15:
            words.add(w)

# Pre-compute morse, group by length
by_length = defaultdict(list)
for w in words:
    m = word_to_morse(w)
    if m and 2 <= len(m) <= STREAM_LEN:
        by_length[len(m)].append(m)

# Deduplicate morse strings per length bucket (many words share same morse)
by_length_dedup = {}
for mlen, morse_list in by_length.items():
    by_length_dedup[mlen] = list(set(morse_list))

total_entries = sum(len(v) for v in by_length.items())
total_unique_morse = sum(len(v) for v in by_length_dedup.values())
print(f"Dictionary: {len(words)} words -> {total_unique_morse} unique morse patterns across {len(by_length_dedup)} lengths")
print(f"Dict load time: {time.time()-t0:.2f}s")
sys.stdout.flush()

# --- Fast scan: count perfect matches per position-length combo ---
def scan_stream_fast(stream):
    """Count total perfect (100%) and >=85% matches. Uses deduped morse patterns."""
    slen = len(stream)
    perfect = 0
    good = 0
    perfect_longest = 0

    for mlen, patterns in by_length_dedup.items():
        if mlen > slen:
            continue
        min_match = int(mlen * 0.85)  # minimum matching symbols for 85%
        for start in range(slen - mlen + 1):
            substr = stream[start:start+mlen]
            for morse in patterns:
                matches = 0
                mismatches = 0
                max_allowed_miss = mlen - min_match
                for a, b in zip(substr, morse):
                    if a == b:
                        matches += 1
                    else:
                        mismatches += 1
                        if mismatches > max_allowed_miss:
                            break
                else:
                    # Didn't break early - this is a good match
                    good += 1
                    if matches == mlen:
                        perfect += 1
                        if mlen > perfect_longest:
                            perfect_longest = mlen
    return perfect, good, perfect_longest

# But wait - we need to count words not unique morse patterns for fair comparison
# with original analysis. Let's count unique morse pattern matches, then multiply
# Actually let's just count unique morse matches (more meaningful - shows if stream
# is structurally special regardless of english word collisions)

# --- Even faster: just check perfect matches (most informative) ---
def scan_stream_perfect_only(stream):
    """Count only perfect (100%) matches. Much faster."""
    slen = len(stream)
    perfect = 0
    perfect_longest = 0
    unique_positions = set()

    for mlen, patterns in by_length_dedup.items():
        if mlen > slen:
            continue
        for start in range(slen - mlen + 1):
            substr = stream[start:start+mlen]
            for morse in patterns:
                if substr == morse:
                    perfect += 1
                    unique_positions.add((start, mlen))
                    if mlen > perfect_longest:
                        perfect_longest = mlen
    return perfect, perfect_longest, len(unique_positions)

print("\n--- Scanning real stream (perfect matches only) ---")
sys.stdout.flush()
t0 = time.time()
real_perf, real_longest, real_positions = scan_stream_perfect_only(REAL)
real_time = time.time() - t0
print(f"Real: {real_perf} perfect unique-morse matches, longest={real_longest}, unique_positions={real_positions} ({real_time:.1f}s)")
sys.stdout.flush()

# --- Random streams ---
N_RANDOM = 20
random_results = []

print(f"\n--- Scanning {N_RANDOM} random streams ---")
sys.stdout.flush()

for i in range(N_RANDOM):
    t0 = time.time()
    chars = ['.'] * DOT_COUNT + ['-'] * DASH_COUNT
    random.shuffle(chars)
    rstream = ''.join(chars)
    
    perf, longest, positions = scan_stream_perfect_only(rstream)
    elapsed = time.time() - t0
    random_results.append((perf, longest, positions))
    print(f"  Random {i+1:2d}: perfect={perf:4d}, longest={longest:2d}, positions={positions:4d} ({elapsed:.1f}s)")
    sys.stdout.flush()

# --- Summary ---
r_perfs = [r[0] for r in random_results]
r_longs = [r[1] for r in random_results]
r_poss = [r[2] for r in random_results]

print(f"\n{'='*60}")
print(f"RESULTS (perfect matches of unique morse patterns)")
print(f"{'='*60}")
print(f"REAL STREAM:   perfect={real_perf}, longest={real_longest}, positions={real_positions}")
print(f"\nRANDOM (n={N_RANDOM}):")
print(f"  Perfect:    mean={statistics.mean(r_perfs):.1f}, std={statistics.stdev(r_perfs):.1f}, min={min(r_perfs)}, max={max(r_perfs)}")
print(f"  Longest:    mean={statistics.mean(r_longs):.1f}, std={statistics.stdev(r_longs):.1f}, min={min(r_longs)}, max={max(r_longs)}")
print(f"  Positions:  mean={statistics.mean(r_poss):.1f}, std={statistics.stdev(r_poss):.1f}, min={min(r_poss)}, max={max(r_poss)}")

z_perf = (real_perf - statistics.mean(r_perfs)) / statistics.stdev(r_perfs) if statistics.stdev(r_perfs) > 0 else 0
z_long = (real_longest - statistics.mean(r_longs)) / statistics.stdev(r_longs) if statistics.stdev(r_longs) > 0 else 0
z_pos = (real_positions - statistics.mean(r_poss)) / statistics.stdev(r_poss) if statistics.stdev(r_poss) > 0 else 0

print(f"\nZ-scores (real vs random):")
print(f"  Perfect matches:    z = {z_perf:+.2f}")
print(f"  Longest perfect:    z = {z_long:+.2f}")  
print(f"  Unique positions:   z = {z_pos:+.2f}")
print(f"\n|z| > 2 = unusual, |z| > 3 = very unusual")

if abs(z_perf) < 2 and abs(z_long) < 2:
    print("\n>>> CONCLUSION: Real stream is NOT statistically special.")
    print(">>> Random streams produce similar numbers of dictionary matches.")
    print(">>> The blink pattern is a linguistic Rorschach test.")
else:
    print(f"\n>>> CONCLUSION: Real stream IS statistically unusual (z={max(abs(z_perf),abs(z_long)):.1f})")
    print(">>> Further investigation warranted.")

# Save results to JSON for report
results = {
    "real": {"perfect": real_perf, "longest": real_longest, "positions": real_positions},
    "random_mean": {"perfect": round(statistics.mean(r_perfs),1), "longest": round(statistics.mean(r_longs),1), "positions": round(statistics.mean(r_poss),1)},
    "random_std": {"perfect": round(statistics.stdev(r_perfs),1), "longest": round(statistics.stdev(r_longs),1), "positions": round(statistics.stdev(r_poss),1)},
    "z_scores": {"perfect": round(z_perf,2), "longest": round(z_long,2), "positions": round(z_pos,2)},
    "n_random": N_RANDOM,
    "random_raw": [{"perfect": r[0], "longest": r[1], "positions": r[2]} for r in random_results]
}
with open('random_baseline_results.json', 'w') as f:
    json.dump(results, f, indent=2)
print("\nResults saved to random_baseline_results.json")
