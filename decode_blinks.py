#!/usr/bin/env python3
"""Grid-search thresholds to decode raw blink events into Morse/text.

Usage: python decode_blinks.py blinks_raw.json
"""
import json
import sys
from collections import Counter

MORSE_TABLE = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E',
    '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I', '.---': 'J',
    '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O',
    '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T',
    '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y',
    '--..': 'Z',
}

MORSE_KEYS = list(MORSE_TABLE.keys())


def levenshtein(a: str, b: str) -> int:
    # simple DP
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if a[i-1] == b[j-1] else 1
            dp[i][j] = min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + cost)
    return dp[n][m]


def map_token_to_letter(token: str, max_dist: int = 1) -> str:
    if token in MORSE_TABLE:
        return MORSE_TABLE[token]
    best = None
    best_d = None
    for k in MORSE_KEYS:
        d = levenshtein(token, k)
        if best is None or d < best_d:
            best, best_d = k, d
    if best_d is not None and best_d <= max_dist:
        return MORSE_TABLE[best]
    return '?'

COMMON_WORDS = set()
try:
    with open('/usr/share/dict/words') as f:
        for w in f:
            COMMON_WORDS.add(w.strip().upper())
except Exception:
    # fallback small set
    COMMON_WORDS = set(['THE','AND','I','YOU','IS','ARE','LOVE','HELLO','THANK','PLEASE','CAN','SEE','MY','ME','NO','YES','SHE','HE','WE','US','SOS'])


def decode_with_params(blinks, dot_max, letter_gap, word_gap):
    morse_letters = []
    current = ''
    last_end = None
    for b in blinks:
        start = b['start_s']
        end = b.get('end_s', start + b.get('duration_s', 0))
        dur = b.get('duration_s', end - start)
        sym = '.' if dur <= dot_max else '-'
        gap = (start - last_end) if (last_end is not None) else 0
        if last_end is not None:
            if gap >= word_gap:
                if current:
                    morse_letters.append(current)
                    current = ''
                morse_letters.append('/')
            elif gap >= letter_gap:
                if current:
                    morse_letters.append(current)
                    current = ''
            else:
                pass
        current += sym
        last_end = end
    if current:
        morse_letters.append(current)

    # build text
    words = []
    cur_word = []
    for token in morse_letters:
        if token == '/':
            if cur_word:
                words.append(''.join(cur_word))
                cur_word = []
        else:
            # translate token
            cur_word.append(MORSE_TABLE.get(token, '?'))
    if cur_word:
        words.append(''.join(cur_word))
    text = ' '.join(words)
    return morse_letters, text


def score_text(text):
    # Score by counting known English words (uppercase)
    words = [w.strip().upper() for w in text.split() if w.strip()]
    if not words:
        return 0
    # count known dictionary words
    known = sum(1 for w in words if w in COMMON_WORDS)
    # also count short common words
    SHORT = ['THE','AND','I','YOU','IS','ARE','LOVE','HELLO','HI','ME','SEE','SOS','THANK','FOR','THIS','MY']
    short_known = sum(1 for s in SHORT if s in text.upper())
    unknown_letters = text.count('?')
    # composite score
    return known * 5 + short_known * 3 - 0.5 * unknown_letters


