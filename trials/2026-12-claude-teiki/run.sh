#!/usr/bin/env bash
# claude -p などの定期実行を包んで、止まり方をあとから見分けるための記録を残す。
# 使い方: run.sh <名前> <記録のファイル> -- <コマンド…>
#   例: run.sh nightly ~/teiki.log -- timeout 600 claude -p "…" --output-format json
# 記録の行：始める前に「時刻 start 名前」、終わったら「時刻 end 名前 code=終わりのコード」。
#   結果の JSON が読めれば subtype・is_error・turns（回数）・denials（断られた操作の数）、エラーなら msg（答えの頭）も書く。
#   end の行が無ければ、この包みごと止められた（強制終了、電源が落ちた、など）。
set -u
name="$1"; log="$2"; shift 2; [ "${1:-}" = "--" ] && shift
printf '%s start %s\n' "$(date +%FT%T%z)" "$name" >> "$log"
out="$(mktemp)"; err="$(mktemp)"
"$@" > "$out" 2> "$err"; code=$?
sum="$(python3 -I -c '
import json, sys
try:
    d = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("json=none"); sys.exit()
s = "subtype=%s is_error=%s turns=%s denials=%d" % (d.get("subtype"), json.dumps(d.get("is_error")), d.get("num_turns"), len(d.get("permission_denials") or []))
if d.get("is_error") and d.get("result"):
    s += " msg=\"%s\"" % " ".join(str(d["result"]).split())[:60]
print(s)
' "$out")"
printf '%s end %s code=%s %s\n' "$(date +%FT%T%z)" "$name" "$code" "$sum" >> "$log"
cp "$out" "$log.$name.json" 2>/dev/null; cp "$err" "$log.$name.err" 2>/dev/null
rm -f "$out" "$err"
exit "$code"
