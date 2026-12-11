#!/usr/bin/env python3
"""Transcribe with Haas-ja-v1.0 (third-intelligence, NeMo, FastConformer + TDT with a Kimi Delta Attention prediction network). GPU.
Haas-ja-v1.0 で起こす（GPU、bfloat16。作り手の勧める transcribe_longform：30秒の目安で、前後2秒の内のいちばん静かな0.1秒で切り、64ずつまとめて起こす）。

Usage / 使い方:
  python3 transcribe_haas.py <model folder> <Haas-ASR source folder> <out.json> <wav ...>
  model folder: Haas-ja-v1.0.nemo from https://huggingface.co/third-intelligence/Haas-ja-v1.0 (revision 660728d3),
                unpacked with tar (model_config.yaml, model_weights.ckpt and the 3 tokenizer files).
  Haas-ASR source folder: https://github.com/third-intelligence/Haas-ASR (commit acc614f6); only src/haas_asr is imported.
Needs nemo_toolkit[asr] 2.7.3 and flash-linear-attention 0.5.2 (the version haas_asr checks for; with torch 2.14.0 and triton 3.8.0,
as in Haas-ASR's uv.lock), on Linux with CUDA. Triton builds a small C helper on first use, so it needs a C compiler (CC) and
the Python headers (Python.h). In this test: CC = a wrapper around `python -m ziglang cc` (ziglang 0.17.1 from PyPI), and
CPATH = the headers from Ubuntu's python3.12-dev (3.12.3), unpacked with dpkg -x.
The weights are read with torch.load(weights_only=True) and put into a model built from model_config.yaml, instead of
NeMo's restore_from, so no pickled code in the checkpoint is run.
重みは torch.load(weights_only=True) で読み、model_config.yaml から組んだモデルに入れる（.nemo の中の pickle のコードを走らせないため）。
"""
import glob, json, os, sys, time
import torch

MD, SRC, OUT, WAVS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
sys.path.insert(0, os.path.join(SRC, 'src'))
import haas_asr  # noqa: E402  (lets NeMo build haas_asr.prednet.KDATransducerDecoder)
from omegaconf import OmegaConf, open_dict  # noqa: E402
from nemo.collections.asr.models import EncDecRNNTBPEModel  # noqa: E402

t0 = time.time()
cfg = OmegaConf.load(os.path.join(MD, 'model_config.yaml'))
with open_dict(cfg):
    for key, pattern in (('model_path', '*_tokenizer.model'), ('vocab_path', '*_vocab.txt'), ('spe_tokenizer_vocab', '*_tokenizer.vocab')):
        cfg.tokenizer[key] = glob.glob(os.path.join(MD, pattern))[0]
    for key in ('train_ds', 'validation_ds', 'test_ds'):
        cfg.pop(key, None)
model = EncDecRNNTBPEModel(cfg=cfg)
state = torch.load(os.path.join(MD, 'model_weights.ckpt'), map_location='cpu', weights_only=True)
missing, unexpected = model.load_state_dict(state, strict=False)
if missing or unexpected:
    sys.exit(f'weights do not fit: missing {missing[:5]}, unexpected {unexpected[:5]}')
model = model.to('cuda').to(dtype=torch.bfloat16).eval()
load = time.time() - t0

res = {'model': 'Haas-ja-v1.0 (revision 660728d3, bf16, haas_asr.transcribe_longform defaults: 30 s chunks, batch 64)', 'load_s': round(load, 2), 'items': {}}
for p in WAVS:
    a = haas_asr.load_audio(p)
    torch.cuda.synchronize(); t = time.time()
    with torch.inference_mode():
        text = haas_asr.transcribe_longform(model, a, batch_size=64)
    torch.cuda.synchronize()
    res['items'][os.path.basename(p)] = {'text': text, 'sec': round(time.time() - t, 2), 'audio_s': round(len(a) / 16000, 2)}
    print(os.path.basename(p), res['items'][os.path.basename(p)]['sec'], text[:40], flush=True)
res['vram_peak_mib'] = round(torch.cuda.max_memory_allocated() / 2**20)
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
