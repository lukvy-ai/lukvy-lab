#!/usr/bin/env python3
"""Join the per-section outputs of the transcribe_*.py scripts into one transcript per work, and print the speed.
節ごとの起こしを作品ごとにつなぎ（区切りの文字は入れない）、速さ（音1分あたりの秒）を出す。

Usage / 使い方:
  python3 collect.py <out transcripts.json> <tool name>=<run json> ...
Works: gongitsune (6 sections), toshisyun (6), yonendowa1 (2). Sections are joined in file-name order.
Speed: seconds spent transcribing / minutes of audio, over the 14 reading sections (model loading not included).
"""
import json, sys

WORKS = ['gongitsune', 'toshisyun', 'yonendowa1']
out = {}
for arg in sys.argv[2:]:
    tool, path = arg.split('=', 1)
    it = json.load(open(path))['items']
    out[tool] = {}
    for w in WORKS:
        ks = sorted(k for k in it if k.startswith(w + '_'))
        out[tool][w] = ''.join(it[k]['text'] for k in ks)
    ks = [k for k in it if k.split('_')[0] in WORKS]
    print(f"{tool}: {len(ks)} sections, {sum(it[k]['sec'] for k in ks) / sum(it[k]['audio_s'] for k in ks) * 60:.2f} s per audio minute")
json.dump(out, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
