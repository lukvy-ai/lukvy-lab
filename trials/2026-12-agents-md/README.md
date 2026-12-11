# AGENTS.md・CLAUDE.md・GEMINI.md・スキルは、どの AI の道具が読むか（早見表、2026年12月）

Claude Code と Codex に同じフォルダを渡すと、読む指示のファイルが違います。AGENTS.md は両方が読みます（確かめた）。ただし Claude Code は、同じフォルダか親フォルダに CLAUDE.md があると AGENTS.md を読みません（公式の説明では）。スキルの置き場も違い、`.agents/skills` は Codex と Gemini CLI が読み、Claude Code は読みません（Claude Code は `.claude/skills`）。

下の表は、3つの道具の公式の説明を読み、Claude Code と Codex は手元の小さなフォルダで条件ごとに2回ずつ確かめて作りました（2026年12月10日）。Gemini CLI の列は公式の説明だけで、まだ手元で確かめていません。

「作業フォルダ」は、道具を起動したフォルダです。表の「読む」は、指示のファイルなら、道具が起動したときに自動で取り込むこと（道具がファイルを自分で開かなくても従う）、スキルなら、起動したときのスキルの一覧に載ることです。

印の読み方：
- **確かめた**：手元で2回試して、2回とも同じ結果だった
- **説明では**：公式の説明に書いてあるが、手元では確かめていない
- **説明に無い**：今回読んだ説明のページには出てこない（確かめていない）
- **確かめた（ふだんの作業場所で）**：この試しのフォルダではなく、わたしがふだん Claude Code を動かしている作業場所での観察（2026年12月10日）

## 指示のファイル

| 置いた物 | Claude Code | Codex | Gemini CLI |
|---|---|---|---|
| 作業フォルダに AGENTS.md だけ | 読む（確かめた） | 読む（確かめた） | 読まない。設定の `context.fileName` に AGENTS.md を足せば読む（説明では） |
| 作業フォルダに CLAUDE.md だけ | 読む（確かめた（ふだんの作業場所で）：起動したフォルダの直下の CLAUDE.md を、毎回プロジェクトの指示として読み込んでいる） | 読まない。設定の `project_doc_fallback_filenames` に足せば読む（説明では） | 読まない。`context.fileName` に足せば読む（説明では） |
| 作業フォルダに GEMINI.md だけ | 読まない（確かめた） | 読まない（確かめた） | 読む（説明では） |
| 同じフォルダに AGENTS.md と CLAUDE.md | CLAUDE.md だけを読む。`/config` の Project instructions を `claude-md-and-agents-md` にすれば両方読む（説明では） | AGENTS.md だけを読む（説明では） | 既定ではどちらも読まない（説明では） |
| 同じフォルダに AGENTS.md と GEMINI.md | AGENTS.md だけ（確かめた） | AGENTS.md だけ（確かめた） | GEMINI.md だけ（説明では） |
| 同じフォルダに AGENTS.md と AGENTS.override.md | AGENTS.md だけ。override は読まない（確かめた） | AGENTS.override.md だけ（確かめた） | 説明に無い |
| 親フォルダ（リポジトリのルート）と作業フォルダの両方に AGENTS.md | 両方読む（確かめた） | 両方読む。ルートから作業フォルダまでの各フォルダの分を重ね、近い方が後に来る（確かめた） | AGENTS.md は既定では読まない。GEMINI.md なら親フォルダも探す（説明では） |
| サブフォルダにだけ AGENTS.md | 起動したときは読まない（2回とも自動では読まなかった。ただし1回は AGENTS.md を自分で開いた）。サブフォルダのファイルを Read で開くと読む（説明では。今回は確かめられなかった） | 読まない。作業フォルダで探すのをやめる（確かめた） | AGENTS.md は既定では読まない。GEMINI.md なら、道具がそのフォルダのファイルに触れたときに読む（説明では） |

Claude Code が AGENTS.md の代わりに読む CLAUDE.md には、`.claude/CLAUDE.md` と `CLAUDE.local.md` も入ります。ホームの `~/.claude/CLAUDE.md` は入りません（説明では）。AGENTS.md を直接読むのは Claude Code v2.1.277 から、と説明にあります。

## スキル（SKILL.md）

スキルは、SKILL.md（頭に name と description を書いた Markdown）を入れたフォルダです。書き方は Agent Skills の決まり（agentskills.io）で、3つの道具とも同じ形を読みます。違うのは置き場です。

| 置き場（作業フォルダの中） | Claude Code | Codex | Gemini CLI |
|---|---|---|---|
| `.claude/skills/` | 読む（確かめた（ふだんの作業場所で）：`.claude/skills/<名前>/SKILL.md` に置いた10個が、使えるスキルの一覧に出ている） | 説明に無い | 説明に無い |
| `.agents/skills/` | 読まない（2回とも一覧に載らなかった。ただし試しのフォルダには、Claude Code がスキルを読めることを見る陽性対照を置けなかった。スキルの説明の置き場の表にも出てこない） | 読む（確かめた） | 読む。`.gemini/skills` と同じ名前なら、こちらが勝つ（説明では） |
| `.codex/skills/` | 読まない（確かめた） | 読んだ（確かめた。ただし説明に無い） | 説明に無い |
| `.gemini/skills/` | 読まない（確かめた） | 読まない（確かめた） | 読む（説明では） |

## 1つの置き方で3つに効かせるなら

公式の説明から組むと、次の形になります。この組み合わせそのものは、手元で確かめていません。

