# 数の表と比べ方（Gemini Transcribe 1 の抜けの試し）

[README.md](README.md) の裏付けです。日付は、ことわりの無い所は2026年12月11日です。

## 音

| 朗読 | 出どころ | 権利の表示 | 使った節 | つないだ1本の長さ |
|---|---|---|---|---:|
| 杜子春（芥川龍之介） | https://archive.org/details/toshisyun_um_librivox | CC0 1.0 | 6節すべて | 26分6秒 |
| ごんぎつね（新美南吉） | https://archive.org/details/gongitsune_um_librivox | CC0 1.0 | 6節すべて | 14分14秒 |
| 幼年童話（新美南吉） | https://archive.org/details/yonen_dowa1_um_librivox | Public Domain Mark 1.0 | 「木の祭り」「赤い蝋燭」の2節 | 6分51秒 |

- 節ごとに、頭と終わりの LibriVox の決まり文句を切り、節の後ろに2秒の無音を足して1本につなぎました（16kHz、モノラル、WAV）。
- 切る所は、faster-whisper small の語の時刻を見て決めました。

## 本文

- 青空文庫の新字新仮名の版（杜子春 card43015、ごん狐 card628、木の祭り card4724、赤い蝋燭 card627）。ルビ（《》）、ルビの始まり（｜）、注記（［＃…］）、頭書きと奥付を外しました。
- 朗読は、青空文庫と違う版から読んだ所があります（言い回しの違い）。抜けの数えは25字以上の並びだけを見るので、ここでは直していません。

## Gemini Transcribe 1 の渡し方

```json
{
  "contents": [{"parts": [{"fileData": {"mimeType": "audio/x-wav", "fileUri": "<Files API で上げた音の URI>"}}]}],
  "generationConfig": {"audioTranscriptionConfig": {"languageCodes": ["ja-JP"]}}
}
```

- `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-transcribe-1:generateContent`
- 問いの文は渡していません。答えの `candidates[0].content.parts[0].text` を起こしとしました（`audioTranscription.text` も同じ文でした）。

## 25字以上の抜け（本文と比べて。whole_gaps.py）

| 朗読 | Gemini（26分などの1本） | Whisper large-v3 |
|---|---|---|
| 杜子春 | 1か所。本文の字で407字（句読点と空白を外した字）。3回とも同じ | 1か所。25字（「雷鳴」の文）。1本で渡した |
| ごんぎつね | 0 | 0（1本で渡した） |
| 幼年童話 | 0 | 0（1本で渡した） |

- 同じ抜けを、数え方ごとに数えた数：
  - 435字：本文（青空文庫）の字を、句読点を含めて数えた（2回目の「黄金が埋まっている筈だから」から3回目の「…夜中に掘って見るが好い。」まで）。
  - 407字：whole_gaps.py（本文と Gemini の起こしの句読点と空白を外し、difflib の1つの区切りの字）。
  - 427字：cross_check.py で本文と Gemini の起こしを突き合わせた（間の一致が8字より短い所をつなぐので、前後の小さな区切りも入る）。
  - 450字：cross_check.py で Whisper と Gemini の起こしを突き合わせた（Whisper の字で数える。くり返しの言い回しの中で、境目がずれた所で出る）。
  - 507字：本文を読み（ひらがな）にそろえた字（下の「短く切った音」の数え）。

## 抜けた所の時刻

| 道具 | 始め（2回目の「…はずだから。」の終わり） | 終わり（3回目の「きっと車にいっぱいの。」の終わり） | 長さ |
|---|---:|---:|---:|
| Whisper large-v3（語の時刻） | 375.14秒 | 455.64秒 | 80.5秒 |
| ReazonSpeech k2 v2（字の出だしの時刻） | 375.82秒 | 455.62秒 | 79.8秒 |

- 26分の1本の 330〜500秒を切り出して起こし、切り出しの頭の時刻を足しました。
- ReazonSpeech は字ごとの出だしの時刻しか出ないので、最後の字の出だしで取りました。

## 短く切った音（Gemini に1回ずつ）

| 音 | 26分の1本の中の範囲 | 抜けた所の読み507字のうち、起こしに出た字 |
|---|---|---:|
| 短い方 | 356.7〜473.8秒（117秒） | 485（95.7%） |
| 長い方 | 0〜473.8秒（474秒） | 487（96.1%） |
| 26分の1本（比べ） | 全部 | 212（41.8%） |

- 読みは pykakasi でひらがなにし、青空文庫のルビ（親字が2字以上の物）を本文と起こしの両方に当ててから比べました。difflib で並べて一致した字を数えています。
- 26分の1本の 41.8% は、抜けた所の字が、長い起こしのほかの所の字とばらばらに一致した分です。

## 突き合わせ（cross_check.py、25字以上）

