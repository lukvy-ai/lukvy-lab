#!/usr/bin/env python3
"""Build the two short test files of the silence test (December 13, 2026) from the 26-minute Toshishun WAV. Standard library only.
26分の杜子春の WAV（make_audio.py が作る物）から、無音をはさむ試しの2つの音を作る（2026年12月13日の試し）。

Usage / 使い方:
  python3 make_audio.py <folder with the LibriVox MP3s> toshishun.wav
  python3 make_silence_gap.py toshishun.wav
Writes / 書く物:
  gap60.wav = A (899.5-918.0 s) + 60 s of digital silence + B (1099.5-1118.0 s)   97.0 s
  gap0.wav  = A + 0.5 s of digital silence + B                                     37.5 s
A and B are two 18.5 s excerpts, both far from the passage skipped in the full file (375-456 s).
"""
import hashlib, sys, wave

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
    for name, gap in (('gap60.wav', 60.0), ('gap0.wav', 0.5)):
        data = a + bytes(int(gap * sr) * width) + b
        with wave.open(name, 'wb') as w:
            w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(data)
        print(f'{name}: {len(data) // width / sr:.1f} s, PCM SHA-256 {hashlib.sha256(data).hexdigest()}')


if __name__ == '__main__':
    main()
