"""Trilha + SFX sintetizados a partir dos cue() da timeline.
Uso (dentro de templates/motion-3d/):  python audio.py <projeto>
Lê <projeto>/out/cues.json (cues, duration, music) e grava em <projeto>/out/:
  trilha.wav (música + SFX), musica.wav, sfx.wav (só SFX, MESMO ganho da mix).
music = {bpm, off (1ª batida), bar0 (1º compasso), intro_end, build, drop, outro, prog ('Dm'|'Am'|'Fm')}
Perfil de SFX: graves e curtos (thud em vez de estalo, cliques com passa-baixa), ~12 dB abaixo da música."""
import json, sys, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

proj = sys.argv[1]
SR = 48000
meta = json.load(open(f'{proj}/out/cues.json'))
M = meta.get('music') or {}
DUR = meta['duration'] + 0.8
N = int(SR * DUR); T = np.arange(N) / SR
BPM = M.get('bpm', 110); B = 60 / BPM
OFF = M.get('off', 0.0); BAR0 = M.get('bar0', OFF)
INTRO_END = M.get('intro_end', 2 * B); BUILD = M.get('build', DUR); DROP = M.get('drop', DUR); OUTRO = M.get('outro', DUR)
rng = np.random.default_rng(7)
n2f = lambda m: 440 * 2 ** ((m - 69) / 12)
PROGS = {
    'Dm': [(38, [62, 65, 69]), (34, [58, 62, 65]), (41, [60, 65, 69]), (36, [60, 64, 67])],   # Dm Bb F C
    'Am': [(33, [57, 60, 64]), (29, [57, 60, 65]), (36, [55, 60, 64]), (31, [55, 59, 62])],   # Am F C G
    'Fm': [(29, [56, 60, 65]), (37, [56, 61, 65]), (32, [56, 60, 63]), (36, [55, 60, 63])],   # Fm Db Ab C
}
PROG = PROGS[M.get('prog', 'Dm')]

def bus(): return np.zeros((N, 2))
def put(dst, sig, at, g=1.0, pan=0.0):
    sig = np.atleast_2d(sig.T).T if sig.ndim == 1 else sig
    if sig.shape[1] == 1: sig = np.repeat(sig, 2, 1) * [[1 - pan * .5, 1 + pan * .5]]
    i = int(round(at * SR)); j0 = max(0, -i); i = max(i, 0); n = min(len(sig) - j0, N - i)
    if n > 0: dst[i:i + n] += sig[j0:j0 + n] * g
def filt(x, kind, f, order=2):
    sos = butter(order, f, kind, fs=SR, output='sos'); return sosfilt(sos, x, axis=0)
def env(n, a, d, s=0.0):
    k = np.arange(n) / SR; return np.minimum(1, k / max(a, 1e-4)) * (s + (1 - s) * np.exp(-k / d))
def osc(f, d, kind='saw', ph=0.0):
    k = np.arange(int(d * SR)) / SR; p = (f * k + ph) % 1
    return {'saw': 2 * p - 1, 'sin': np.sin(2 * np.pi * p), 'sq': np.sign(np.sin(2 * np.pi * p)), 'tri': 2 * np.abs(2 * p - 1) - 1}[kind]
def noise(d): return rng.standard_normal(int(d * SR))
def reverb(x, dur=1.8, tone=5000, seed=1):
    r = np.random.default_rng(seed); n = int(dur * SR); k = np.arange(n) / SR
    ir = np.stack([r.standard_normal(n), r.standard_normal(n)], 1) * np.exp(-k / (dur / 6.9))[:, None]
    ir = filt(ir, 'low', tone); ir[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))[:, None]
    ir /= np.sqrt((ir ** 2).sum(0)); return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in range(2)], 1)

# ---------------- música ----------------
beats = [OFF + k * B for k in range(int((DUR - OFF) / B) + 2)]
bar_of = lambda t: int(np.floor((t - BAR0) / (4 * B)))
chord = lambda t: PROG[bar_of(t) % 4]
main = lambda t: INTRO_END <= t < BUILD or DROP <= t < OUTRO
kicks = [b for b in beats if main(b)]
sc = np.ones(N)
for b in kicks:
    i = int(b * SR); n = min(int(.45 * SR), N - i); k = np.arange(n) / SR
    sc[i:i + n] = np.minimum(sc[i:i + n], 1 - .7 * np.exp(-k / .11))
sc2 = sc[:, None]
drums, bass, pad, pluck, sends = bus(), bus(), bus(), bus(), bus()

def kick():
    d = .42; k = np.arange(int(d * SR)) / SR; f = 46 + 110 * np.exp(-k * 32)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 7.5) + filt(noise(d), 'low', 2500) * np.exp(-k * 160) * .2
