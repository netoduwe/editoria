"""Efeitos básicos sintetizados, sem baixar nada: python -X utf8 sfx.py  ->  som/sfx/NOME.wav. Troque qualquer arquivo por um efeito melhor com o mesmo nome."""
import wave
from pathlib import Path
import numpy as np
SR = 48000; R = np.random.default_rng(4); T = lambda s: np.arange(int(s * SR)) / SR
def faixa(x, a, z, ord=2):                                               # passa-faixa por FFT
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; return np.fft.irfft(F / np.sqrt((1 + (a / f) ** (2 * ord)) * (1 + (f / z) ** (2 * ord))), len(x))
ruido = lambda s: R.standard_normal(int(s * SR))
def varre(s, f0, f1, pico, larg):                                        # vento: ruído cuja faixa sobe e desce
    x, t, y = ruido(s), T(s) / s, np.zeros(int(s * SR)); K = 14; k = np.clip(t / pico, 0, 1) - np.clip((t - pico) / (1 - pico), 0, 1) * .75
    for i in range(K): f = f0 * (f1 / f0) ** (i / (K - 1)); y += faixa(x, f * .7, f * 1.4) * np.exp(-((k - i / (K - 1)) / .17) ** 2)
    return y * np.exp(-((t - pico) / np.where(t < pico, larg, larg * 1.2)) ** 2)
def sala(x, s=.9, q=.25): h = ruido(s) * np.exp(-T(s) * 5 / s); h = faixa(h, 180, 5200); n = len(x) + len(h); m = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n); y = np.pad(x, (0, len(h))); return y + m / np.abs(m).max() * np.abs(x).max() * q
def grave(s, f0, f1, d): t = T(s); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 22)) / SR) * np.exp(-t * d)
def estalo(s, f, d): t = T(s); return faixa(ruido(s), f * .6, f * 1.6) * np.exp(-t * d)
def espalha(s, n, faz): y = np.zeros(int((s + .3) * SR)); [y.__setitem__(slice(i, i + len(e)), y[i:i + len(e)] + e) for i, e in ((int(R.random() * s * SR), faz()) for _ in range(n))]; return y
def fogo(s=4): y = faixa(ruido(s), 60, 420) * .5 * (1 + .35 * faixa(ruido(s), .5, 6) / .02); y = np.clip(y, -3, 3); c = espalha(s - .3, 70, lambda: estalo(.05, R.uniform(900, 5000), 150) * R.random() ** 2 * 9); return (y + c[:len(y)]) * np.minimum(1, np.minimum(T(s) / .3, (s - T(s)) / .5))
S = {
    "tick": estalo(.05, 3800, 160), "tictac": np.concatenate([np.pad(estalo(.05, f, 170), (0, int(.2 * SR))) for f in (3900, 3100) * 5]),
    "pop": grave(.16, 900, 260, 34), "whoosh": varre(.75, 220, 3200, .55, .2), "whip": varre(.38, 500, 6800, .6, .17), "sobe": varre(1.6, 200, 5200, .93, .42),
    "boom": sala(np.tanh(grave(1.5, 130, 38, 3.2) * 2.2) + estalo(1.5, 180, 14) * .5, 1.4, .3), "carimbo": sala(np.tanh(grave(.35, 210, 62, 16) * 2.5) + estalo(.35, 1300, 48) * 1.1, .35, .2),
    "papel": espalha(.32, 60, lambda: estalo(.05, R.uniform(2200, 7500), 90) * R.random()), "gaveta": faixa(ruido(.62), 160, 1500) * np.sin(np.pi * T(.62) / .62) ** .6 * (1 + .5 * np.sin(2 * np.pi * 31 * T(.62))),
    "luz": sala(estalo(.12, 2400, 70) + np.pad(estalo(.06, 900, 90), (int(.02 * SR), int(.04 * SR)))[:int(.12 * SR)], .8, .35), "graos": espalha(1.3, 150, lambda: estalo(.03, R.uniform(1400, 4200), 190) * R.random()), "fogo": fogo(), }
S["gaveta"] = np.concatenate([S["gaveta"], grave(.25, 160, 70, 18) * np.abs(S["gaveta"]).max() * 1.2])
Path("som/sfx").mkdir(parents=True, exist_ok=True)
for n, x in S.items():
    x = x / np.abs(x).max() * .9; f = min(300, len(x) // 4); x[-f:] *= np.linspace(1, 0, f)
    with wave.open(f"som/sfx/{n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
print("efeitos:", ", ".join(S))
