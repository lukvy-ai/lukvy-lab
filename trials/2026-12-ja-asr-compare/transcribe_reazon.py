#!/usr/bin/env python3
"""Transcribe with ReazonSpeech k2 v2 (sherpa-onnx offline transducer, greedy, CPU).
ReazonSpeech k2 v2 で起こす（sherpa-onnx 2.0.3、greedy、CPU）。

Usage / 使い方:
  python3 transcribe_reazon.py <model folder> <out.json> <wav ...>
  model folder: https://huggingface.co/reazon-research/reazonspeech-k2-v2 (revision 291488c8):
  encoder-epoch-99-avg-1.onnx, decoder-epoch-99-avg-1.onnx, joiner-epoch-99-avg-1.onnx, tokens.txt (fp32).
Long audio is cut at the quietest point between CHUNK_LO and CHUNK_HI seconds (default 6 and 12; environment variables)
and given piece by piece. Given 20 s in one piece, the model returned only the later part, so the audio is cut.
This is my own way of feeding it; the official reazonspeech package was not used.
長い音は、6〜12秒の間でいちばん静かな所で切って順に渡す（公式の reazonspeech の包みは使っていない。うちの組み方）。
"""
import json, os, sys, time
import numpy as np, soundfile as sf, sherpa_onnx

D, OUT, WAVS = sys.argv[1], sys.argv[2], sys.argv[3:]
t0 = time.time()
rec = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=os.path.join(D, 'encoder-epoch-99-avg-1.onnx'), decoder=os.path.join(D, 'decoder-epoch-99-avg-1.onnx'),
    joiner=os.path.join(D, 'joiner-epoch-99-avg-1.onnx'), tokens=os.path.join(D, 'tokens.txt'),
    num_threads=8, sample_rate=16000, feature_dim=80, decoding_method='greedy_search')
load = time.time() - t0


def chunks(a, sr):
    i, n = 0, len(a)
    lo, hi = int(os.environ.get('CHUNK_LO', 6)), int(os.environ.get('CHUNK_HI', 12))
    while i < n:
        if n - i <= hi * sr:
            yield a[i:]; return
        win = a[i + lo * sr:i + hi * sr]; hop = sr // 50
        e = np.array([np.mean(win[j:j + hop] ** 2) for j in range(0, len(win) - hop, hop)])
        cut = i + lo * sr + int(np.argmin(e)) * hop + hop // 2
        yield a[i:cut]; i = cut


res = {'model': 'reazonspeech-k2-v2 (sherpa-onnx 2.0.3, greedy, fp32)', 'load_s': round(load, 2), 'items': {}}
for p in WAVS:
    a, sr = sf.read(p, dtype='float32'); t = time.time(); parts = []
    for c in chunks(a, sr):
        s = rec.create_stream(); s.accept_waveform(sr, c); rec.decode_stream(s); parts.append(s.result.text)
    res['items'][os.path.basename(p)] = {'text': ''.join(parts), 'sec': round(time.time() - t, 2), 'audio_s': round(len(a) / sr, 2)}
    print(os.path.basename(p), res['items'][os.path.basename(p)]['sec'], ''.join(parts)[:40], flush=True)
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
