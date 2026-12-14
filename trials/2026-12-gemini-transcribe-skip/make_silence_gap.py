#!/usr/bin/env python3
"""Build the two short test files of the silence test (December 13, 2026) from the 26-minute Toshishun WAV. Standard library only.
26分の杜子春の WAV（make_audio.py が作る物）から、無音をはさむ試しの2つの音を作る（2026年12月13日の試し）。

Usage / 使い方:
  python3 make_audio.py <folder with the LibriVox MP3s> toshishun.wav
  python3 make_silence_gap.py toshishun.wav
Writes / 書く物:
  gap60.wav = A (899.5-918.0 s) + 60 s of digital silence + B (1099.5-1118.0 s)   97.0 s
  gap0.wav  = A + 0.5 s of digital silence + B                                     37.5 s
  gap10.wav, gap30.wav = A + 10 s / 30 s of digital silence + B                     47.0 s / 67.0 s
  gap60n.wav = A + 60 s of quiet white noise (RMS about -50 dBFS, fixed seed) + B   97.0 s
  gap60d60.wav, gap60d70.wav, gap60d90.wav = A + 60 s of quieter white noise
    (RMS about -60 / -70 / -90 dBFS, fixed seeds; added December 14) + B            97.0 s
A and B are two 18.5 s excerpts, both far from the passage skipped in the full file (375-456 s).
"""
import hashlib, random, sys, wave

A = (899.5, 918.0)
B = (1099.5, 1118.0)


def cut(frames, sr, width, start, end):
    return frames[int(start * sr) * width:int(end * sr) * width]


def main():
    src = sys.argv[1]
    with wave.open(src, 'rb') as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        frames = w.readframes(w.getnframes())
    width = ch * sw
    a, b = cut(frames, sr, width, *A), cut(frames, sr, width, *B)
    rnd = random.Random(1213); amp = 32768 * 10 ** (-50 / 20)
    noise = bytearray()
    for _ in range(60 * sr):
        v = int(max(-32768, min(32767, round(rnd.gauss(0, amp)))))
        noise += v.to_bytes(2, 'little', signed=True)
    mids = [('gap60.wav', bytes(int(60.0 * sr) * width)), ('gap0.wav', bytes(int(0.5 * sr) * width)),
            ('gap10.wav', bytes(10 * sr * width)), ('gap30.wav', bytes(30 * sr * width)), ('gap60n.wav', bytes(noise))]
    # December 14: the same white noise, quieter (one seed each). 12月14日：同じ作りの、もっと小さい雑音（種は1つずつ）。
    for name, db, seed in (('gap60d60.wav', -60, 1360), ('gap60d70.wav', -70, 1370), ('gap60d90.wav', -90, 1390)):
        r = random.Random(seed); level = 32768 * 10 ** (db / 20)
        quiet = bytearray()
        for _ in range(60 * sr):
            v = int(max(-32768, min(32767, round(r.gauss(0, level)))))
            quiet += v.to_bytes(2, 'little', signed=True)
        mids.append((name, bytes(quiet)))
    for name, mid in mids:
        data = a + mid + b
        with wave.open(name, 'wb') as w:
            w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(data)
        print(f'{name}: {len(data) // width / sr:.1f} s, PCM SHA-256 {hashlib.sha256(data).hexdigest()}')


if __name__ == '__main__':
    main()
