#!/usr/bin/env python3
"""Compare a transcript with the reference text and list long passages the transcript is missing.
本文（答え）と起こしを比べ、起こしに無い長い並び（既定で25字以上）を出す。

Usage / 使い方:
  python3 whole_gaps.py reference.txt transcript.txt
  python3 whole_gaps.py reference.txt transcript.json --min 40
reference.txt: the reference text as plain text (for Aozora Bunko files, remove the ruby 《…》, ｜ and ［＃…］ notes first).
transcript: a .txt, or a .json with a "text" field.
Both sides are normalized by removing whitespace and punctuation (、。「」 etc.) and lowercasing before comparing with difflib.
A "gap" is a delete/replace block where the reference side is at least --min characters longer than the transcript side.
"""
import argparse, difflib, json, re

PUNCT = r'[\s、。，．,.「」『』（）()？！?!…・―ー〜:："\'\-;“”‘’—–_\[\]*]'


def read(path):
    if path.endswith('.json'):
        return json.load(open(path, encoding='utf-8'))['text']
    return open(path, encoding='utf-8').read()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('reference'); p.add_argument('transcript')
    p.add_argument('--min', type=int, default=25)
    o = p.parse_args()
    R, H = (re.sub(PUNCT, '', read(x)).lower() for x in (o.reference, o.transcript))
    sm = difflib.SequenceMatcher(None, R, H, autojunk=False)
    gaps = [{'reference_chars': i2 - i1, 'transcript_chars': j2 - j1, 'head': R[i1:i1 + 20], 'tail': R[max(i1, i2 - 15):i2]}
            for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag in ('delete', 'replace') and (i2 - i1) - (j2 - j1) >= o.min]
    print(json.dumps({'reference_len': len(R), 'transcript_len': len(H), 'ratio': round(sm.ratio(), 3), 'gaps': gaps}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
