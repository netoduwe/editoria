"""Trilha propria e efeitos discretos, sintetizados aqui. Nada de audio de terceiros."""
import re, subprocess, wave
from pathlib import Path
import numpy as np
from tempo import SR, le_audio

RNG = np.random.default_rng(11)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
eixo = lambda s: np.arange(int(s * SR)) / SR


def filtro(x, grave=None, agudo=None):
    """Passa-faixa suave no dominio da frequencia."""
    X, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    if grave: X *= 1 / np.sqrt(1 + (grave / np.maximum(f, 1)) ** 4)
    if agudo: X *= 1 / np.sqrt(1 + (f / agudo) ** 4)
    return np.fft.irfft(X, len(x))


def env(t, a, d): return np.minimum(1, t / a) * np.exp(-t / d)


def marimba(m, s=1.1):
    t, f = eixo(s), hz(m)
    return np.sin(2 * np.pi * f * t) * env(t, .003, .3) + .22 * np.sin(2 * np.pi * f * 3.93 * t) * env(t, .002, .06) + .06 * np.sin(2 * np.pi * f * 9.2 * t) * env(t, .001, .025)


def corda(m, s=1.6):
    t, f = eixo(s), hz(m)
    return sum(np.sin(2 * np.pi * f * k * t * (1 + .0002 * k * k) + k) * np.exp(-t * (2.1 + k * 1.25)) / k ** 1.45 for k in range(1, 10)) * np.minimum(1, t / .004)


def baixo(m, s=.7):
    t, f = eixo(s), hz(m)
    return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t)) * env(t, .008, .32)


def almofada(ms, s):
    t = eixo(s)
    e = np.minimum(1, t / .5) * np.minimum(1, (s - t) / .6)
    return sum(np.sin(2 * np.pi * hz(m) * (1 + d) * t + d * 900) for m in ms for d in (-.0014, .0012)) * e / len(ms) / 2


def bumbo():
    t = eixo(.28)
    return np.sin(2 * np.pi * (52 * t + 34 * .035 * (1 - np.exp(-t / .035)))) * env(t, .002, .085)


def chocalho(g=1):
    t = eixo(.09)
    return filtro(RNG.standard_normal(len(t)), 6000, 12500) * np.minimum(1, t / .012) * np.exp(-t / .02) * g


def estalo():
    t = eixo(.16)
    return filtro(RNG.standard_normal(len(t)), 900, 3600) * (env(t, .001, .03) + .5 * env(np.maximum(0, t - .012), .001, .02))


def soma(y, x, em, g=1.):
    i = int(em * SR)
    if i < 0: x, i = x[-i:], 0
    n = min(len(x), len(y) - i)
    if n > 0: y[i:i + n] += x[:n] * g


def sala(x, s=1.1, mistura=.16):
    t = eixo(s)
    n = 2 ** int(np.ceil(np.log2(len(x) + len(t))))
    lados = []
    for _ in range(2):
        r = filtro(RNG.standard_normal(len(t)), 250, 5200) * np.exp(-t / .26)
        r /= np.sqrt((r ** 2).sum())
        lados.append(np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(r, n), n)[:len(x)])
    return np.stack([x + mistura * l for l in lados], 1)


TENSO = [([57, 60, 64], 45), ([53, 57, 60], 41), ([50, 53, 57], 38), ([52, 56, 59], 40)]
ABERTO = [([60, 64, 67], 48), ([55, 59, 62], 43), ([57, 60, 64], 45), ([53, 57, 60], 41)]
FRASE = [(0, 76), (1.5, 79), (2, 76), (3, 74), (4, 74), (5.5, 71), (6, 74), (8, 72), (9.5, 76), (10, 79), (11, 81), (12, 79), (13.5, 77), (14, 76), (15, 74)]


