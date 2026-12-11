#!/usr/bin/env python3
"""Compare two transcripts of the same audio (no reference text needed) and list long passages that only one of them has.
Usage: python3 cross_check.py gemini.txt whisper.json   (add --min N to change the 25-character threshold, --json for JSON output)
Inputs: .txt, .srt, .vtt, or .json with "segments" (openai-whisper CLI style dicts, or [start, end, text] lists).

答えの本文なしで、同じ音の起こし2つ（A と B）を突き合わせ、片方にしか無い長い並びを出す。
黙って落とされた所（ある道具が話をまるごと書かなかった所）に、別の道具の起こしと比べて気づくための道具。標準ライブラリだけ（difflib）。

使い方：
  python3 cross_check.py gemini.txt whisper.json            # B にあって A に無い所と、その逆を、25字以上で出す
  python3 cross_check.py gemini.txt whisper.json --min 40   # 字数の線を変える
  python3 cross_check.py gemini.txt whisper.json --json     # JSON で出す
入力：.txt（起こしの文）、.srt・.vtt（字幕）、"text" と "segments" を持つ JSON（segments は [[始め秒, 終わり秒, 文], ...] か、
  openai-whisper の CLI が書く {"start", "end", "text"} の辞書の並び）。
  segments があれば、出した所の時刻（秒）を添える。
比べる前に：空白と句読点・かぎかっこなどを外す（whole_gaps.py と同じ）。そのあと、続けて同じ文（。！？で区切った1文）が並ぶ所と、
  1文の中で同じ6字以上がすぐ続けてくり返す所を、1つにまとめる（Whisper は同じ文をくり返して書くことがあるため）。まとめた数を出す。
読み方：片方にしか無い長い並びは、(1) もう片方が落とした所、(2) 片方が音に無い文を書いた所、(3) 大きな聞き違い、のどれか。
  時刻を見て、その所の音を聞いて確かめる。2つとも同じ所を落としていれば、この道具では見つからない。
"""
import argparse, difflib, json, re, sys

# 英語でも使えるよう、; “ ” ‘ ’ — – _ [ ] * も外し、大文字を小文字にそろえる（12/11 に足した。日本語の結果は変わらないことを確かめた）
PUNCT = r'[\s、。，．,.「」『』（）()？！?!…・―ー〜:："\'\-;“”‘’—–_\[\]*]'


def _ts(s):
    """'00:01:02,500'（SRT）や '01:02.500'（VTT）を秒に。"""
    p = s.strip().replace(',', '.').split(':')
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(p)))


def _subs(text):
    """SRT・VTT の字幕を (始め, 終わり, 文) の並びに。番号の行、WEBVTT の頭、NOTE などは読み捨てる。"""
    out = []
    for block in re.split(r'\n\s*\n', text.replace('\r', '')):
        lines = [l for l in block.strip().split('\n') if l.strip()]
        for i, l in enumerate(lines):
            if '-->' in l:
                a, b = l.split('-->')
                body = ' '.join(re.sub(r'<[^>]+>', '', x) for x in lines[i + 1:])
                out.append((_ts(a), _ts(b.split()[0]), body))
                break
    return out


def load(path):
    """受ける形：.txt（文だけ）、.srt・.vtt（字幕）、.json（"text" と "segments"。segments は [始め, 終わり, 文] の並びか、
    openai-whisper の CLI が書く {"start", "end", "text", ...} の辞書の並び）。"""
    low = path.lower()
    if low.endswith('.json'):
        d = json.load(open(path, encoding='utf-8'))
        segs = d.get('segments') or []
        if segs and isinstance(segs[0], dict):
            return [(float(s['start']), float(s['end']), s['text']) for s in segs]
        if segs:
            return [(float(s), float(e), t) for s, e, t in segs]
        return [(None, None, d['text'])]
    if low.endswith('.srt') or low.endswith('.vtt'):
        return _subs(open(path, encoding='utf-8-sig').read())
    return [(None, None, open(path, encoding='utf-8').read())]


