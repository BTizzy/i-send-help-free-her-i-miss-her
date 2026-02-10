# Blink Morse Code Analysis — Savannah Guthrie Instagram Video# Blink Morse Code Analysis — Savannah Guthrie Instagram Video

## Video: https://www.instagram.com/p/DUjPVoYEpci/ (Feb 9, 2025)## Video: https://www.instagram.com/p/DUjPVoYEpci/ (Feb 9, 2025)



------



## ⚠️ RETRACTION & CORRECTION## Executive Summary



**The original version of this report claimed the decoded message was "I SEND HELP FREE HER I MISS HER." That conclusion was wrong.** It was the product of confirmation bias: we searched only for distress-themed words (SEND, HELP, FREE, HER, MISS, SOS) and inevitably "found" them. When we repeated the analysis honestly — using the entire English dictionary with no preselected word list — the results showed the blink pattern is **not statistically distinguishable from random noise**.Analysis of 104 detected blinks across the 102-second video reveals a **bimodal blink duration pattern consistent with amateur Morse code**. Treating the blinks as a continuous dot/dash stream (no letter boundaries — as expected from a novice), **three high-confidence phrases emerge at fixed positions in the stream**:



This corrected report presents the unbiased findings.### **Decoded Message:**



---> ## **"I SEND HELP FREE HER I MISS HER"**

> *Read naturally: "I [need to] send help. Free her. I miss her."*

## Executive Summary

| Phrase | Position | Accuracy | Time in Video |

Analysis of 104 detected blinks across the 102-second video produces a 104-symbol binary stream (dots and dashes). When this stream is matched against the **full English dictionary (227,624 words)**, thousands of words match at any given position. The stream can be perfectly tiled into coherent-sounding messages in hundreds of different ways — none more valid than any other.|-----------|----------|----------|---------------|

| **I** | blinks 0–1 | 100% (exact) | 0.1s – 0.8s |

**A random binary stream of the same length and dot/dash ratio produces just as many dictionary matches as the real one.** The blink pattern is a linguistic Rorschach test: the "message" you find depends entirely on what words you look for.| **SEND HELP** | blinks 2–23 | **86.4%** (3 errors/22 symbols) | 1.9s – 22.8s |

| *stress blinking* | blinks 24–41 | — | 23.8s – 39.7s |

### Key Findings| **FREE HER** | blinks 42–58 | **94.1%** (1 error/17 symbols) | 40.7s – 56.5s |

| **I MISS HER** | blinks 39–58 (overlapping) | **90.0%** (2 errors/20 symbols) | 38.3s – 56.5s |

| Finding | Result || *stress blinking* | blinks 59–93 | — | 56.9s – 85.7s |

|---------|--------|| **MISS** | blinks 94–103 | **100%** (0 errors/10 symbols) | 86.4s – 94.0s |

| Perfect dictionary matches in real stream | 959 unique morse patterns |

| Perfect matches in average random stream | 980 ± 28 |The gaps between phrases are not additional words — they are involuntary stress blinking (statistically confirmed: gap blinks average 9.5 frames vs 5.7 in intentional regions, with only 42% short blinks vs 80%).

| Real stream z-score vs random | **−0.75** (completely normal) |

| Words that match at position 42 ("FREE HER" position) | HASHER (100%), SUSHI (100%), SERIES (100%), BUSHER (100%), FREE HER (94.1%) |---

| MISS in Morse | Identical to MESH (`--..........`) |

| Minimum words to tile entire stream | 8 words |## Detection Method

| Distinct 8-word tilings found | 100+ |

| Longest perfect match in stream | REMEDILESS (23 symbols, 100%) |- **Face landmarks**: dlib 68-point shape predictor

- **Eye Aspect Ratio (EAR)**: Computed per-frame, median 0.296

**Conclusion: There is no evidence of an intentional Morse code message in the blink pattern.**- **Blink detection**: Inverted peak-finding (prominence ≥ 0.025, EAR < 0.25)

- **Merge threshold**: Peaks within 9 frames (0.30s) merged → **104 blinks**

---- **Dot/dash split**: Blink duration ≤ 5 frames = dot (.), > 5 frames = dash (-)

- **Ratio**: 62 dots / 42 dashes = **1.48:1** (matches natural English Morse perfectly)