def main():
    if len(sys.argv) < 2:
        print('Usage: decode_blinks.py blinks_raw.json')
        sys.exit(1)
    fn = sys.argv[1]
    blinks = json.load(open(fn))

    # Try an automatic clustering-based decode
    durations = [b['duration_s'] for b in blinks]
    gaps = []
    last_end = None
    for b in blinks:
        if last_end is None:
            gaps.append(0.0)
        else:
            gaps.append(b['start_s'] - last_end)
        last_end = b.get('end_s', b['start_s'] + b.get('duration_s', 0))

    def two_means(vals):
        # simple 2-means
        if not vals:
            return None
        a = min(vals)
        b = max(vals)
        for _ in range(50):
            g1 = [v for v in vals if abs(v - a) <= abs(v - b)]
            g2 = [v for v in vals if abs(v - a) > abs(v - b)]
            if not g1 or not g2:
                break
            na = sum(g1) / len(g1)
            nb = sum(g2) / len(g2)
            if abs(na - a) < 1e-6 and abs(nb - b) < 1e-6:
                break
            a, b = na, nb
        return min(a, b), max(a, b)

    dur_centers = two_means(durations)
    if dur_centers:
        dot_thresh = (dur_centers[0] + dur_centers[1]) / 2.0
    else:
        dot_thresh = 0.25

    # gaps quantiles
    import numpy as _np
    g25, g50, g75 = _np.percentile([g for g in gaps if g > 0], [25, 50, 75]) if any(g > 0 for g in gaps) else (0.2, 0.5, 1.0)
    letter_gap_auto = g50 * 1.0
    word_gap_auto = g75 * 1.5

    morse_letters, text = decode_with_params(blinks, dot_thresh, letter_gap_auto, word_gap_auto)
    # map tokens
    mapped_letters = []
    for token in morse_letters:
        if token == '/':
            mapped_letters.append('/')
        else:
            mapped_letters.append(map_token_to_letter(token, max_dist=1))
    mapped_text = ' '.join(''.join(mapped_letters).split('/'))
    print('\nAuto-decoded (kmeans/quantile):')
    print(f'  dot_thresh={dot_thresh:.3f}s letter_gap={letter_gap_auto:.3f}s word_gap={word_gap_auto:.3f}s')
    print('  Text:', mapped_text)
    print('  Score:', score_text(mapped_text))

    # grids including merge gap
    dot_vals = [0.08,0.12,0.16,0.20,0.25,0.30,0.35,0.40,0.45,0.5,0.6]
    letter_vals = [0.3,0.5,0.7,1.0,1.3,1.6,2.0]
    word_vals = [0.8,1.0,1.3,1.6,2.0,2.5,3.0]
    merge_vals = [0.0, 0.05, 0.10, 0.15, 0.20, 0.30]

    candidates = []
    for mg in merge_vals:
        # merge blinks separated by less than mg
        merged = []
        cur = None
        for b in blinks:
            if cur is None:
                cur = dict(start_s=b['start_s'], end_s=b.get('end_s', b['start_s'] + b.get('duration_s', 0)))
            else:
                gap = b['start_s'] - cur['end_s']
                if gap <= mg:
                    # extend
                    cur['end_s'] = b.get('end_s', b['start_s'] + b.get('duration_s', 0))
                else:
                    cur['duration_s'] = cur['end_s'] - cur['start_s']
                    merged.append(cur)
                    cur = dict(start_s=b['start_s'], end_s=b.get('end_s', b['start_s'] + b.get('duration_s', 0)))
        if cur:
            cur['duration_s'] = cur['end_s'] - cur['start_s']
            merged.append(cur)

        for d in dot_vals:
            for L in letter_vals:
                for W in word_vals:
                        morse_letters, text = decode_with_params(merged, d, L, W)
                        # try mapping tokens to nearest valid Morse letters to correct small errors
                        mapped_letters = []
                        for token in morse_letters:
                            if token == '/':
                                mapped_letters.append('/')
                            else:
                                mapped_letters.append(map_token_to_letter(token, max_dist=1))
                        mapped_text = ' '.join(''.join(mapped_letters).split('/'))
                        s = score_text(mapped_text)
                        candidates.append((s, mg, d, L, W, mapped_text))

    candidates.sort(reverse=True, key=lambda x: x[0])
    top = candidates[:20]
    print('Top candidates:')
    for score,mg,d,L,W,text in top:
        print(f'score={score:.2f} merge_gap={mg:.2f}s dot={d:.2f}s letter_gap={L:.2f}s word_gap={W:.2f}s -> {text}')

    # Save best
    best = top[0]
    with open('best_decode.txt','w') as f:
        f.write(f'merge={best[1]} dot={best[2]} letter_gap={best[3]} word_gap={best[4]}\n')
        f.write(best[5] + '\n')
    print('\nWrote best result to best_decode.txt')


if __name__ == '__main__':
    main()
