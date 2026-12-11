#!/usr/bin/env python3
"""Rebuild the 26-minute "Toshishun" WAV used in this test from the LibriVox MP3 files.
LibriVox の「杜子春」の mp3（64kb 版、6節）から、この試しで Gemini に渡した26分の1本の WAV を作り直す。

Usage / 使い方:
  python3 make_audio.py <folder with toshisyun_0N_akutagawa_64kb.mp3> toshishun.wav
The MP3 files are at https://archive.org/details/toshisyun_um_librivox (toshisyun_01_akutagawa_64kb.mp3 ... _06_).
Needs ffmpeg on PATH. Steps: each MP3 -> 16 kHz mono 16-bit PCM (ffmpeg) -> cut away the LibriVox intro/outro at the
times below -> append 2 s of silence after each section -> join into one WAV (written with Python's wave module).
各節を 16kHz モノラルにし、下の秒で LibriVox の決まり文句（頭の「LibriVox.org のために録音されました」と節の題、終わりの
「…終わり。この録音はパブリックドメインです。」）を切り、節ごとに2秒の無音を後ろに足して、1本につなぐ。
Prints the SHA-256 of the PCM samples (the WAV data chunk), which does not depend on the WAV header.
"""
import hashlib, subprocess, sys, wave

SR = 16000
# section -> (start s, end s) kept. 切り目（秒）。頭は章の数字の手前、終わりは決まり文句の手前。
CUTS = [('toshisyun_01_akutagawa', 17.4, 183.7), ('toshisyun_02_akutagawa', 4.3, 249.0), ('toshisyun_03_akutagawa', 4.3, 266.9),
        ('toshisyun_04_akutagawa', 4.3, 408.2), ('toshisyun_05_akutagawa', 4.3, 365.8), ('toshisyun_06_akutagawa', 4.1, 119.5)]


def pcm(path):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-acodec', 'pcm_s16le', '-'],
                          capture_output=True, check=True).stdout


def main():
    src, out = sys.argv[1], sys.argv[2]
    data = bytearray()
    for name, a, b in CUTS:
        p = pcm(f'{src}/{name}_64kb.mp3')
        data += p[round(a * SR) * 2:round(b * SR) * 2] + bytes(2 * SR * 2)
    with wave.open(out, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(data))
    print(f'{out}: {len(data) // 2 / SR:.1f} s, PCM SHA-256 {hashlib.sha256(data).hexdigest()}')


if __name__ == '__main__':
    main()
