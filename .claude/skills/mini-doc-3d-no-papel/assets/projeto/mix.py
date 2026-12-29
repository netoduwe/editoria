"""Mixagem. python -X utf8 mix.py plano.json SAIDA.wav
plano: {"dur":s,"voz":wav,"musica":wav ou "" (sem música),"entrada":s da musica no tempo 0,"fundo":dB da musica sob a fala (relativo a voz),"sobe":dB a mais nas pausas,"alvo":LUFS,
"sfx":[[t,"nome",dB,"pico"|"ini",dur_opcional],...]}  pico = o ponto mais forte do efeito cai em t"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
SR = 48000
def ler(f, ch=2): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
def env(x, ms):
    n = int(SR * ms / 1000); c = np.cumsum(np.insert((x ** 2).mean(1), 0, 0)); i = np.arange(len(x)); a, b = np.maximum(0, i - n // 2), np.minimum(len(x), i + n // 2)
    return np.sqrt((c[b] - c[a]) / (b - a)) + 1e-9
G = lambda d: 10 ** (d / 20)
P = json.loads(Path(sys.argv[1]).read_text(encoding="utf8")); base = Path(sys.argv[1]).resolve().parent; N = round(P["dur"] * SR)
def cabe(x): return np.vstack([x[:N], np.zeros((max(0, N - len(x)), 2))])
voz = cabe(ler(base / P["voz"])); ev = env(voz, 60); fala = np.sqrt((voz[ev > .02] ** 2).mean())
mus = cabe(ler(base / P["musica"])[round(P["entrada"] * SR):]) if P["musica"] else np.zeros((N, 2)); em = env(mus, 2500); med = np.sqrt((mus ** 2).mean())
mus *= ((med / np.maximum(em, med * .12)) ** .6)[:, None]                      # aproxima os trechos fracos dos fortes sem matar a dinamica
mus *= fala / (np.sqrt((mus ** 2).mean()) + 1e-9) * G(P["fundo"])
t = (env(voz, 350) < .012).astype(float); t = env(np.sqrt(t)[:, None], 300) ** 2   # pausas, suavizadas
mus *= G(P["sobe"] * t)[:, None]; f = int(SR * .5); mus[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
fx, cache = np.zeros((N, 2)), {}
for e in P["sfx"]:
    ts, nome, g, modo = e[:4]
    if nome not in cache:
        x = ler(base / "som/sfx" / f"{nome}.wav"); q = env(x, 20); a = np.argmax(q > q.max() * .03); cache[nome] = (x[a:] / np.abs(x).max(), int(np.argmax(q[a:])))
    x, pico = cache[nome]
    if len(e) > 4: x = x[:round(e[4] * SR)].copy(); m = min(len(x), int(SR * .12)); x[-m:] *= np.linspace(1, 0, m)[:, None]
    i = round(ts * SR) - (pico if modo == "pico" else 0); a, b = max(0, i), min(N, i + len(x))
    if b > a: fx[a:b] += x[a - i:b - i] * G(g)
tudo = voz + mus + fx * fala / .1; tmp = Path(sys.argv[2]).with_suffix(".tmp.wav")
def wav(x, f, filtro="anull"): return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", filtro, "-ar", str(SR), "-c:a", "pcm_s24le", str(f)], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stderr.decode(errors="ignore")
def lufs(x): s = wav(x, tmp, "ebur128"); return float(s.rsplit("I:", 1)[1].split("LUFS")[0])
ganho = 0.
for _ in range(9):                                                             # limitador muda a loudness: corrige ate bater no alvo
    F = f"volume={ganho:.2f}dB,acompressor=threshold=-14dB:ratio=2.5:attack=8:release=120:makeup=1,alimiter=limit=0.84:attack=3:release=60:level=false:latency=1"
    wav(tudo, sys.argv[2], F); y = ler(sys.argv[2]); d = P["alvo"] - lufs(y); ganho += d
    if abs(d) < .15: break
tmp.unlink(missing_ok=True); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); s = ev > .02
print(f"LUFS {P['alvo'] - d:.1f} | voz sobre musica na fala {db(voz[s]) - db(mus[s]):.1f} dB | voz sobre efeitos {db(voz[s]) - db(fx[s] * fala / .1):.1f} dB | pico {20*np.log10(np.abs(y).max()):.1f} dBFS")