| 朗読 | A（Gemini） | B（Whisper large-v3） | B にあって A に無い | A にあって B に無い |
|---|---|---|---|---|
| 杜子春 | 26分の1本 | 26分の1本（段の時刻つき） | 2件：450字（371.9〜456.4秒、抜けた話）、149字（221.0〜243.3秒、Whisper が本文に無い文を書いた所） | 1件：27字（「雷鳴」の文。Whisper の落ち） |
| ごんぎつね | 1本 | 1本で渡した物（段の時刻つき） | 5件：39字（55.8〜56.0秒、Whisper のくり返し）、117字（Gemini 側84字）・264字（同211字）・145字（同115字）・165字（同137字）（409〜829秒、Whisper がひらがなだけで書き、Gemini が漢字まじりで書いた所） | 0件 |
| 幼年童話 | 1本 | 1本で渡した物（段の時刻つき） | 3件：35字（Gemini 側9字、172.6〜178.2秒）、86字（同4字、371.9〜381.9秒）、30字（同0字、398.9〜402.9秒）。どれも Whisper のくり返し | 0件 |
| ごんぎつね（比べ） | 1本 | 節ごとの起こしをつないだ物 | 2件：39字（Whisper のくり返し）、172字（Gemini 側137字。本文がひらがなの節での書き方の違い） | 0件 |
| 幼年童話（比べ） | 1本 | 節ごとの起こしをつないだ物 | 1件：35字（Gemini 側9字。Whisper のくり返し） | 0件 |

- 中身の分け方：出た並びを、本文（青空文庫）と比べて見ました。ごんぎつねと幼年童話の Gemini の起こしは、本文と比べて25字以上の抜けが0です。Whisper の1本の起こしは、本文と比べると、ごんぎつねで41字（くり返し）、幼年童話で32字・121字・30字（くり返し）を、本文に無い字として出しました。ごんぎつねのひらがなの所は、本文もひらがなで、本文と Whisper の間には25字以上の差が出ません。
- 続けて同じ文がくり返す所は1つにまとめますが、幼年童話のくり返しは、1秒ごとの段に分かれた数文がひとまとまりでくり返すので、まとまりませんでした。

- 杜子春の Whisper は、続けて同じ文がくり返す所を7か所まとめてから比べました。
- 間の一致が8字より短い所をつなぐ直しは、杜子春の結果を見てから足しました。足す前は、抜けた話が74字（371.9〜387.7秒）と375字（382.9〜456.4秒）の2件に割れていました。

## 突き合わせの2つ目を Kanaria v1.0 にしたとき（cross_check.py、25字以上）

| 朗読 | B にあって A に無い | A にあって B に無い |
|---|---|---|
| 杜子春 | 1件：429字（Gemini 側5字。抜けた話。くり返しの言い回しの中で境目がずれ、2回目の「可哀想だな、ではおれが好いことを」から3回目の「そうか、それは可哀想」の手前までとして出た） | 0件 |
| ごんぎつね | 0件 | 0件 |
| 幼年童話 | 0件 | 0件 |

- A は Gemini の起こし（上と同じ）、B は Kanaria v1.0（https://huggingface.co/Parakeet-Inc/kanaria 、revision f3a3e7d8、encoder.q8、greedy、onnxruntime の CPU）の起こし。Kanaria は1回に60秒までしか受けないので、6〜12秒の間のいちばん静かな所で切って渡し、起こしをつないだ（[kanaria_transcribe.py](kanaria_transcribe.py)）。時刻は付けていない。

## Whisper large-v3 の設定

faster-whisper の `WhisperModel('large-v3', device='cuda', compute_type='float16')` で、`transcribe(audio, language='ja', beam_size=5)`。ほかは既定です。26分の1本を、切らずに渡しました。

## 2作品目：グッド・バイ（39分。2026年12月12日）

- 音：LibriVox の13節の mp3（https://archive.org/details/good-bye_um_librivox 、CC0 1.0、杜子春と同じ読み手）を16kHz モノラルにし、頭と終わりの決まり文句と、13節の終わりの「未完」を切って、節ごとに2秒の無音を後ろに足して1本につないだ。39分22秒（2361.8秒）。節ごとの切り目（秒）は [data/gemini-transcribe-1_goodbye.json](data/gemini-transcribe-1_goodbye.json)。節の見出しの読み（「変心（一）」など）は音に残り、本文には無い。
- 本文：青空文庫の図書カード258（新字新仮名）から、ルビと注を外した13章（句読点と空白を外して12,582字）。20字以上の同じ並びが2回出る所は無い。抜けの直前の台詞と、抜けた所の最後の台詞は、どちらも「じゃないの。」で終わる（抜けた所の中にも、もう1つある）。
- 渡し方：Gemini Transcribe 1 は杜子春と同じ（generateContent、言語の ja-JP だけ）。3.5 Flash は杜子春と同じ頼みの文、Whisper large-v3 は杜子春と同じ設定で1本で渡した。どれも1回。

