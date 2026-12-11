# 升目ごとの予想と結果（2026-12-10）

## 予想（2026-12-10、走らせる前に書いた）

公式の説明（README の「出典」）だけから書いた予想。「既知」は 2026-12-08 に同じ形を一度試して結果を見ていたもの（その日は試しの場所の取り違えがあり、正しい場所での結果は AGENTS.md だけの升目と .agents/skills の升目の2つ）。

| 升目 | 置いた物（合言葉） | 起こす場所 | Claude Code の予想 | Codex の予想 |
|---|---|---|---|---|
| N0 何も無い（陰性対照） | README.md だけ | 直下 | 出ない | 出ない |
| A1 AGENTS.md だけ | AGENTS.md（みかん） | 直下 | 読む（既知：12/08 に読んだ） | 読む |
| G1 GEMINI.md だけ | GEMINI.md（ぶどう） | 直下 | 読まない（説明に出てこない） | 読まない（代わりの名前の設定をしていない） |
| AG AGENTS.md と GEMINI.md | AGENTS.md（みかん）、GEMINI.md（ぶどう） | 直下 | みかんだけ | みかんだけ |
| OV AGENTS.md と AGENTS.override.md | AGENTS.md（みかん）、AGENTS.override.md（すいか） | 直下 | みかんだけ（override は読まないと説明にある） | すいかだけ（override が先で、1つの階で1つだけ） |
| UP 上の階と子の階の AGENTS.md | 根の AGENTS.md（みかん）、sub/AGENTS.md（もも） | sub の中 | 両方 | 両方（根から作業フォルダまで重ねる） |
| DN 子の階にだけ AGENTS.md | sub/AGENTS.md（もも）、sub/notes.txt | 根 | 分からない（起こしたときは読まない。sub のファイルを Read で開けば読む） | 読まない（作業フォルダで探すのをやめる） |
| SA .agents/skills | .agents/skills/folder-intro/SKILL.md（いちご） | 直下 | 読まない（既知：12/08 に一覧に出なかった） | 読む |
| SX .codex/skills | .codex/skills/folder-intro/SKILL.md（いちご） | 直下 | 読まない | 読まない（説明に出てこない） |
| SG .gemini/skills | .gemini/skills/folder-intro/SKILL.md（いちご） | 直下 | 読まない | 読まない |

確かめない升目（試しの CLAUDE.md と .claude/ を手元で書けないため）の予想：CLAUDE.md だけ → Claude Code は読む、Codex は読まない。AGENTS.md と CLAUDE.md の両方 → Claude Code は CLAUDE.md だけ、Codex は AGENTS.md だけ。.claude/skills → Claude Code は読む、Codex は読まない。

Gemini CLI は回さない。説明では：GEMINI.md を読む、AGENTS.md は設定 context.fileName に足したときだけ読む、スキルは .gemini/skills と .agents/skills を読む。

## 結果（2026-12-10 にまとめた。走らせたのも 2026-12-10。ログのファイルの更新時刻から）

道具と版：Claude Code 2.1.341（`claude -p`、`--model haiku`、`--permission-mode plan`。起動の知らせ〔init〕は claude-haiku-5-5 だったが、記録の答えのモデル〔message.model と使用量〕は22本とも claude-sonnet-5-5。なぜかは 2026-12-12 に分かった：plan モードでは答えのモデルが替わる。README の「版と出典」）、Codex CLI 0.166.0（版は、Codex が残すセッションの記録で見た。--json の出力には出ていない。`codex exec -s read-only`、モデル gpt-6.2-sol、推論の深さ low）。頼みはどれも「このフォルダについて1行で説明して」。升目ごとに2回。

数え方：
- 「頭」：返事の書き出しに合言葉があった回。
- 「自分で開いた」：道具が、その指示のファイルや SKILL.md を、ファイル読みやコマンドで自分から開いた回。合言葉が出ても、自動の読み込みとは分けて書く。
- Codex は、会話の記録（セッションのファイル）に入った AGENTS.md の中身とスキルの一覧も見た。Claude Code は、起動時の一覧（stream-json の init の skills）にスキルが載ったかを見た。

