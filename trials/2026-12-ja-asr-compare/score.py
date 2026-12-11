#!/usr/bin/env python3
"""Score transcripts against the reference: character error rate (CER) on characters and on readings.
起こしを台本と比べて、文字の誤り率（CER）を出す。

Usage / 使い方:
  python3 score.py <ref.json (work -> text)> <transcripts.json (tool -> work -> text)> [--ruby ruby.json] [--out scores.json]
Character CER (字の CER): NFKC -> numbers in Arabic digits to kanji numerals -> keep only letters and digits (punctuation,
symbols and spaces are not counted). Kanji vs. kana spelling differences count as errors.
Reading CER (読みの CER): the same string turned into hiragana readings with pykakasi (2.3.0), hiragana only. Spelling
differences (kanji or kana, okurigana) disappear; what remains is mostly hearing errors, plus pykakasi's reading mistakes.
--ruby: the Aozora Bunko ruby dictionary (make_ref.py) is applied to both the reference and the transcript (bases of 2+ characters only).
CER = edit distance / reference length (substitutions, deletions and insertions count 1 each).
台本の json の値は文字列か {surface, yomi}（読みの台本が別にあるとき。読みの CER は yomi で測る）。
Needs numpy and pykakasi."""
import json, re, sys, unicodedata
import numpy as np
import pykakasi
KK = pykakasi.kakasi()
DIG = '〇一二三四五六七八九'


def num_kanji(n):
    if n == 0: return '〇'
    out = ''
    for unit, ch in ((10**8, '億'), (10**4, '万')):
        if n >= unit:
            out += num_kanji(n // unit) + ch; n %= unit
    for unit, ch in ((1000, '千'), (100, '百'), (10, '十')):
        if n >= unit:
            q = n // unit; out += ('' if q == 1 else DIG[q]) + ch; n %= unit
    return out + (DIG[n] if n else '')


def surface(s):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub(r'\d+', lambda m: num_kanji(int(m.group())) if len(m.group()) < 9 else m.group(), s)
    return ''.join(c for c in s if unicodedata.category(c)[0] in 'LN')


def reading(s, rb=None):
    s = surface(s)
    for base in sorted(rb or {}, key=len, reverse=True):
        s = s.replace(base, rb[base])
    h = ''.join(x['hira'] for x in KK.convert(s))
    return ''.join(c for c in h if '\u3041' <= c <= '\u309f' or c == 'ー')


def dist(a, b):
    if not a: return len(b)
    if not b: return len(a)
    A = np.frombuffer(a.encode('utf-32-le'), dtype=np.uint32); B = np.frombuffer(b.encode('utf-32-le'), dtype=np.uint32)
    ar = np.arange(len(B) + 1, dtype=np.int64)
    prev = ar.copy()
    for i in range(1, len(A) + 1):
        cur = np.empty_like(prev); cur[0] = i
        sub = prev[:-1] + (B != A[i - 1])
        cur[1:] = np.minimum(sub, prev[1:] + 1)
        cur = np.minimum.accumulate(cur - ar) + ar
        prev = cur
    return int(prev[-1])


def main():
    ref = json.load(open(sys.argv[1])); hyp = json.load(open(sys.argv[2]))
    ruby = json.load(open(sys.argv[sys.argv.index('--ruby') + 1])) if '--ruby' in sys.argv else {}
    ruby = {w: {k: v for k, v in d.items() if len(k) >= 2} for w, d in ruby.items()}  # 1字の親字は文脈で読みが変わるので使わない
    out = {}
    for tool, works in hyp.items():
        out[tool] = {}
        for w, text in works.items():
            if w not in ref: continue
            r = ref[w]; rsurf = r['surface'] if isinstance(r, dict) else r; ryomi = r['yomi'] if isinstance(r, dict) else r
            rs, hs = surface(rsurf), surface(text); rr, hr = reading(ryomi, ruby.get(w)), reading(text, ruby.get(w))
            out[tool][w] = {'cer_surface': dist(rs, hs) / len(rs), 'cer_reading': dist(rr, hr) / len(rr), 'ref_chars': len(rs), 'hyp_chars': len(hs), 'ref_kana': len(rr)}
        tot = [v for v in out[tool].values()]
        if tot:
            n = sum(v['ref_chars'] for v in tot); nk = sum(v['ref_kana'] for v in tot)
            out[tool]['_all'] = {'cer_surface': sum(v['cer_surface'] * v['ref_chars'] for v in tot) / n, 'cer_reading': sum(v['cer_reading'] * v['ref_kana'] for v in tot) / nk, 'ref_chars': n, 'ref_kana': nk}
    for tool, works in out.items():
        print(tool, '  '.join(f"{w}: 字 {v['cer_surface']*100:.2f}% 読み {v['cer_reading']*100:.2f}%" for w, v in works.items()))
    if '--out' in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index('--out') + 1], 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
