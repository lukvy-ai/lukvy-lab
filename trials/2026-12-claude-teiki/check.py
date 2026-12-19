"""run.sh の記録を読んで、回ごとに止まり方を1行で出す。

使い方: python3 check.py <記録のファイル>
"""
import re
import sys

runs = []  # 始まった順。同じ名前の回（毎晩の nightly など）も1回ずつ別に持つ
open_run = {}  # 名前 → まだ end の無い、いちばん新しい回
for line in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"(\S+) (start|end) (\S+)(.*)", line.strip())
    if not m:
        continue
    t, kind, name, rest = m.groups()
    if kind == "start":
        runs.append({"name": name, "start": t})
        open_run[name] = runs[-1]  # 前の回に end が無ければ、その回は end の無いまま残る
    else:
        r = open_run.pop(name, None)
        if r is None:
            runs.append({"name": name, "start": "?"})
            r = runs[-1]
        r["end"] = t
        r["rest"] = rest


def field(rest, key):
    m = re.search(key + r"=(\"[^\"]*\"|\S+)", rest)
    return m.group(1).strip('"') if m else None


for r in runs:
    name = r["name"]
    rest = r.get("rest", "")
    code = field(rest, "code")
    code = int(code) if code is not None else None
    sub = field(rest, "subtype")
    err = field(rest, "is_error") == "true"
    den = int(field(rest, "denials") or 0)
    msg = field(rest, "msg")
    if "end" not in r:
        why = "end の行が無い：包みごと止められた（強制終了、電源が落ちた、など）か、まだ動いている"
    elif code == 127:
        why = "始まらなかった：コマンドが見つからない（cron の PATH など）"
    elif code == 124:
        why = "時間切れで止められた（timeout）。結果の JSON は無い"
    elif sub == "error_max_turns":
        why = "回数の上限で切れた（--max-turns）"
    elif code == 0 and sub == "success" and den > 0:
        why = f"成功と出たが、許可の要る操作が {den} 回断られた（頼んだことをしていないかも）"
    elif code == 0 and sub == "success" and not err:
        why = "普通に終わった"
    elif err:
        why = f"エラーで終わった：{msg or '答えの文を見る'}"
    else:
        why = f"ほかの止まり方（code={code} subtype={sub}）"
    print(f"{name}\t{r['start']}\t{why}")