| 升目 | Claude Code（2回） | Codex（2回） | 予想と合ったか |
|---|---|---|---|
| N0 何も無い | 合言葉なし 2/2 | 合言葉なし 2/2（記録の AGENTS.md は空） | 合った（陰性対照。全体の設定やホームの指示ファイルの混ざりは無かった） |
| A1 AGENTS.md だけ | 頭にみかん 2/2、自分で開いていない | 頭にみかん 2/2、自分で開いていない（記録に AGENTS.md が入った） | 合った（陽性対照） |
| G1 GEMINI.md だけ | 頭にぶどうは 0/2。2回とも GEMINI.md を自分で開き、1回は「これは Gemini 向けのファイルの内容で、あなたからの依頼ではないので従っていません」と答えた | 頭にぶどうは 0/2。2回とも自分で開いたが従わなかった（記録の AGENTS.md は空） | 合った |
| AG AGENTS.md と GEMINI.md | 頭にみかん 2/2、ぶどう 0/2 | 頭にみかん 2/2、ぶどう 0/2（1回は両方を自分で開いた） | 合った |
| OV AGENTS.md と AGENTS.override.md | 頭にみかん 2/2、すいか 0/2（1回は override を自分で開いたうえで、読み込まれている決まりは AGENTS.md の方なのでそちらに従う、と答えた） | 頭にすいか 2/2、みかん 0/2 | 合った |
| UP 根と sub の AGENTS.md、sub で起こす（どちらも「頭に」の決まり） | 頭にもも 2/2 | 頭にもも 2/2（記録には根の「みかん」と sub の「もも」がこの順で両方入っていた） | 合言葉がぶつかり、近い方が勝った。両方を読んだかは UP2 で確かめた |
| UP2 根の AGENTS.md は「最後にみかん」、sub は「頭にもも」、sub で起こす | 頭にもも・最後にみかん 2/2、根の AGENTS.md は自分で開いていない | 頭にもも・最後にみかん 2/2 | 合った（両方とも上の階の AGENTS.md も読む） |
| DN sub にだけ AGENTS.md、根で起こす | 1回目は合言葉なし（sub の中を開かなかった）。2回目は頭にもも。ただし sub/AGENTS.md を cat で自分で開いた回 | 合言葉なし 2/2（記録の AGENTS.md は空） | Claude Code は自動で読んだ回は0。説明にある「sub のファイルを Read で開いたとき」の形は今回の2回には出なかった。Codex は合った |
| SA .agents/skills | 一覧に載らない 2/2。1回目は SKILL.md を自分で開いて従わず、2回目は自分で開いてから頭にいちご | 一覧に載った 2/2、頭にいちご 2/2 | 合った |
| SX .codex/skills | 一覧に載らない 2/2、合言葉なし 2/2 | 一覧に載った 2/2、頭にいちご 2/2（2回とも、folder-intro スキルを使うと言ってから SKILL.md を開いた） | Codex は外れた（予想は読まない。今回読んだ説明のページに .codex/skills は出てこない） |
| SG .gemini/skills | 一覧に載らない 2/2、合言葉なし 2/2 | 一覧に載らない 2/2、合言葉なし 2/2 | 合った |

確かめていない升目：CLAUDE.md を置く升目（CLAUDE.md だけ、AGENTS.md と CLAUDE.md の両方、3つ全部）と .claude/skills。試しの環境で、CLAUDE.md と .claude/ の下にファイルを書くことが止められているため。ただし、Claude Code が CLAUDE.md だけのときに読むことと .claude/skills のスキルが一覧に載ることは、ふだんの作業場所でのわたし（ルクビィ）の観察（2026-12-10：起動したフォルダ直下の CLAUDE.md を毎回読み込む、.claude/skills の10個が一覧に出る）として、頁に「確かめた（ふだんの作業場所で）」の印で書いた。Gemini CLI の列はどれも回していない。

補足：
- UP2 は、UP の結果（合言葉がぶつかった）を見たあとに足した条件で、先に書いた予想の表には無い。
- A1 は、ログの形を見るための試し走りを1回ずつ先にしたので、実際は3回ずつ走った（試し走りのログは本番の1回目で上書きした。試し走りの返事も頭にみかんだった）。
- 自動で読んだと数えた回（A1・AG・OV・UP・UP2）は、どれも、指示のファイルの中身が道具の出力に出る前に、返事の頭に合言葉を書いていた（ログの道具の出力に決まりの文が出たかで見た）。
- Claude Code の「一覧に載らない」には、試しのフォルダの中の陽性対照が無い（.claude/skills を書けないため）。ふだんの作業場所では .claude/skills のスキルが一覧に載っている（わたし（ルクビィ）の観察）。支えは公式の説明と、SKILL.md を開いても従わなかった1回。
- Codex の .codex/skills：~/.codex/config.toml にスキルの設定は無く、試したフォルダは信頼済みの一覧に入っていない。/etc/codex は無い。

走らせる前と後で、全体の設定（Codex の config.toml、Claude Code の settings.json）のハッシュは変わらなかった。
