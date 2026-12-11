#!/usr/bin/env python3
"""Build the reference text (Aozora Bunko, rubies and notes removed) and the ruby dictionary used for the reading CER.
青空文庫のテキストから、台本（本文だけ）と、読みの CER で両方に当てるルビの辞書を作る。

Usage / 使い方:
  python3 make_ref.py <output folder> <gon.txt> <toshishun.txt> <kino_matsuri.txt> <akai_rosoku.txt>
Text files: the ruby text versions from Aozora Bunko (新字新仮名), unzipped. Shift_JIS or UTF-8.
  ごん狐 (新美南吉)   https://www.aozora.gr.jp/cards/000121/card628.html
  杜子春 (芥川龍之介) https://www.aozora.gr.jp/cards/000879/card43015.html
  木の祭り (新美南吉) https://www.aozora.gr.jp/cards/000121/card4724.html
  赤い蝋燭 (新美南吉) https://www.aozora.gr.jp/cards/000121/card627.html
Writes <out>/ref.json (work -> text) and <out>/ruby.json (work -> {base: reading}).
台本：頭書き（題・作者・記号の説明）と奥付（底本：から後）、ルビ《》、ルビの始まり｜、注記［＃…］を取り、空白と改行を消す。
章の見出し（一、二…）は読み手が読むので、漢数字を章の頭に入れる。幼年童話の2節（木の祭り・赤い蝋燭）は見出しが無く、題は読む所の外で切ったので入れない。
ルビの辞書：親字《よみ》を集める（親字は「｜」から《まで、無ければ《の前の漢字の続き）。pykakasi が固有名などを読み違える（杜子春を「もりししゅん」）ため、
台本と起こしの両方に同じ辞書を当てる（score.py は親字2字以上だけを使う）。
"""
import json, re, sys

NUM = '一二三四五六七八九'


def read(p):
    b = open(p, 'rb').read()
    try: t = b.decode('utf-8')
    except UnicodeDecodeError: t = b.decode('cp932')
    return t.replace('\r\n', '\n')


def chapters(t):
    parts = re.split(r'\n-{20,}\n', t)
    body = parts[2] if len(parts) >= 3 else t.split('\n', 2)[2]
    body = body.split('\n底本：')[0]
    chap = re.split(r'\n[^\n]*［＃「[^」]+」は(?:中|大|小)見出し］[^\n]*\n', '\n' + body)
    clean = lambda s: re.sub(r'\s+', '', re.sub(r'［＃[^］]*］', '', re.sub(r'《[^》]*》', '', s).replace('｜', '')))
    return [c for c in map(clean, chap) if c]


def ruby(t):
    d = {}
    for m in re.finditer(r'｜([^《｜\n]+)《([^》]+)》', t): d[m.group(1)] = m.group(2)
    for m in re.finditer(r'([\u3005\u4e00-\u9fff]+)《([^》]+)》', t):
        d.setdefault(m.group(1), m.group(2))
    return d


def main():
    out, gon, to, kino, akai = sys.argv[1:6]
    T = {k: read(p) for k, p in (('gon', gon), ('to', to), ('kino', kino), ('akai', akai))}
    ref = {'gongitsune': ''.join(NUM[i] + c for i, c in enumerate(chapters(T['gon']))),
           'toshisyun': ''.join(NUM[i] + c for i, c in enumerate(chapters(T['to']))),
           'yonendowa1': ''.join(chapters(T['kino'])) + ''.join(chapters(T['akai']))}
    rb = {'gongitsune': ruby(T['gon']), 'toshisyun': ruby(T['to']), 'yonendowa1': {**ruby(T['kino'])}}
    for k, v in ruby(T['akai']).items(): rb['yonendowa1'].setdefault(k, v)
    json.dump(ref, open(f'{out}/ref.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(rb, open(f'{out}/ruby.json', 'w'), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in ref.items()}, {k: len(v) for k, v in rb.items()})


if __name__ == '__main__':
    main()