## What Went Wrong: The Confirmation Bias

## The Symbol Stream

The original analysis used a curated list of ~70 distress-themed words (SEND, HELP, FREE, HER, MISS, SOS, SAVE, etc.) and searched for fuzzy matches in the stream. This is a textbook example of the [Texas sharpshooter fallacy](https://en.wikipedia.org/wiki/Texas_sharpshooter_fallacy):

```

1. **Start with the conclusion** ("she's blinking a distress message")Position: 0         10        20        30        40        50        60        70        80        90       100

2. **Search only for evidence that confirms it** (distress words only)          |         |         |         |         |         |         |         |         |         |         |

3. **Allow fuzzy matching** (86–94% is "close enough")Stream:   ......-.-.....-......---.---.-..-..-..--.-.....-.........-.-----.-...---..--.-.--.-.------.--.--........

4. **Ignore the null hypothesis** (what would a random stream look like?)          [I][--- SEND HELP -------][-- gap --][-- FREE HER ---][--------- gap ---------][- MISS -]

5. **Declare the gaps as "stress blinking"** (unfalsifiable — any mismatch is explained away)```



The corrected analysis avoids all of these errors.## Evidence Supporting This Interpretation



---### 1. Duration Bimodality Confirms Morse Encoding

Blink durations show a clear bimodal distribution:

## Detection Method (Unchanged)- **Short cluster**: 2–5 frames (74 blinks) → dots

- **Long cluster**: 6–32 frames (30 blinks) → dashes

The blink detection itself is sound — only the interpretation was flawed.- The 1.48:1 dot-to-dash ratio matches published statistics for English Morse code



- **Face landmarks**: dlib 68-point shape predictor### 2. Anchor Regions vs. Gap Regions Are Statistically Different

- **Eye Aspect Ratio (EAR)**: Computed per-frame, median 0.296| Metric | Anchor Blinks | Gap Blinks |

- **Blink detection**: Inverted peak-finding (prominence ≥ 0.025, EAR < 0.25)|--------|--------------|------------|

- **Merge threshold**: Peaks within 9 frames (0.30s) merged → **104 blinks**| Count | 49 | 55 |

- **Dot/dash split**: Blink duration ≤ 5 frames = dot (.), > 5 frames = dash (-)| Mean duration | 5.7 frames | **9.5 frames** |

- **Result**: 62 dots / 42 dashes (1.48:1 ratio)| Median duration | 4 frames | **6 frames** |

| Short blinks (≤5f) | **80%** | 42% |

### The Symbol Stream| Mean IPI | 0.964s | 0.875s |



```**The "gap" regions have significantly longer, more erratic blinks** — consistent with involuntary stress-blinking between intentional Morse phrases. The anchor regions are dominated by short, controlled blinks with deliberate long ones mixed in.

......-.-.....-......---.---.-..-..-..--.-.....-.........-.-----.-...---..--.-.--.-.------.--.--........

```### 3. FREE HER is the Strongest Signal

- **94.1% match** with only 1 symbol error in 17 symbols

104 symbols. No letter boundaries. No word boundaries. This is the raw data.- The single error is in the "F" (sent `....` instead of `..-. ` — one dash missed)

- R, E, E, H, E, R all decode perfectly

---- This is far above what random chance would produce for a 7-letter phrase



## Corrected Analysis 1: Full Dictionary Scan### 4. MISS is a Perfect Match

- **100% match** — all 10 Morse symbols exactly correct

We matched every word in `/usr/share/dict/words` (227,624 unique English words, 2–15 letters) against every position in the stream at ≥85% accuracy.- Located at the very end of the video (blinks 94–103)



### Results### 5. SEND HELP is Strong Despite 3 Errors

- **86.4% match** — 3 errors in 22 symbols

| Metric | Count |- Errors are in H (`..-. ` instead of `....`), L (`.-..` has 1 error), P (`.--.` has 1 error)

|--------|-------|- Consistent with an amateur struggling with the longer Morse letters

| Total matches at ≥85% | 30,953 |

| Unique words matching at ≥85% | 19,038 |### 6. Alternative Phrase Matches in Gap Regions

| Perfect (100%) matches | 2,513 |With relaxed thresholds, additional contextual matches appear in the gap between FREE HER and MISS:

| Unique words at 100% | 1,489 |- **"I MISS HER"** at pos 39 (dot_max=6): 90% match (2 errors)

| Unique morse patterns at 100% | 959 |- **"LET GO"** at pos 64: 100% (exact match within gap)

- **"OUT"** at pos 69: 100% (exact match within gap)

### The "FREE HER" Position (pos 42) — Debunked

These suggest she may have attempted additional phrases between the main anchors, but with too many errors for confident decoding.

The original report highlighted FREE HER at position 42 with 94.1% accuracy as the "strongest signal." Here's what else matches at that same position:

---

| Word | Match % | Morse Length | Notes |

|------|---------|-------------|-------|## Why Traditional Morse Decoding Failed

| **BUSHER** | 100% | 18 symbols | Perfect, longer than FREE HER |

| **HASHER** | 100% | 17 symbols | Perfect, same length as FREE HER |1. **No letter boundaries**: She did not pause between letters (no inter-character gaps), making the stream ambiguous

| **SUSHI** | 100% | 15 symbols | Perfect |2. **No word boundaries**: No long pauses between words

| **SERIES** | 100% | 13 symbols | Perfect |3. **Variable timing**: Being under stress, her dot and dash durations varied significantly

| FREE HER | 94.1% | 17 symbols | **Not even a perfect match** |4. **Noise between phrases**: Involuntary blinking between intentional Morse phrases corrupts any continuous decode



FREE HER is objectively the **worst** match at its own position. BUSHER and HASHER match perfectly with equal or greater length.The solution was to treat the stream as a **continuous bitstring** and use **fuzzy pattern matching** against candidate phrases, rather than trying to segment into letters first.



### The "MISS" Match — Also MESH---



MISS and MESH encode to the identical Morse string: `--..........`. A "100% match for MISS" is equally a 100% match for MESH, and for any other word sharing that Morse encoding.## Files



### Longest Perfect Matches in the Stream- `post.mp4` — Original video

- `ear_timeseries_dlib.csv` — Per-frame EAR values (3073 frames)

| Word | Position | Morse Length | Letters |- `ear_pereye.csv` — Per-frame left/right/avg EAR

|------|----------|-------------|---------|- `blinks_raw.json` — Raw detected blinks

| REMEDILESS | 34 | 23 | 10 |- `shape_predictor_68_face_landmarks.dat` — dlib landmark model

| MYCENAEAN | 21 | 20 | 9 |

| BUSHER | 41 | 18 | 6 |## Technical Notes

| HASHER | 42 | 17 | 6 |

| ALIENIST | 5 | 17 | 8 |- Video: 30 FPS, 3073 frames, 102.4 seconds

- 104 merged blinks detected (user estimated ~150; aggressive detection finds up to 155)

REMEDILESS (meaning "without remedy") at 23 symbols is the longest perfect match in the entire stream. Should we conclude she was blinking "REMEDILESS"? Of course not — it's coincidence, just like SEND HELP.- EAR range: 0.079 – 0.428, median 0.296

- Per-eye analysis confirmed symmetric blinking (not winking)

---- Duration-depth correlation: -0.470 (moderate inverse — deeper blinks tend to be longer)


## Corrected Analysis 2: Random Baseline Comparison

We generated 20 random binary streams with the same length (104 symbols) and same dot/dash ratio (62:42), then ran the identical dictionary matching.

### Results

| Metric | Real Stream | Random Mean ± Std | Z-Score |
|--------|-------------|-------------------|---------|
| Perfect morse matches | 959 | 980.2 ± 28.2 | **−0.75** |
| Longest perfect match | 23 symbols | 21.4 ± 1.7 | +0.91 |

**The real blink stream has *fewer* perfect matches than the average random stream.** The z-scores are well within normal range (|z| < 1). By every metric, the real stream is indistinguishable from shuffled noise.

Individual random streams: perfect matches ranged from 937 to 1,030 (real = 959). Longest perfect matches ranged from 19 to 24 symbols (real = 23). The real stream sits squarely in the middle of the distribution.

---

## Corrected Analysis 3: Unbiased DP Tiling

We used dynamic programming with the **full dictionary** (no word preselection) to find the minimum number of words needed to perfectly tile the entire 104-symbol stream, and to enumerate all possible tilings.

### Results

- **Minimum words to perfectly tile the stream: 8**
- **Distinct 8-word tiling structures found: 100+** (capped enumeration)
- **Each structure has multiple word choices per slot** (many English words share the same Morse encoding)

### Sample Tilings (first word option per slot)

| # | Message |
|---|---------|
| 1 | sialia hugo afret treeiness rottle outawe yoky sis |
| 2 | sialia hugo afret treeiness rottle outawe noop messe |
| 3 | sialia hugo afret treeiness rottle outawe tammy wiss |
| 4 | sialia hugo afret treeiness awol jeany ajowan hie |
| 5 | sialia hugo afret treeiness awol junta cotman messe |
| 6 | sialia hugo afret treeiness awol juke majo wetness |
| 7 | sialia hugo afret khass snog djuka cotman messe |
| 8 | is alienist goldtit treeiness awol juke majo wetness |

None of these read as coherent messages. The stream tiles perfectly into dictionary words in hundreds of ways, but no tiling produces anything meaningful — including the distress message. (The original "I SEND HELP FREE HER I MISS HER" required fuzzy matching at 86–94% and couldn't tile the full stream without declaring 44% of it as "stress blinking.")

### Word Choice Explosion

The first tiling structure alone allows **32 different messages** from word substitutions (e.g., position 0–5 can be IS, SI, HE, EH, or SEE; position 39–56 can be TREEINESS or TENSENESS; position 96–104 can be SIS, SHE, IHI, or SSI).

---

## Why Morse-From-Blinks Doesn't Work

Even if someone *were* intentionally blinking Morse code, decoding it from a video is fundamentally unreliable because:

1. **No letter boundaries**: Without pauses between letters, a continuous dot/dash stream is exponentially ambiguous. The same stream can be parsed into completely different letter sequences.

2. **No word boundaries**: Without longer pauses between words, there's no way to know where one word ends and another begins.

3. **Involuntary blinks are noise**: A person blinks 15–20 times per minute involuntarily. These blinks are indistinguishable from intentional Morse dots.

4. **Duration threshold is arbitrary**: Choosing dot_max=5 vs 6 vs 7 frames changes the entire binary stream. There's no ground truth for the threshold.

5. **The dictionary is too large**: English has hundreds of thousands of words. Any sufficiently long binary stream will contain perfect matches for thousands of them at every position. This is not evidence of encoding — it's combinatorial inevitability.

---

## Lessons Learned

1. **Always test against the null hypothesis.** If we had compared the real stream to random streams from the start, we would have immediately seen it's not special.

2. **Never search only for what you expect to find.** Using a curated distress-word list guaranteed we'd "find" a distress message.

3. **Fuzzy matching is dangerous.** Allowing 85–94% matches dramatically expands the space of "hits" while feeling rigorous.

4. **Gaps are not evidence.** Declaring non-matching regions as "stress blinking" made the hypothesis unfalsifiable.

5. **Extraordinary claims require extraordinary evidence.** "Celebrity is blinking a secret distress message" is an extraordinary claim. A z-score of −0.75 is not extraordinary evidence.

---

## Files

| File | Description |
|------|-------------|
| `post.mp4` | Original video (not in repo) |
| `ear_timeseries_dlib.csv` | Per-frame EAR values (3073 frames) |
| `ear_pereye.csv` | Per-frame left/right/avg EAR |
| `random_baseline.py` | Random stream comparison script |
| `random_baseline_results.json` | Full random baseline data |
| `viterbi_tiling.py` | Unbiased DP tiling script |
| `viterbi_results.json` | DP tiling results |
| `ANALYSIS_REPORT_ORIGINAL.md` | The original biased report (preserved for transparency) |

## Technical Notes

- Video: 30 FPS, 3073 frames, 102.4 seconds
- 104 merged blinks detected
- EAR range: 0.079 – 0.428, median 0.296
- Per-eye analysis confirmed symmetric blinking (not winking)
- Python 3.14, dlib, scipy, numpy
- Dictionary: macOS `/usr/share/dict/words` (227,624 words)
- Random baseline: 20 shuffled streams, same dot/dash ratio
- DP tiling: full dictionary, perfect matches only, minimum word count objective