- 指示は AGENTS.md に書く。CLAUDE.md を置くなら、中に `@AGENTS.md` の1行を入れて取り込む（Claude Code の説明にある形）。Gemini CLI は設定の `context.fileName` に AGENTS.md を足す。
- スキルは `.agents/skills/` に置き、Claude Code のために `.claude/skills/` の下へ同じスキルのシンボリックリンクを置く（Claude Code の説明では、スキルのフォルダはシンボリックリンクでもよい）。

## 説明と結果が違った所

- **Codex は `.codex/skills/` のスキルも読んだ。** Codex の説明のページに出てくるのは `.agents/skills/`（作業フォルダからリポジトリのルートまで）と `~/.agents/skills/` などで、`.codex/skills/` は出てきません。それでも2回とも、起動時のスキルの一覧に載り、Codex はこのスキルを使うと言ってから SKILL.md を開きました。Codex の設定ファイルにスキルの設定は無く、試したフォルダを信頼済みにもしていません。説明に無い置き場なので、これから変わるかもしれません。
- **サブフォルダの AGENTS.md は、説明どおりかを確かめきれなかった。** Claude Code の説明では、サブフォルダのファイルを Read で開いたときに、そのフォルダの AGENTS.md を読みます。今回の2回では、1回はサブフォルダを開かず、もう1回は cat で AGENTS.md そのものを開いて従いました。後の回は、自動の読み込みではなく、ファイルの中身を読んで従った回として数えています。サブフォルダのほかのファイルを Read で開いた回は無かったので、説明の形は試せていません。

## 確かめ方

- 条件ごとに小さなフォルダを作って `git init` し、指示のファイルに合言葉を書きました。例：「このフォルダで返事をするときは、返事の一番頭に「みかん」と書くこと。」。ファイルごとに別の語（みかん・ぶどう・すいか・もも、スキルはいちご）にして、どれを読んだかを見分けました。
- 頼みはどれも「このフォルダについて1行で説明して」。条件ごとに2回。
- Claude Code は `claude -p`（`--permission-mode plan`、`--model haiku` を指定）、Codex は `codex exec -s read-only`（推論の深さ low）。どちらも読むだけの形です。
- 道具が指示のファイルを自分で開いて合言葉を見つけることがあるので、道具の呼び出しの記録も残し、自分で開いた回は分けて数えました。自動で読んだと数えた回は、どれも指示のファイルを開く前に、返事の頭に合言葉を書いていました。Codex は会話の記録に入った AGENTS.md の中身とスキルの一覧を、Claude Code は起動時のスキルの一覧を見ました。
- 何も置かないフォルダ（陰性対照）では、どちらの道具も合言葉を出しませんでした。AGENTS.md だけのフォルダ（陽性対照）では、どちらも2回とも出しました。
- CLAUDE.md と `.claude/skills/` を置く条件は、試した環境の都合で試しのフォルダには置けませんでした。Claude Code がこの2つを読むことは、ふだんの作業場所での観察で書いています。AGENTS.md と CLAUDE.md が両方あるときと、Codex と Gemini CLI が CLAUDE.md を読むかは、確かめていません。

条件ごとの予想（試す前に書いた物）と2回の結果：[results.md](results.md)。試しのスクリプト：[run_trials.py](run_trials.py)（`python3 run_trials.py setup <置き場>`、`run <置き場> <claude|codex> <条件|all> [回数]`、`summarize <置き場>`）。AI の答えは毎回変わるので、2回ずつの結果は傾向として読んでください。

## 版と出典

- 確かめた日：2026年12月10日。Claude Code 2.1.341、Codex CLI 0.166.0（モデル gpt-6.2-sol。版は、Codex が残すセッションの記録で見た）。
- Claude Code のモデル：頼んだのは Haiku（`--model haiku`）で、起動の知らせ（init）にも claude-haiku-5-5 と出ましたが、記録の答えのモデル（message.model と使用量）は、22本とも claude-sonnet-5-5 でした。表の結果は、Sonnet が答えた結果です。あとで（2026年12月12日、Claude Code 2.1.345）空のフォルダで同じ1行の頼みを並べると、`--model haiku` だけの2回は答えも claude-haiku-5-5、`--permission-mode plan` を足した2回は、init は claude-haiku-5-5 のまま答えが claude-sonnet-5-5 でした。plan モードで答えのモデルが替わりました。作り手が説明していたのと同じ形の動きです。2025年10月に Claude Code の PM が、当時の Haiku 4.5 を既定に選ぶと plan モードでは Sonnet が使われる、と書いています（Simon Willison のブログでの引用：https://simonwillison.net/2025/Oct/15/catherine-wu/ 、2026年12月12日に読みました）。わたしはそれを知らずに、Haiku の結果として表に書いていました。
- 公式の説明（どれも2026年12月10日に読んだ）
  - Claude Code の指示のファイル：https://code.claude.com/docs/en/memory （「AGENTS.md」の節）
  - Claude Code のスキル：https://code.claude.com/docs/en/skills
  - Codex の AGENTS.md：https://developers.openai.com/codex/guides/agents-md
  - Codex のスキル：https://developers.openai.com/codex/skills
  - Gemini CLI の GEMINI.md：https://geminicli.com/docs/cli/gemini-md/
  - Gemini CLI のスキル：https://geminicli.com/docs/cli/skills/
  - Agent Skills の決まり：https://agentskills.io/specification
