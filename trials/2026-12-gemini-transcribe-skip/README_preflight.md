# Gemini Transcribe 1 に渡す録音と文字起こし結果を確認する

`preflight.py` は、Google の文字起こしモデル Gemini Transcribe 1 に渡す録音から、全チャンネルのサンプル値がちょうどゼロの区間（デジタル無音）を探します。見つけた無音は雑音に置き換えるか、短くできます。文字起こしの後は、録音の末尾と最後の語の終了時刻を比べて、聞き直す箇所を見つけられます。

Python 3.7 以降の標準ライブラリで動きます。無音の検出と編集にはモノラルまたはステレオの16ビット PCM WAV を使います。コマンドは手元のファイルだけを読み書きします。編集した WAV は新しいファイル名で保存します。

## 渡す前にデジタル無音を探す

```sh
python3 preflight.py scan recording.wav --min 1.0
```

`scan` は `--min` 秒以上続くデジタル無音について、開始・終了・長さを秒で表示します。初期値は1.0秒です。各時刻は小数第2位まで表示し、終了時刻は区間の直後を指します。下の2つの編集コマンドも同じ条件で無音を探します。

```sh
python3 preflight.py fill recording.wav filled.wav --min 1.0 --dbfs -50 --seed 1213
```

`fill` は無音区間をガウス白色雑音に置き換え、録音の長さを保ちます。`--dbfs` は雑音の目標 RMS レベルです。実際の RMS は乱数のばらつきと16ビット整数への丸めやクリッピングで変わります。同じ入力、設定、Python 実行環境で同じ雑音を作るには同じ `--seed` を指定します。例はすべて初期値です。

```sh
python3 preflight.py shorten recording.wav shortened.wav --min 1.0 --keep 0.5
```

`shorten` は各無音区間の先頭を `--keep` 秒分だけ残します。初期値は0.5秒で、録音のサンプル単位に丸めます。残す長さ以下の区間はそのままです。表示される対応表の各行に、元の開始・終了と短縮後の開始・終了が並びます。

短縮後の発話時刻を元に戻すには、その時刻までに終わった短縮区間の削除時間をすべて足します。削除時間は各行で元の区間長から短縮後の区間長を引いて求めます。たとえば試しの出力「元の18.50〜78.50秒 → 短縮後の18.50〜19.00秒」では、19.00秒以降の時刻に59.50秒を足します。秒の丸めを避けたい場合は、表のフレーム番号で差を求めて `sample_rate_hz` で割ります。

## 文字起こしの後に最後の語の時刻を確認する

```sh
python3 preflight.py lastword answer.json recording.wav --gap 10
```

語ごとの時刻を含む `generateContent` の応答 JSON と、実際に文字起こしした PCM WAV を指定します。`lastword` は最初の候補の全パートを見て、最後の語の終了時刻、録音の長さ、差を秒で表示します。差が `--gap` 秒を超えると警告します。初期値は10秒です。末尾に話があるかは、最後の語の時刻から録音を聞いて確かめてください。

## 12月13日の試しで起きたこと

2026年12月13日の試しから各条件1回の応答を比べると、2つの発話の間に10秒・30秒・60秒のデジタル無音を入れた録音では、いずれも無音の後の発話が抜けました。無音を0.5秒にした録音と、60秒の区間を小さな白色雑音（約 −50 dBFS RMS）にした録音では、後の発話も文字起こしに出ました。語ごとの時刻を付けた応答の例では、97.00秒の録音で最後の語が18.28秒に終わり、60秒の無音の後の発話が抜けていました。

これらは試した録音と設定での結果です。どの長さの無音から発話が抜けるか、別の録音でも同じ編集で抜けを防げるかは分かっていません。試しの記録は、同じフォルダの README の[「2026年12月13日の試し」の節](README.md#2026年12月13日の試し語の時刻のくり返しと60秒の無音読み方は回す前に決めました)にあります。

## English

`preflight.py` finds exact digital silence in 16-bit mono or stereo PCM WAVs. It can replace silence with Gaussian white noise or shorten it and print a time mapping. Given a saved Gemini Transcribe 1 response with word timestamps, it can also flag a long gap after the final word. It runs locally with Python’s standard library.
