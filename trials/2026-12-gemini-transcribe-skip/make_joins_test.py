"""Make the two test WAVs for the joins test from the 39-minute Good-bye WAV (16 kHz mono 16-bit).
goodbye.wav から、つなぎ目の試しの音を2つ作る。
(A) joins_noise.wav：2秒近く0が続く所（つなぎ目）を全部、約 -50dBFS の白い雑音に替える（gap60n と同じ作り、種 1213）。
(B) control.wav：つなぎ目はそのまま。話の途中の 22分30秒〜22分32秒 に、同じ雑音を足す（つなぎ目から離れた所）。
使い方：python make_joins_test.py goodbye.wav 出す場所
"""
import hashlib, random, sys, wave
import numpy as np
src, out = sys.argv[1], sys.argv[2]
w = wave.open(src); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
assert ch == 1 and sw == 2, (ch, sw)
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()
rnd = random.Random(1213); amp = 32768 * 10 ** (-50 / 20)
def noise(n):
    return np.array([int(max(-32768, min(32767, round(rnd.gauss(0, amp))))) for _ in range(n)], dtype=np.int32)
z = (x == 0).astype(np.int8)
d = np.diff(np.concatenate([[0], z, [0]]))
s = np.where(d == 1)[0]; e = np.where(d == -1)[0]
joins = [(a, b) for a, b in zip(s, e) if (b - a) >= int(1.9 * sr)]
a_ = x.astype(np.int32).copy()
for a, b in joins:
    a_[a:b] = noise(b - a)
b_ = x.astype(np.int32).copy()
c0, c1 = int((22 * 60 + 30.0) * sr), int((22 * 60 + 32.0) * sr)
b_[c0:c1] = np.clip(b_[c0:c1] + noise(c1 - c0), -32768, 32767)
for name, arr in (('joins_noise.wav', a_), ('control.wav', b_)):
    data = arr.astype(np.int16).tobytes()
    with wave.open(f'{out}/{name}', 'wb') as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(data)
    print(f'{name}: {len(arr) / sr:.1f} s, PCM SHA-256 {hashlib.sha256(data).hexdigest()}')
print('joins replaced:', len(joins), ' '.join(f'{a / sr:.2f}-{b / sr:.2f}' for a, b in joins))