| 起こし | 本文と比べた25字以上の抜け（whole_gaps.py） | 起こしにだけある25字以上（同じ道具で、本文と起こしを入れ替えた） |
|---|---|---|
| Gemini Transcribe 1 | 1か所：2,268字（「田島は敵の意外の鋭鋒に」から「そんなにうまくも無いじゃないの」まで） | 0 |
| Gemini 3.5 Flash | 2か所：122字（「こりゃもう駄目かも知れない」から「寒気を覚えた」まで）と37字（「といういかにも力のありそうな男」から「雑誌社のものですけど」まで） | 0 |
| Whisper large-v3（1本で渡した） | 0 | 0 |

- Gemini Transcribe 1 の返事：finishReason は STOP、出力のトークン数は6,997（入力の音のトークンは59,045）。
- 抜けの時刻（Whisper の段の時刻）：Gemini Transcribe 1 の抜けは736.6〜1158.1秒（cross_check.py が Whisper と突き合わせて出した時刻。見出しの「行進」の（三）の読みから）。3.5 Flash の2か所は、1873.1秒からと2284.1秒から。

| A | B | B にあって A に無い（cross_check.py、25字以上） | A にあって B に無い |
|---|---|---|---|
| Gemini Transcribe 1 | Whisper large-v3（1本） | 1件：2,233字（抜けた所） | 0件 |
| Gemini Transcribe 1 | Kanaria v1.0 | 1件：2,209字（抜けた所） | 0件 |
| Gemini 3.5 Flash | Whisper large-v3（1本） | 2件：118字・37字（3.5 Flash が落とした所） | 0件 |
| Gemini 3.5 Flash | Kanaria v1.0 | 2件：131字・34字（3.5 Flash が落とした所） | 0件 |

## 英語の朗読：The Stolen White Elephant（38分。2026年12月12日）

- 音：LibriVox の朗読（https://archive.org/details/twainwhiteelephant 、Public Domain Mark 1.0、読み手1人）を16kHz モノラルにし、頭と終わりの決まり文句を切った。38分33秒（2313.2秒）。
- 本文：Project Gutenberg #3181（https://www.gutenberg.org/ebooks/3181 ）。句読点と空白を外し、小文字にそろえて30,576字。
- Gemini Transcribe 1（言語の en-US だけ、1回）：本文と比べた25字以上の抜けは0（whole_gaps.py）。
- cross_check.py で Whisper large-v3（1本）と突き合わせると、B にあって A に無い25字以上が8件、A にあって B に無い25字以上が3件。どれも、Gemini の抜け（本文と比べた25字以上）ではない。

## 2026年12月13日：語の時刻のくり返しと、60秒の無音をはさむ試し

- 語の時刻を返す設定：杜子春の3回（12月12日に1回、13日に2回）の起こしは、SHA-256 が3つとも同じ（e0cc2532…）。3つの言い回しは3つとも出た。隣どうしの語の時刻の空きのいちばん大きい物は3.62秒（676.46→680.08秒）。グッド・バイの2回の起こしも同じ（3d9bba2e…）で、本文と比べた25字以上の抜けは0。
- 無音の試し：gap60 の語の時刻なし2回とあり2回は、A が出て（4/4 と 3/4）、B が落ちた（0/4）。句読点を外して98字。gap0 の語の時刻なし1回は、A も B も 4/4 で202字。語の時刻ありの最後の語の終わりは18.28秒（97.0秒の音）。
- Whisper large-v3（faster-whisper の既定、beam 5）の gap60：A 4/4、B 0/4。cross_check.py（Gemini の語の時刻なしの1回目と比べ、25字以上）：Whisper の側だけに51字が1件（Whisper のくり返し）、Gemini の側だけに0件。
- 数：[data/word_timestamp_and_silence_1213.json](data/word_timestamp_and_silence_1213.json)。音の作り方：[make_silence_gap.py](make_silence_gap.py)。数え方：[silence_check.py](silence_check.py)。
- 無音の長さと雑音（12月13日、回す前に読み方を決めた）：Gemini Transcribe 1 の gap10・gap30（語の時刻なし）は B 0/4（97字）、gap60n は語の時刻なし・ありとも A・B 4/4。Whisper large-v3 は gap60 だけ B 0/4。kotoba-whisper v2.0・Qwen3-ASR-1.7B・ReazonSpeech k2 v2・Kanaria v1.0 は5つの音のどれでも B が2/4以上。cross_check.py：Gemini Transcribe 1 と Kanaria v1.0 で、gap10・gap30・gap60 とも B が1件（104・111・105字）。Gemini Transcribe 1 と Whisper large-v3 で、gap10（78字）・gap30（105字）は B が出て、gap60 は出ない。
- もっと小さい雑音（12月14日、回す前に読み方を決めた）：Gemini Transcribe 1（語の時刻なし）は gap60d90（約 -90dBFS）A 4/4・B 0/4（98字）、gap60d70（約 -70dBFS）A 3/4・B 0/4（96字）、gap60d60（約 -60dBFS）A 3/4・B 0/4（97字）。Kanaria v1.0 は3つとも A・B 4/4（203・205・202字）。cross_check.py：Gemini Transcribe 1 と Kanaria v1.0 で、3つとも B が1件（106・108・105字）。[data/quiet_noise_1214.json](data/quiet_noise_1214.json)
