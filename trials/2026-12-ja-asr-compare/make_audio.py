#!/usr/bin/env python3
"""Rebuild the audio used in this comparison from the LibriVox MP3 files (64kb versions).
LibriVox の mp3 から、この比べで使った音を作り直す。

Usage / 使い方:
  python3 make_audio.py <folder with the 14 MP3 files> <output folder>
MP3 files (all public domain recordings on LibriVox / archive.org):
  https://archive.org/details/gongitsune_um_librivox   gongitsune_01_niimi_64kb.mp3 ... _06_
  https://archive.org/details/toshisyun_um_librivox    toshisyun_01_akutagawa_64kb.mp3 ... _06_
  https://archive.org/details/yonen_dowa1_um_librivox  yonendowa1_02_kinomatsuri_niimi_64kb.mp3, yonendowa1_03_akairosoku_niimi_64kb.mp3
Needs ffmpeg on PATH. Writes:
  <out>/sections/<section>.wav  each section, 16 kHz mono 16-bit, with the LibriVox intro/outro cut away
                                (given to the local tools, one file at a time)
  <out>/joined/<work>.wav       the sections of one work joined, 2 s of silence after each section
                                (given to Gemini Transcribe 1, one file per work)
各節を 16kHz モノラルにし、下の秒で LibriVox の決まり文句（頭の「LibriVox.org のために録音されました」と節の題、
終わりの「…終わり。この録音はパブリックドメインです。」）を切る。手元の道具には節ごとに、Gemini には作品ごとの1本で渡した。
Prints the SHA-256 of the PCM samples of each file (the WAV data chunk; it does not depend on the WAV header).
"""
import hashlib, os, subprocess, sys, wave

SR = 16000
# section -> (start s, end s) kept. 切り目（秒）。頭は章の数字の手前（幼年童話は題の後ろ）、終わりは決まり文句の手前。
CUTS = {
    'gongitsune': [('gongitsune_01_niimi', 21.2, 306.4), ('gongitsune_02_niimi', 4.8, 168.2), ('gongitsune_03_niimi', 4.3, 147.3),
                   ('gongitsune_04_niimi', 4.3, 111.5), ('gongitsune_05_niimi', 4.7, 72.1), ('gongitsune_06_niimi', 4.6, 80.5)],
    'toshisyun': [('toshisyun_01_akutagawa', 17.4, 183.7), ('toshisyun_02_akutagawa', 4.3, 249.0), ('toshisyun_03_akutagawa', 4.3, 266.9),
                  ('toshisyun_04_akutagawa', 4.3, 408.2), ('toshisyun_05_akutagawa', 4.3, 365.8), ('toshisyun_06_akutagawa', 4.1, 119.5)],
    'yonendowa1': [('yonendowa1_02_kinomatsuri_niimi', 6.4, 217.9), ('yonendowa1_03_akairosoku_niimi', 6.3, 202.1)],
}


def pcm(path):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-acodec', 'pcm_s16le', '-'],
                          capture_output=True, check=True).stdout


def save(path, data):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(data))
    print(f'{os.path.basename(path)}: {len(data) // 2 / SR:.1f} s, PCM SHA-256 {hashlib.sha256(data).hexdigest()}')


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(f'{out}/sections', exist_ok=True); os.makedirs(f'{out}/joined', exist_ok=True)
    for work, cuts in CUTS.items():
        joined = bytearray()
        for name, a, b in cuts:
            p = pcm(f'{src}/{name}_64kb.mp3')[round(a * SR) * 2:round(b * SR) * 2]
            save(f'{out}/sections/{name}.wav', p)
            joined += p + bytes(2 * SR * 2)
        save(f'{out}/joined/{work}.wav', joined)


if __name__ == '__main__':
    main()