def trilha(dur, virada, bpm=104, calmo=()):
    """Duas partes: poucas notas em tom menor ate a virada; dali em diante, claro e com balanco."""
    b = 60 / bpm
    comp = 4 * b
    seco, grave = np.zeros(int(dur * SR) + SR), np.zeros(int(dur * SR) + SR)
    k = -int(np.ceil(virada / comp))
    while virada + k * comp < dur:
        em = virada + k * comp
        fim = em + comp > dur - .2
        if k < 0:
            ac, bx = TENSO[k % 4]
            for i, p in enumerate([0, 2, 1, 2, 0, 2, 1, 2]):
                soma(seco, corda(ac[p] + 12, 1.2), em + i * b / 2, .13 if i % 2 else .19)
            soma(grave, baixo(bx, 1), em, .36); soma(grave, baixo(bx, .6), em + 2.5 * b, .22)
            soma(seco, almofada(ac, comp + .5), em, .10)
        else:
            ac, bx = ABERTO[k % 4]
            leve = any(a - .1 <= em + comp / 2 < z for a, z in calmo)
            if fim:
                for i, m in enumerate([48, 60, 64, 67, 72]): soma(seco, corda(m, 2.4), em + i * .03, .26)
                break
            for i in range(8):
                g = (.2 if i % 2 == 0 else .13) * (.6 if leve else 1)
                for j, m in enumerate(ac): soma(seco, corda(m + 12, .5 if i % 2 else .9), em + i * b / 2 + j * .011 + (.02 if i % 2 else 0), g * .55)
            soma(grave, baixo(bx), em, .4); soma(grave, baixo(bx + 7), em + 1.5 * b, .22); soma(grave, baixo(bx), em + 2 * b, .34); soma(grave, baixo(bx + 12, .4), em + 3.5 * b, .16)
            soma(seco, almofada(ac, comp + .5), em, .09)
            if not leve:
                for q in (0, 2): soma(grave, bumbo(), em + q * b, .42)
                for q in (1, 3): soma(seco, estalo(), em + q * b, .10)
                for i in range(8): soma(seco, chocalho(), em + i * b / 2 + (.02 if i % 2 else 0), .075 if i % 2 else .045)
                if k >= 2:
                    for q, m in FRASE:
                        if int(q // 4) == k % 4: soma(seco, marimba(m), em + (q % 4) * b, .2)
        k += 1
    m = sala(seco) + grave[:, None]
    return m[:int(dur * SR)]


def arpejo(notas, passo, s=1.2):
    y = np.zeros(int(s * SR))
    for i, m in enumerate(notas): soma(y, marimba(m, .9), i * passo)
    return y


def _efeito(nome):
    r = lambda s: RNG.standard_normal(int(s * SR))
    if nome == "pop":
        t = eixo(.16); return np.sin(2 * np.pi * (330 * t + 260 * t * t * 6)) * env(t, .004, .035)
    if nome == "plim": return arpejo([84, 88], .07)
    if nome == "certo": return arpejo([79], 0)
    if nome == "toque":
        t = eixo(.07); return np.sin(2 * np.pi * 620 * t) * env(t, .002, .012) + filtro(r(.07), 1500, 5000) * env(t, .001, .006) * .3
    if nome == "travou":  # mola que prende, sem susto
        t = eixo(.6); return (np.sin(2 * np.pi * 118 * t + 5 * np.sin(2 * np.pi * 27 * t) * np.exp(-t / .16)) * env(t, .004, .13) + .35 * np.sin(2 * np.pi * 74 * t) * env(t, .003, .16))
    if nome == "pano":
        t = eixo(.6); return filtro(r(.6), 350, 1700) * np.sin(np.pi * t / .6) ** 2
    if nome == "passo":
        t = eixo(.12); return filtro(r(.12), 90, 420) * env(t, .003, .025)
    if nome == "peso":
        t = eixo(.3); return np.sin(2 * np.pi * 88 * t) * env(t, .003, .07) + filtro(r(.3), 100, 500) * env(t, .003, .05) * .5
    if nome == "brilho": return arpejo([79, 83, 86, 91], .06)
    if nome == "ar":
        t = eixo(.45); return filtro(r(.45), 500, 2600) * np.sin(np.pi * np.minimum(1, t / .45)) ** 3
    raise SystemExit(f'Efeito "{nome}" nao existe. Use: pop, plim, certo, toque, travou, pano, passo, peso, brilho, ar.')


GANHO = dict(pop=.10, plim=.10, certo=.11, toque=.09, travou=.17, pano=.05, passo=.12, peso=.15, brilho=.07, ar=.03)


def rms(x): return float(np.sqrt((x ** 2).mean()) + 1e-9)


def grava(arq, x):
    with wave.open(str(arq), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def volume(arq):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf8", errors="ignore").stderr
    fim = r[r.rfind("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", fim)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", fim)[1])


def monta(pasta, proj, linha, sons):
    pasta, trab, dur = Path(pasta), Path(pasta) / "trabalho", linha["dur"]
    cfg = proj.get("trilha", {})
    n = int(dur * SR)
    voz = np.load(trab / "voz.npy")[:n].astype(np.float64)
    voz = filtro(np.pad(voz, (0, n - len(voz))), 75)
    voz *= .11 / rms(voz[np.abs(voz) > .02])
    dep = next((c for c in linha["cenas"] if c.get("tipo") == "depoimentos"), None)
    for d in dep["trechos"] if dep else []:
        x = filtro(le_audio(pasta / d["arquivo"], SR, d["ini"], d["fim"]).astype(np.float64), 90)
        x *= .11 / rms(x[np.abs(x) > max(.004, np.abs(x).max() * .12)])
        f = np.linspace(0, 1, int(.02 * SR)); x[:len(f)] *= f; x[-len(f):] *= f[::-1]
        soma(voz, np.tanh(x * 1.1) / 1.1, d["de"])
    vir = next((c["de"] for c in linha["cenas"] if c["id"] == cfg.get("virada")), dur * .4)
    if cfg.get("arquivo"):
        x = le_audio(pasta / cfg["arquivo"]).astype(np.float64)
        x = np.tile(x, int(np.ceil(n / len(x))))[:n]
        mus = np.stack([x, x], 1)
    else:
        mus = trilha(dur, vir, cfg.get("bpm", 104), [(dep["de"], dep["ate"])] if dep else [])
    mus *= .045 / rms(mus) * cfg.get("volume", 1)
    j = int(.02 * SR)  # a musica abaixa enquanto alguem fala, sem bombear
    e = np.repeat(np.sqrt(np.convolve(voz ** 2, np.ones(j) / j, "same")[::j]), j)[:n]
    e = np.pad(e, (0, n - len(e)), "edge")
    alvo = np.where(e > .02, .55, 1.)[::480]
    g, v = np.empty(len(alvo)), 1.
    for i, a in enumerate(alvo):
        v += (a - v) * (.12 if a < v else .018); g[i] = v
    mus *= np.interp(np.arange(n), np.arange(len(g)) * 480, g)[:, None]
    fx = np.zeros(n)
    for s in [*sons, *({"t": p["em"] - .3, "som": "pano", "g": 1} for p in linha["passagens"])]:
        x = _efeito(s["som"]); soma(fx, x / np.abs(x).max(), max(0, s["t"]), GANHO[s["som"]] * s["g"] * cfg.get("efeitos", 1))
    tudo = mus + voz[:, None] + sala(fx, .7, .2)
    f = int(.7 * SR); tudo[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    bruto, fim = trab / "mix-bruto.wav", trab / "mix.wav"
    grava(bruto, tudo / max(1, np.abs(tudo).max() / .95))
    lufs, _ = volume(bruto)
    for _ in range(2):
        ganho = -16 - lufs if _ == 0 else ganho + (-16 - volume(fim)[0])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", f"acompressor=threshold=-20dB:ratio=2:attack=12:release=180,volume={ganho:.2f}dB,alimiter=limit=0.75:level=disabled", "-ar", str(SR), str(fim)], check=True)
    return fim, volume(fim)
