#!/usr/bin/env python3
"""ReazonSpeech k2 v2 の重みを、kanaria_transcribe.py と同じ回し方（同じ切り方、onnxruntime の CPU、kaldi の fbank 80、greedy の RNN-T）で起こす。
Kanaria は ReazonSpeech k2 v2 から学び直したモデルなので、回す仕組みをそろえて、抜けの差がモデルの側か、回す仕組みの側かを分けるための物。
kanaria_transcribe.py との違いは3つだけ：重みのファイルの名前、encoder が fp32（ReazonSpeech は q8 の encoder を出していない）、
はじめの文脈が [0, 0]（k2 の decoder の決まりで、空白を2つ。Kanaria は作り手の例のとおり [-1, 0]）。
使い方：python3 reazon_ort_transcribe.py <重みのフォルダ> <出す json> <wav ...>
  重みのフォルダ：https://huggingface.co/reazon-research/reazonspeech-k2-v2（revision 291488c8）の encoder-epoch-99-avg-1.onnx・
  decoder-epoch-99-avg-1.onnx・joiner-epoch-99-avg-1.onnx・tokens.txt。要る物：onnxruntime、kaldi-native-fbank、soundfile、numpy。"""
import json, os, re, sys, time
import kaldi_native_fbank as knf
import numpy as np, onnxruntime as ort, soundfile as sf

MD, OUT, WAVS = sys.argv[1], sys.argv[2], sys.argv[3:]


def sess(name, threads):
    o = ort.SessionOptions(); o.intra_op_num_threads = threads
    return ort.InferenceSession(os.path.join(MD, name), o, providers=['CPUExecutionProvider'])


t0 = time.time()
enc, dec, joi = sess('encoder-epoch-99-avg-1.onnx', 4), sess('decoder-epoch-99-avg-1.onnx', 1), sess('joiner-epoch-99-avg-1.onnx', 1)
tok = {int(i): t for t, i in (re.match(r'^(.*)\s(\d+)$', l).groups() for l in open(os.path.join(MD, 'tokens.txt'), encoding='utf-8').read().splitlines())}  # ReazonSpeech の tokens.txt はタブ区切り
load = time.time() - t0


def fbank(samples):
    o = knf.FbankOptions()
    o.frame_opts.samp_freq = 16000; o.frame_opts.frame_length_ms = 25; o.frame_opts.frame_shift_ms = 10
    o.frame_opts.dither = 0; o.frame_opts.snip_edges = False; o.frame_opts.window_type = 'povey'; o.frame_opts.preemph_coeff = 0.97
    o.mel_opts.num_bins = 80; o.mel_opts.low_freq = 20; o.mel_opts.high_freq = 7600
    f = knf.OnlineFbank(o); f.accept_waveform(16000, samples.tolist()); f.input_finished()
    return np.asarray([f.get_frame(i) for i in range(f.num_frames_ready)], dtype=np.float32)


def recognize(samples):
    if not 9 <= (len(samples) + 80) // 160 <= 6000:
        return ''
    x = fbank(samples)
    frames, lens = enc.run(['encoder_out', 'encoder_out_lens'], {'x': x[None], 'x_lens': np.array([len(x)], dtype=np.int64)})
    ctx = np.array([[0, 0]], dtype=np.int64)
    d = dec.run(['decoder_out'], {'y': ctx})[0]; out = []
    for i in range(int(lens[0])):
        k = int(joi.run(['logit'], {'encoder_out': frames[0, i:i + 1], 'decoder_out': d})[0].argmax())
        if k != 0:
            out.append(tok[k]); ctx[0] = [ctx[0, 1], k]; d = dec.run(['decoder_out'], {'y': ctx})[0]
    return ''.join(out).replace('▁', ' ').strip()


def chunks(a, sr, lo=6, hi=12):
    i, n = 0, len(a)
    while i < n:
        if n - i <= hi * sr:
            yield a[i:]; return
        win = a[i + lo * sr:i + hi * sr]; hop = sr // 50
        e = np.array([np.mean(win[j:j + hop] ** 2) for j in range(0, len(win) - hop, hop)])
        cut = i + lo * sr + int(np.argmin(e)) * hop + hop // 2
        yield a[i:cut]; i = cut


res = {'model': 'reazonspeech-k2-v2 (revision 291488c8, encoder fp32, greedy, onnxruntime CPU, same feeding as kanaria_transcribe.py)', 'load_s': round(load, 2), 'items': {}}
for p in WAVS:
    a, sr = sf.read(p, dtype='float32'); assert sr == 16000 and a.ndim == 1
    t = time.time(); parts = [recognize(c) for c in chunks(a, sr)]
    res['items'][os.path.basename(p)] = {'text': ''.join(parts), 'sec': round(time.time() - t, 2), 'audio_s': round(len(a) / sr, 2)}
    print(os.path.basename(p), res['items'][os.path.basename(p)]['sec'], ''.join(parts)[:40], flush=True)
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
