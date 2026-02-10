from typing import List, Dict

MORSE_TABLE = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E',
    '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I', '.---': 'J',
    '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O',
    '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T',
    '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y',
    '--..': 'Z',
    '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4',
    '.....': '5', '-....': '6', '--...': '7', '---..': '8', '----.': '9'
}


def blinks_to_morse(blink_events: List[Dict], dot_dash_ms: float = 250.0,
                    intra_char_gap_ms: float = 250.0,
                    inter_char_gap_ms: float = 700.0,
                    word_gap_ms: float = 1400.0) -> str:
    times = []
    for b in blink_events:
        start_ms = int(round(b["start_s"] * 1000))
        end_ms = int(round(b["end_s"] * 1000))
        dur = max(1, end_ms - start_ms)
        mid = start_ms + dur // 2
        times.append((mid, dur))

    if not times:
        return ""

    times.sort()
    morse_letters = []
    current_symbol = []

    for i, (t, dur) in enumerate(times):
        symbol = '.' if dur < dot_dash_ms else '-'
        current_symbol.append(symbol)
        if i + 1 < len(times):
            next_t = times[i + 1][0]
            gap = next_t - t
            if gap >= word_gap_ms:
                morse_letters.append(''.join(current_symbol))
                morse_letters.append('/')
                current_symbol = []
            elif gap >= inter_char_gap_ms:
                morse_letters.append(''.join(current_symbol))
                current_symbol = []
            else:
                pass
        else:
            morse_letters.append(''.join(current_symbol))

    words = []
    current_word = []
    for token in morse_letters:
        if token == '/':
            if current_word:
                words.append(' '.join(current_word))
                current_word = []
        else:
            current_word.append(token)
    if current_word:
        words.append(' '.join(current_word))

    return ' / '.join(words)


def morse_to_text(morse: str) -> str:
    words = [w.strip() for w in morse.split('/')]
    out_words = []
    for w in words:
        letters = w.split()
        out = []
        for s in letters:
            out.append(MORSE_TABLE.get(s, '?'))
        out_words.append(''.join(out))
    return ' '.join(out_words)