for b in kicks: put(drums, kick(), b, .85)
def clap():
    out = np.zeros(int(.4 * SR))
    for j, dt in enumerate((0, .011, .022)):
        s = filt(noise(.4), 'band', [800, 2200]) * env(int(.4 * SR), .001, .05 if j == 2 else .012); i = int(dt * SR); out[i:] += s[:len(out) - i]
    return out
def hat(d=.045, dec=.012): return filt(filt(noise(d), 'high', 6000), 'low', 9000) * env(int(d * SR), .0005, dec)
for k, b in enumerate(beats):
    if main(b):
        if k % 2 == 1: put(drums, clap(), b, .26); put(sends, clap(), b, .18)
        put(drums, hat(), b + B / 2, .12, .25)
    elif b < INTRO_END and b >= 0:
        put(drums, hat(), b + B / 2, .06, .25)
if BUILD < DROP:                                    # rufar acelerando + silêncio antes do drop
    t = BUILD + (DROP - BUILD) * .35; step = B / 2
    while t < DROP - .14:
        g = .06 + .2 * (t - BUILD) / (DROP - BUILD); put(drums, clap(), t, g); put(sends, clap(), t, g * .5); t += step
        if t > BUILD + (DROP - BUILD) * .65: step = B / 4
for k in range(int((DUR - OFF) / (B / 2))):
    at = OFF + k * B / 2
    if not main(at) or k % 4 == 0: continue
    root = chord(at)[0]; d = B / 2 * .92
    s = osc(n2f(root), d, 'sin') + .25 * osc(n2f(root) * 2, d, 'tri'); s *= env(len(s), .004, .2, .55); s[-int(.01 * SR):] *= np.linspace(1, 0, int(.01 * SR))
    put(bass, s, at, .5)
def padchord(notes, d, bright):
    L = sum(osc(n2f(m) * (1 + dt), d, 'saw', ph=hash((m, dt)) % 97 / 97) for m in notes for dt in (-.006, -.002, .003)) / 9
    R = sum(osc(n2f(m) * (1 + dt), d, 'saw', ph=hash((dt, m)) % 89 / 89) for m in notes for dt in (-.004, .002, .007)) / 9
    s = filt(np.stack([L, R], 1), 'low', bright); e = env(len(s), .35, 9, .85); e[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))
    return s * e[:, None]
for n in range(-1, int((DUR - BAR0) / (4 * B)) + 1):
    at = BAR0 + n * 4 * B; tt = max(at, 0)
    if at >= OUTRO + .01: break
    _, notes = chord(tt)
    bright = 900 if at < INTRO_END else (1500 if at < BUILD else (2800 if at < DROP else 2200))
    put(pad, padchord(notes + [notes[0] - 12], min(4 * B + .35, OUTRO - max(at, 0) + .3), bright), max(at, 0), .5)
_, last = PROG[0]
put(pad, padchord([last[0] - 12] + last, DUR - OUTRO, 1700), OUTRO, .58)
for k in range(int((DUR - OFF) / (B / 2))):
    at = OFF + k * B / 2
    if at < 0 or at >= OUTRO or (BUILD <= at < DROP): continue
    _, notes = chord(at); seq = notes + [notes[1] + 12]; m = seq[k % 4] + 12; d = .3
    s = filt(osc(n2f(m), d, 'saw') * .6 + osc(n2f(m) * 2.002, d, 'sq') * .12, 'low', 2200) * env(int(d * SR), .002, .09)
    g = .07 if at < INTRO_END else .1; pan = .35 if k % 2 else -.35
    put(pluck, s, at, g, pan)
    for r in range(1, 4): put(pluck, s, at + r * .75 * B, g * .32 ** r, -pan)
    put(sends, s, at, g * .6, pan)
if BUILD < DROP:
    dd = DROP - BUILD; k = np.arange(int(dd * SR)) / SR; u = k / dd
    rs = filt(noise(dd), 'band', [300, 2500]) * u ** 2.4 * .2; put(sends, rs, BUILD, .6); put(pad, rs, BUILD, .45)
gap = np.ones(N)
if BUILD < DROP:
    i0, i1 = int((DROP - .14) * SR), int(DROP * SR); gap[i0:i1] = np.concatenate([np.linspace(1, 0, int(.03 * SR)), np.zeros(i1 - i0 - int(.03 * SR))])
music = drums + bass * sc2 + pad * sc2 + pluck * (.5 + .5 * sc2)
music += reverb(sends, 1.9, 5000) * .5
music *= gap[:, None]; music *= np.clip((DUR - T) / 1.2, 0, 1)[:, None]; music = filt(music, 'high', 28)

# ---------------- SFX ----------------
def whoosh(d=.7):
    n = noise(d); u = np.linspace(0, 1, len(n)); lo = filt(n, 'band', [200, 1100]); hi = filt(n, 'band', [900, 3200])
    return (lo * (1 - u) + hi * u * .45) * np.sin(np.pi * u) ** 2 * 1.6
