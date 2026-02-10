#!/usr/bin/env python3
import json
from decode_blinks import decode_with_params, map_token_to_letter

def score_for_words(text, words):
    t = text.upper()
    return sum(t.count(w) for w in words)

def merge_and_decode(blinks, merge_gap, dot, L, W):
    # merge
    merged = []
    cur = None
    for b in blinks:
        if cur is None:
            cur = dict(start_s=b['start_s'], end_s=b.get('end_s', b['start_s'] + b.get('duration_s', 0)))
        else:
            gap = b['start_s'] - cur['end_s']
            if gap <= merge_gap:
                cur['end_s'] = b.get('end_s', b['start_s'] + b.get('duration_s', 0))
            else:
                cur['duration_s'] = cur['end_s'] - cur['start_s']
                merged.append(cur)
                cur = dict(start_s=b['start_s'], end_s=b.get('end_s', b['start_s'] + b.get('duration_s', 0)))
    if cur:
        cur['duration_s'] = cur['end_s'] - cur['start_s']
        merged.append(cur)
    morse, _ = decode_with_params(merged, dot, L, W)
    mapped = ''.join([('/' if tok == '/' else map_token_to_letter(tok, 1)) for tok in morse])
    mapped = ' '.join(mapped.split('/'))
    return mapped

def main():
    blinks = json.load(open('blinks_raw.json'))
    # base params from previous run
    base_dot = 0.463
    base_L = 0.700
    base_W = 1.450
    best = ('', -1, None)
    words = ['SEE','FISH','THE','YOU','I','LOVE','HELLO','HELP']
    for mg in [0.0,0.05,0.1,0.15,0.2,0.3]:
        for d in [base_dot + x*0.02 for x in range(-8,9)]:
            for L in [base_L + x*0.05 for x in range(-6,7)]:
                for W in [base_W + x*0.1 for x in range(-6,7)]:
                    txt = merge_and_decode(blinks, mg, d, L, W)
                    s = score_for_words(txt, words)
                    if s > best[1]:
                        best = (txt, s, (mg,d,L,W))
    print('Best refined:', best)

if __name__ == '__main__':
    main()
