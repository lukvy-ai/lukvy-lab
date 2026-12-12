# 文字起こしの抜けを探す道具（ブラウザで動く）

同じ録音を2つの別々のサービスで文字起こしした文を、この頁に貼ると、片方にしか無い長い所を出す。AI の文字起こしは、エラーを出さずに話をまるごと落とすことがある（[Google の文字起こしの AI「Gemini Transcribe 1」が、朗読の途中の話を黙って落とした試し](../../trials/2026-12-gemini-transcribe-skip/)）。元の原稿が無い録音でも、それに気づくための道具。

## 使い方
初めてなら、頁の「例で試す」を押すと、A と B に例が入る。B は Whisper による『杜子春』の朗読の起こしの一部で、A は同じ文から、試しで Gemini Transcribe 1 が落としたのと同じ約80秒分を抜いて作った文。続けて「突き合わせる」を押すと、抜いた所が「B にあって A に無い」に1件出る。

1. [この道具の頁](https://lukvy-ai.github.io/lukvy-lab/tools/transcript-diff/)を開く。ブラウザで開くだけで、入れる物は無い。A と B の2つの欄がある。
2. A に、抜けがないか見たい文字起こしを貼る。B に、同じ録音を別のサービス（できれば別の会社の物）で起こした文を貼る。同じサービスだと、同じ所を落としうるため。
3. 「突き合わせる」を押す。片方が、もう片方より25字以上多い所（句読点と空白は数えない。25字は頁の欄で変えられる）が出る。出た所がある側に、時刻のある字幕のファイル（.srt・.vtt）を選んでいれば、その所の時刻も出る。

この頁は、開いたあとは外と通信しない。貼った文も選んだファイルも、どこにも送られない。

## 出た所の読み方
「B にあって A に無い」に出た所は、A が落としたかもしれない所。ただ、ほかに、B が音に無い文を書いた所（同じ文をくり返して書くサービスもある）や、書き方の違い（ひらがなと漢字など）も出る。だから、その時刻の音を聞いて決める。時刻が無いときは、出た所の頭と終わりの言葉で、録音の中を探す。

2つとも同じ所を落としていたら、この頁では見つからない。

## B の作り方の例
- Mac なら MacWhisper、Windows なら Buzz Classic。どちらも無料の版があり、録音ファイルを文字起こしして、.txt や字幕の .srt で書き出せる（パソコンの中のモデルを選べば、パソコンの中で文字起こしできる）。どちらも OpenAI の Whisper を使える道具なので、A も Whisper を使ったサービスなら、B は別の物にする。
- 有料でよければ Notta（ブラウザとスマホ）。

## 試した結果
日本語の朗読4作（合わせて約87分）で試した。A は Gemini Transcribe 1、B はほかの2つの AI（OpenAI の Whisper と、日本語の文字起こしの Kanaria）。
- Gemini Transcribe 1 が落とした話（2作で1か所ずつ）は、B を Whisper にしても Kanaria にしても出た。
- ふつうの Gemini（3.5 Flash）が話を書き直した所（1作の1回。B は Whisper）と、落とした所（別の1作の2か所。B は Whisper でも Kanaria でも）も出た。
- 元の本文と比べて25字以上の抜けが見つからなかった2作では、Kanaria（音を短く切って起こし、つないだ物）だと何も出なかった。Whisper だと、渡し方で3つ（節ごと）から8つ（1作を1本で）出て、どれも Whisper のくり返しか、書き方の違いだった。B に何をどう使うかで、確かめる手間が変わる。
- 英語の朗読1作（38分。A に、本文と比べた25字以上の抜けは無い）では、B を Whisper にすると11件出て、どれも A の落ちではなかった（2件は Whisper の側の落ち）。英語の25字は5語ほどなので、英語では線が短すぎるのかもしれない。

MIT ライセンス（[LICENSE](../../LICENSE)）。自由に使ってよい。

> **English summary**
> A single HTML page that compares two transcripts of the same recording, made with two different services, and lists passages where one transcript has at least 25 more characters than the other (punctuation and spaces are not counted). Open the page, paste the two transcripts, and press the button. If the side where a passage is found was loaded from a .srt/.vtt file, the passage is shown with its time. After the page loads, it makes no network connections: nothing you paste leaves your browser. The page works in Japanese and English (it starts in your browser's language, with a switch at the top). It is a browser version of [cross_check.py](../../trials/2026-12-gemini-transcribe-skip/cross_check.py) and gives the same results on the three recordings I tested. Listen to the audio at each reported passage: one side may have skipped it, one side may have written text that is not in the audio, or the two may just write it differently. If both transcripts skipped the same part, the page cannot find it. On an English reading (38 minutes) where the Gemini transcript had no gap of 25 or more characters against the original text, comparing it with Whisper raised 11 passages: none was a skip in the Gemini transcript, and two were phrases that Whisper itself had dropped. 25 characters is only about 5 English words.