def impact():
    d = 1.8; k = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(36 + 70 * np.exp(-k * 14)) / SR) * np.exp(-k * 2.6) + filt(noise(d), 'low', 200) * np.exp(-k * 5) * .5
def thud():
    d = .5; k = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(58 + 85 * np.exp(-k * 40)) / SR) * np.exp(-k * 11) + filt(noise(d), 'low', 700) * np.exp(-k * 45) * .25
def tick(): k = np.arange(int(.07 * SR)) / SR; return np.sin(2 * np.pi * 760 * k) * np.exp(-k * 80) * .6 + filt(noise(.07), 'band', [1000, 2600]) * np.exp(-k * 300) * .12
def click():
    k = np.arange(int(.12 * SR)) / SR
    return filt(noise(.12), 'band', [1200, 3200]) * np.exp(-k * 260) * .45 + np.sin(2 * np.pi * 1100 * k) * np.exp(-k * 90) * .3
def pop(): k = np.arange(int(.22 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(220 + 420 * np.exp(-k * 35)) / SR) * np.exp(-k * 20) * .8
def key():  # tecla mecânica: clack amadeirado curto
    k = np.arange(int(.09 * SR)) / SR
    return filt(noise(.09), 'band', [500, 2200]) * np.exp(-k * 140) * .55 + np.sin(2 * np.pi * np.cumsum(330 + 300 * np.exp(-k * 90)) / SR) * np.exp(-k * 60) * .35
def typing():
    out = np.zeros(int(.5 * SR))
    for j in range(6):
        i = int(j * .083 * SR); s = key() * (.55 + .1 * (j % 3)); out[i:i + len(s)] += s[:len(out) - i]
    return out
def swish(): n = noise(.35); u = np.linspace(0, 1, len(n)); return filt(n, 'band', [900, 3200]) * np.sin(np.pi * u) ** 2 * .7
def shine():
    k = np.arange(int(1.0 * SR)) / SR; e = np.sin(np.pi * k / 1.0) ** 2
    return (filt(noise(1.0), 'band', [2000, 4500]) * .18 + sum(np.sin(2 * np.pi * f * k) * .05 for f in (n2f(81), n2f(88)))) * e
def flip():
    out = np.zeros(int(.5 * SR))
    for j in range(7):
        i = int(j * .045 * SR); s = filt(noise(.04), 'band', [600, 2600]) * env(int(.04 * SR), .002, .01); out[i:i + len(s)] += s * (1 - j * .08)
    return out
def clapboard():  # claquete: estalo de madeira + corpo grave
    k = np.arange(int(.4 * SR)) / SR
    return filt(noise(.4), 'band', [700, 2600]) * np.exp(-k * 90) * .9 + np.sin(2 * np.pi * np.cumsum(140 + 260 * np.exp(-k * 60)) / SR) * np.exp(-k * 22) * .7
def level():  # acorde curto que "assenta"
    d = 1.4; _, notes = PROG[0]
    s = sum(osc(n2f(m), d, 'tri') for m in notes) / 3
    return filt(s, 'low', 1800) * env(int(d * SR), .02, .45)
def odo():
    out = np.zeros(int(1.0 * SR))
    for j in range(14):
        i = int((1 - (1 - j / 14) ** 2) * .9 * SR); s = tick() * (.55 - j * .025); out[i:i + len(s)] += s[:len(out) - i]
    return out
LIB = dict(whoosh=(whoosh, -.42), impact=(impact, 0), thud=(thud, 0), tick=(tick, 0), click=(click, 0), pop=(pop, 0), key=(key, 0),
           type=(typing, 0), swish=(swish, -.2), shine=(shine, -.15), flip=(flip, 0), clap=(clapboard, 0), level=(level, 0), odo=(odo, 0))
G = dict(whoosh=.45, impact=1.0, thud=.8, tick=.3, click=.42, pop=.4, key=.4, type=.38, swish=.35, shine=.3, flip=.5, clap=.75, level=.5, odo=.38)
sfx = bus()
for i, c in enumerate(meta['cues']):
    fn, off = LIB[c['type']]
    put(sfx, fn(), c['t'] + off, G[c['type']] * c['g'], pan=((i * 37) % 7 - 3) / 10)
sfx += reverb(sfx, 1.2, 3500, seed=3) * .16

def write(name, x, peak=.8):
    x = x / (np.abs(x).max() / peak)
    with wave.open(f'{proj}/out/{name}.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
mix = music * .8 + sfx * .42
g = .8 / np.abs(mix).max()
write('trilha', mix)
write('musica', music * .8 * g, peak=np.abs(music * .8 * g).max())
write('sfx', sfx * .42 * g, peak=np.abs(sfx * .42 * g).max())
print('ok', proj, round(DUR, 2), 's,', len(meta['cues']), 'cues')
