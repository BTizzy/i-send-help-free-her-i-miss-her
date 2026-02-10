#!/usr/bin/env python3
"""
Unbiased Viterbi/DP tiling of the blink-morse stream.
Uses FULL English dictionary — no distress word bias.
Finds the top N complete tilings by word count (fewest words = longest avg word = most "meaningful").
Also finds tiling using only common English words for comparison.
"""
import time, json, heapq
from collections import defaultdict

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

REAL = "......-.-.....-......---.---.-..-..-..--.-.....-.........-.-----.-...---..--.-.--.-.------.--.--........"
STREAM_LEN = len(REAL)

# --- Load dictionary ---
print("Loading dictionary...")
words = set()
with open('/usr/share/dict/words') as f:
    for line in f:
        w = line.strip().lower()
        if w.isalpha() and 2 <= len(w) <= 15:
            words.add(w)

# Build morse -> words mapping (for perfect matches only)
morse_to_words = defaultdict(list)
for w in words:
    m = word_to_morse(w)
    if m:
        morse_to_words[m].append(w)

# Group by morse length for fast lookup
# For each position, find all morse patterns that perfectly match starting there
print(f"Dictionary: {len(words)} words, {len(morse_to_words)} unique morse patterns")

# --- Pre-compute: at each position, what words can start here? ---
print("Pre-computing position matches...")
# pos_matches[i] = list of (end_pos, [words]) for perfect matches starting at position i
pos_matches = defaultdict(list)
for morse_str, word_list in morse_to_words.items():
    mlen = len(morse_str)
    for start in range(STREAM_LEN - mlen + 1):
        if REAL[start:start+mlen] == morse_str:
            pos_matches[start].append((start + mlen, word_list))

for pos in pos_matches:
    # Sort by end position (longer words first for nicer output)
    pos_matches[pos].sort(key=lambda x: -x[0])

print(f"Positions with matches: {len(pos_matches)} / {STREAM_LEN}")

# --- DP: Find minimum-word-count tiling ---
# dp[i] = minimum number of words to tile REAL[0:i]
# backtrack[i] = (prev_pos, morse_str) to reconstruct
print("\n--- DP: Minimum word count tiling (fewest words = longest avg word) ---")
INF = float('inf')
dp = [INF] * (STREAM_LEN + 1)
dp[0] = 0
backtrack = [None] * (STREAM_LEN + 1)

for i in range(STREAM_LEN):
    if dp[i] == INF:
        continue
    if i in pos_matches:
        for end_pos, word_list in pos_matches[i]:
            new_cost = dp[i] + 1
            if new_cost < dp[end_pos]:
                dp[end_pos] = new_cost
                backtrack[end_pos] = (i, word_list)

if dp[STREAM_LEN] == INF:
    print("NO complete tiling found with perfect matches!")
    # Try allowing single-letter words
    print("(This means the stream cannot be perfectly tiled with 2+ letter dictionary words)")
else:
    print(f"Minimum words to tile: {dp[STREAM_LEN]}")
    
    # Reconstruct
    pos = STREAM_LEN
    tiling = []
    while pos > 0:
        prev_pos, word_list = backtrack[pos]
        morse_segment = REAL[prev_pos:pos]
        tiling.append((prev_pos, pos, morse_segment, word_list))
        pos = prev_pos
    tiling.reverse()
    
    print(f"\nOptimal tiling ({len(tiling)} words):")
    for start, end, morse, wlist in tiling:
        # Show first few words (there may be many that share the same morse)
        sample = wlist[:5]
        extra = f" (+{len(wlist)-5} more)" if len(wlist) > 5 else ""
        print(f"  [{start:3d}-{end:3d}] {morse:25s} -> {', '.join(sample)}{extra}")

# --- Now also try: include single-letter words (E='.', T='-', etc.) ---
print("\n--- DP with single letters allowed ---")
# Add single-letter morse
single_morse = {}
for letter, m in MORSE.items():
    single_morse[m] = letter.lower()

pos_matches_with_singles = defaultdict(list)
# Copy existing
for pos, matches in pos_matches.items():
    pos_matches_with_singles[pos] = list(matches)
# Add singles
for i in range(STREAM_LEN):
    char = REAL[i]
    for m, letter in single_morse.items():
        if REAL[i:i+len(m)] == m:
            pos_matches_with_singles[i].append((i + len(m), [letter]))

dp2 = [INF] * (STREAM_LEN + 1)
dp2[0] = 0
backtrack2 = [None] * (STREAM_LEN + 1)

