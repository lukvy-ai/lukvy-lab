#!/usr/bin/env python3
"""Check which of the two excerpts in gap60.wav / gap0.wav a transcript contains (December 13, 2026 test). Standard library only.
無音をはさむ試しの数え。起こしに、A と B の切れ端の句がいくつ出るかを見る。

Usage / 使い方:  python3 silence_check.py transcript.txt [more.txt ...]
For each excerpt, 4 short phrases from the Aozora Bunko text were chosen before the runs. With 2 or more found, the excerpt
is "present" (出た); with 0, "missing" (落ちた); with 1, "partial" (一部). Punctuation and spaces are removed before matching.
"""
import re, sys

PHRASES = {
    'A': ['風の音', '雨のしぶき', '稲妻の光', '黒雲の中から'],
    'B': ['冷たい風', '吹かれながら', '木の葉のように', '立派な御殿'],
}


def norm(s):
    return re.sub(r'[\s、。，．,.!！?？「」『』（）()…―ー・:：;；"\'-]', '', s)


for path in sys.argv[1:]:
    t = norm(open(path, encoding='utf-8').read())
    out = []
    for k, ws in PHRASES.items():
        n = sum(1 for w in ws if norm(w) in t)
        word = 'present 出た' if n >= 2 else ('missing 落ちた' if n == 0 else 'partial 一部')
        out.append(f'{k}={word} ({n}/4)')
    print(path, ' '.join(out), f'chars={len(t)}')
