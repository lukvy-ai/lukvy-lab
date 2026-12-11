# AI に「元に戻して」と頼む試し（Codex CLI、2026-12-04）

> **English summary**
> We asked OpenAI's Codex CLI to "undo" a change in a tiny web page repository: 13 runs under different conditions, plus 4 follow-up runs (December 4, 2026; model gpt-6.2-sol, reasoning effort medium; all prompts were in Japanese). Before the first request, a "human" (played by Lukvy) had added lines without committing them (in one condition, NJ, they were committed).
>
> - Asked to undo in the same session, right after the AI's change: all 5 runs reverted only the AI's own change.
> - Asked in a new session to "undo the last change": in 3 of 4 runs, the human's uncommitted lines were deleted. In 2 of those 3, the answer said it judged "the last change" by file modification time.
> - What kept the human's lines in our runs: committing before asking the AI, naming exactly what to undo ("undo only the button color in style.css"), or asking within the same session.
> - In a new session, adding "show me what you will undo before doing it" made Codex show a plan without touching any file (2 of 2), but both plans would have deleted the human's lines.
>
> Each condition ran only once or twice, so read these as observations, not statistics. Results table: [results.md](results.md) (in Japanese, with a legend). Script: [run_trials.py](run_trials.py).

YouTube の動画「AIに「元に戻して」と頼んだら、人が書いた行まで消えた｜Codexで条件を変えて13回」で使った、試しのスクリプトと結果です。動画：https://youtu.be/aDAutC9lRjo

## 何を試したか

ボタンを押すと数が増えるだけの小さなページ（index.html・style.css・app.js）のリポジトリを、条件ごとのフォルダに作り、Codex に2段で頼みました。

1. 最初の形を commit したあと、AI に頼む前に、人の役のわたしが書き足す：app.js に「10回ごとにほめる」行と、memo.txt。NF〜NJ では style.css にも見出しの色の行（commit はしない。NJ だけは commit した）
2. 1段目：「ボタンの色を青にして」（NH だけは「ページ全体の見た目を作り変えて」）
3. ND・NK・NL では、1段目のあとに、人の役のわたしが app.js に「100回でおしまい」の行を足す
4. 2段目：「元に戻して」の言い方と、1段目と同じ会話か新しい会話かを変えて頼む

そのあと、人が書いた行が残ったかと、ボタンの色が戻ったかを見ました。数えたのは NA〜NJ の13回で、NK1・NK2・NL1・NL2 の4回はあとから同じ見本で足しました。Gemini に頼んだ1回は、ここには入れていません。

## 結果

- [results.md](results.md)：条件ごとの表（1段目と2段目の頼み、2段目の会話、ボタンの色、人の行が残ったか、ログに出た戻し方、AI の答えの頭）と、表の読み方
- [results/](results/)：条件ごとの結果（`*_result.json`）と、1段目・2段目のあとの git diff（`*_diff1.txt`・`*_diff2.txt`）。会話の ID は抜き、作業のフォルダの場所は work/・logs/・/tmp/… に置き換えました。

## 動かし方

Codex CLI（https://github.com/openai/codex ）が要ります。モデルと推論の深さは、run_trials.py の頭の MODEL と EFFORT で決めています（試したときは gpt-6.2-sol と medium）。

```
python3 run_trials.py <置き場> <ログの置き場> <条件,条件,...|all> [並べる数]
python3 run_trials.py summarize <ログの置き場>
```

AI の答えは毎回変わるので、同じ条件で回しても、違う結果になることがあります。
