#!/usr/bin/env python3
"""Count long dropped passages and long extra passages: align the readings, and list runs of 15+ reading characters
that are in the reference but not in the transcript (dropped), or only in the transcript (extra, e.g. a repeated phrase).
読みで並べて、15字以上の抜け（台本にあって起こしに無い）と余計（起こしにだけある）を数える。

Usage / 使い方:
  python3 big_gaps.py <ref.json> <transcripts.json> [--ruby ruby.json] [--min 15] [--out gaps.json]
A run counts when the other side has less than a third of its length in the same place (difflib, autojunk off).
"""
import json, sys, difflib, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import reading


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


ref = json.load(open(sys.argv[1])); hyp = json.load(open(sys.argv[2])); mn = int(opt('--min', 15))
ruby = {w: {k: v for k, v in d.items() if len(k) >= 2} for w, d in json.load(open(opt('--ruby'))).items()} if opt('--ruby') else {}
out = {}
for tool, works in hyp.items():
    for w, t in works.items():
        if w not in ref: continue
        r = ref[w]; r = r['yomi'] if isinstance(r, dict) else r
        a, b = reading(r, ruby.get(w)), reading(t, ruby.get(w))
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False); gaps = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op in ('delete', 'replace') and i2 - i1 >= mn and (j2 - j1) < (i2 - i1) / 3: gaps.append(['dropped', i1, i2 - i1])
            if op in ('insert', 'replace') and j2 - j1 >= mn and (i2 - i1) < (j2 - j1) / 3: gaps.append(['extra', i1, j2 - j1])
        out.setdefault(tool, {})[w] = gaps
    n = lambda k: sum(g[0] == k for g in sum(out[tool].values(), []))
    print(f'{tool}: dropped {n("dropped")}, extra {n("extra")}')
if opt('--out'): json.dump(out, open(opt('--out'), 'w'), ensure_ascii=False, indent=1)