for i in range(STREAM_LEN):
    if dp2[i] == INF:
        continue
    if i in pos_matches_with_singles:
        for end_pos, word_list in pos_matches_with_singles[i]:
            new_cost = dp2[i] + 1
            if new_cost < dp2[end_pos]:
                dp2[end_pos] = new_cost
                backtrack2[end_pos] = (i, word_list)

if dp2[STREAM_LEN] < INF:
    print(f"Minimum tokens to tile (with singles): {dp2[STREAM_LEN]}")
    pos = STREAM_LEN
    tiling2 = []
    while pos > 0:
        prev_pos, word_list = backtrack2[pos]
        morse_segment = REAL[prev_pos:pos]
        tiling2.append((prev_pos, pos, morse_segment, word_list))
        pos = prev_pos
    tiling2.reverse()
    
    print(f"\nOptimal tiling ({len(tiling2)} tokens):")
    message_words = []
    for start, end, morse, wlist in tiling2:
        sample = wlist[:5]
        extra = f" (+{len(wlist)-5} more)" if len(wlist) > 5 else ""
        print(f"  [{start:3d}-{end:3d}] {morse:25s} -> {', '.join(sample)}{extra}")
        message_words.append(wlist[0])
    print(f"\nFirst-word message: {' '.join(message_words)}")

# --- Find ALL tilings with minimum word count ---
print(f"\n--- Finding ALL minimum-word-count tilings ---")

def find_all_min_tilings(pos_matches, stream_len, dp):
    """Find all tilings that achieve the minimum word count."""
    min_words = dp[stream_len]
    if min_words == INF:
        return []
    
    # BFS/DFS from position 0 to stream_len, only following optimal edges
    all_tilings = []
    MAX_TILINGS = 100  # cap to avoid explosion
    
    def dfs(pos, current_tiling):
        if len(all_tilings) >= MAX_TILINGS:
            return
        if pos == stream_len:
            all_tilings.append(list(current_tiling))
            return
        if pos not in pos_matches:
            return
        expected_remaining = dp[stream_len] - len(current_tiling)  # this is wrong
        # Actually: dp[pos] + len(current_tiling) should work toward dp[stream_len]
        # We need: len(current_tiling) + dp_from_here == min_words
        # dp_from_here is not directly available. Let's compute reverse DP.
        for end_pos, word_list in pos_matches[pos]:
            if dp[pos] + 1 + (dp[stream_len] - dp[end_pos] if dp[end_pos] < INF else INF) <= min_words:
                # This is on an optimal path if dp[end_pos] == dp[pos] + 1
                if dp[end_pos] == dp[pos] + 1:
                    current_tiling.append((pos, end_pos, word_list))
                    dfs(end_pos, current_tiling)
                    current_tiling.pop()
    
    dfs(0, [])
    return all_tilings

all_tilings = find_all_min_tilings(pos_matches, STREAM_LEN, dp)
print(f"Found {len(all_tilings)} distinct tilings with {dp[STREAM_LEN]} words (capped at 100)")

if all_tilings:
    # For each tiling, generate all possible word combinations
    print(f"\nSample tilings (showing first word option for each slot):")
    seen_messages = set()
    for i, tiling in enumerate(all_tilings[:20]):
        # Just show first word of each slot
        msg = ' '.join(wlist[0] for _, _, wlist in tiling)
        if msg not in seen_messages:
            seen_messages.add(msg)
            print(f"  Tiling {i+1}: {msg}")
    
    # Count total possible messages (product of word choices per slot)
    print(f"\n--- Word choices per position slot (first tiling) ---")
    if all_tilings:
        first_tiling = all_tilings[0]
        total_combos = 1
        for start, end, wlist in first_tiling:
            morse_seg = REAL[start:end]
            n = len(wlist)
            total_combos *= n
            sample = wlist[:8]
            extra = f" ... +{n-8} more" if n > 8 else ""
            print(f"  [{start:3d}-{end:3d}] {morse_seg:20s} ({n:3d} words): {', '.join(sample)}{extra}")
        print(f"\nTotal possible messages from first tiling structure: {total_combos:,}")

# --- Save results ---
results = {
    "stream": REAL,
    "stream_length": STREAM_LEN,
    "min_words_no_singles": dp[STREAM_LEN] if dp[STREAM_LEN] < INF else None,
    "min_words_with_singles": dp2[STREAM_LEN] if dp2[STREAM_LEN] < INF else None,
    "num_tilings_found": len(all_tilings),
}
with open('viterbi_results.json', 'w') as f:
    json.dump(results, f, indent=2)
print("\nResults saved to viterbi_results.json")
