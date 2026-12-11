#!/usr/bin/env python3
"""Transcribe with Qwen3-ASR-1.7B (qwen-asr 0.0.6, transformers backend, GPU, bf16). Language set to Japanese.
Qwen3-ASR-1.7B で起こす（qwen-asr 0.0.6 の transformers の側、bf16、言語は Japanese と指定）。

Usage / 使い方:
  python3 transcribe_qwen.py <out.json> <wav ...> [--model <name or folder>]
Model: Qwen/Qwen3-ASR-1.7B (revision 7278e1e7). This comparison: qwen-asr 0.0.6, transformers 4.57.6, torch 2.15.0.
Writes {"items": {<wav file name>: {"text", "sec", "audio_s"}}, "vram_peak_mib"}.
"""
import json, os, sys, time
import torch, soundfile as sf
from qwen_asr import Qwen3ASRModel

args = sys.argv[1:]
model = 'Qwen/Qwen3-ASR-1.7B'
if '--model' in args:
    i = args.index('--model'); model = args[i + 1]; del args[i:i + 2]
out, wavs = args[0], args[1:]
t0 = time.time()
m = Qwen3ASRModel.from_pretrained(model, dtype=torch.bfloat16, device_map='cuda:0', max_inference_batch_size=1, max_new_tokens=4096)
load = time.time() - t0
res = {'model': 'Qwen3-ASR-1.7B (qwen-asr 0.0.6, bf16)', 'load_s': round(load, 2), 'items': {}}
for p in wavs:
    a, sr = sf.read(p, dtype='float32'); t = time.time()
    r = m.transcribe(audio=(a, sr), language='Japanese')
    res['items'][os.path.basename(p)] = {'text': r[0].text, 'sec': round(time.time() - t, 2), 'audio_s': round(len(a) / sr, 2)}
    print(os.path.basename(p), res['items'][os.path.basename(p)]['sec'], r[0].text[:40], flush=True)
res['vram_peak_mib'] = round(torch.cuda.max_memory_allocated() / 2**20)
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