def units(segs):
    """(文, 時刻) の並びにする。文は 。！？ と改行で区切る。"""
    out = []
    for s, e, t in segs:
        for u in re.findall(r'[^。！？!?.\n]+[。！？!?.]?', t):
            out.append((u, s, e))
    return out


def build(segs):
    """正規化した字の並びと、字ごとの時刻、まとめた数を返す。"""
    chars, times, prev, merged = [], [], None, {'same_sentence': 0, 'inner_repeat': 0}
    for u, s, e in units(segs):
        n = re.sub(PUNCT, '', u).lower()
        if not n:
            continue
        while True:
            m = re.search(r'(.{6,}?)\1+', n)
            if not m:
                break
            merged['inner_repeat'] += len(m.group(0)) // len(m.group(1)) - 1
            n = n[:m.start()] + m.group(1) + n[m.end():]
        if n == prev:
            merged['same_sentence'] += 1
            continue
        prev = n
        chars.append(n); times += [(s, e)] * len(n)
    return ''.join(chars), times, merged


def spans(X, Y, TX, nmin, glue=8):
    """X にあって Y に無い、nmin 字以上の並び。違う所どうしの間の一致が glue 字より短ければ、1つの所としてつなぐ
    （長い落ちの中で、たまたま数字の一致した字で所が割れるのを防ぐ）。"""
    sm = difflib.SequenceMatcher(None, X, Y, autojunk=False)
    runs, cur = [], None
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            if cur and i2 - i1 >= glue:
                runs.append(cur); cur = None
            elif cur:
                cur[1], cur[3] = i2, j2
            continue
        if cur:
            cur[1], cur[3] = i2, j2
        else:
            cur = [i1, i2, j1, j2]
    if cur:
        runs.append(cur)
    res = []
    for i1, i2, j1, j2 in runs:
        if (i2 - i1) - (j2 - j1) >= nmin:
            t0, t1 = TX[i1][0], TX[i2 - 1][1]
            res.append({'chars': i2 - i1, 'other_side_chars': j2 - j1, 'start_s': t0, 'end_s': t1,
                        'head': X[i1:i1 + 15], 'tail': X[max(i1, i2 - 15):i2]})
    return res, round(sm.ratio(), 3)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('a'); p.add_argument('b')
    p.add_argument('--min', type=int, default=25)
    p.add_argument('--json', action='store_true')
    o = p.parse_args()
    A, TA, mA = build(load(o.a)); B, TB, mB = build(load(o.b))
    b_only, ratio = spans(B, A, TB, o.min)
    a_only, _ = spans(A, B, TA, o.min)
    r = {'a': o.a, 'b': o.b, 'min_chars': o.min, 'a_len': len(A), 'b_len': len(B), 'ratio': ratio,
         'merged_repeats': {'a': mA, 'b': mB}, 'in_b_not_a': b_only, 'in_a_not_b': a_only}
    if o.json:
        print(json.dumps(r, ensure_ascii=False, indent=1)); return
    fmt = lambda x: f"{x['start_s']:.1f}〜{x['end_s']:.1f}秒 " if x['start_s'] is not None else ''
    print(f"A {o.a}（{len(A)}字） / B {o.b}（{len(B)}字） / 並びの近さ {ratio}")
    print(f"くり返しをまとめた数：A 文{mA['same_sentence']}・文の中{mA['inner_repeat']}、B 文{mB['same_sentence']}・文の中{mB['inner_repeat']}")
    for name, lst in (('B にあって A に無い', b_only), ('A にあって B に無い', a_only)):
        print(f"\n## {name}（{o.min}字以上）：{len(lst)}件")
        for x in lst:
            print(f"- {x['chars']}字（向こうは{x['other_side_chars']}字） {fmt(x)}{x['head']}…{x['tail']}")


if __name__ == '__main__':
    main()
