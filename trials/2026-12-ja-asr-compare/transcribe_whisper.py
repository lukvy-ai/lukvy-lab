#!/usr/bin/env python3
"""Transcribe with faster-whisper: Whisper large-v3 or kotoba-whisper v2.0 (GPU).
faster-whisper で起こす（Whisper large-v3 と kotoba-whisper v2.0）。

Usage / 使い方:
  python3 transcribe_whisper.py <large-v3|kotoba> <out.json> <wav ...> [--model <name or folder>]
Models (this comparison: faster-whisper 1.2.1, ctranslate2 4.9.0, CUDA, float16):
  large-v3: Systran/faster-whisper-large-v3 (revision edaa852e), the settings faster-whisper uses by default (beam 5,
            the previous text is used as context), language ja.
  kotoba:   kotoba-tech/kotoba-whisper-v2.0-faster (revision f44edd35), the settings in its model card
            (chunk_length 15, condition_on_previous_text False), language ja.
Writes {"items": {<wav file name>: {"text", "sec", "audio_s"}}}. One wav at a time; no text or word list is given.
"""
import json, os, sys, time, wave
import numpy as np
from faster_whisper import WhisperModel

args = sys.argv[1:]
model = None
if '--model' in args:
    i = args.index('--model'); model = args[i + 1]; del args[i:i + 2]
name, out, wavs = args[0], args[1], args[2:]
model = model or {'large-v3': 'large-v3', 'kotoba': 'kotoba-tech/kotoba-whisper-v2.0-faster'}[name]
kw = dict(language='ja', beam_size=5) if name == 'large-v3' else dict(language='ja', chunk_length=15, condition_on_previous_text=False)
t0 = time.time(); m = WhisperModel(model, device='cuda', compute_type='float16'); load = time.time() - t0
res = {'model': name, 'load_s': round(load, 2), 'kwargs': kw, 'items': {}}
for p in wavs:
    w = wave.open(p); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    t = time.time(); segs, _ = m.transcribe(a, **kw); text = ''.join(s.text for s in segs)
    res['items'][os.path.basename(p)] = {'text': text, 'sec': round(time.time() - t, 2), 'audio_s': round(len(a) / sr, 2)}
    print(os.path.basename(p), res['items'][os.path.basename(p)]['sec'], text[:40], flush=True)
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
