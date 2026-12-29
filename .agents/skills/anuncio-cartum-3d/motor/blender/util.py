"""Tempo e movimento. Tudo depende so de t: o mesmo quadro sai sempre igual."""
import math
import random

prende = lambda v, a=0., b=1.: min(b, max(a, v))
mix = lambda a, b, k: a + (b - a) * k
dado = random.Random


def suave(k):
    k = prende(k)
    return k * k * k * (k * (k * 6 - 15) + 10)


def mola(k):
    """Sai rapido, passa um pouco do ponto e assenta: tira a cara de robo."""
    k = prende(k)
    return 1 - math.exp(-6.2 * k) * math.cos(7.4 * k) * (1 - k ** 3)


passo = lambda t, de, dur: suave((t - de) / dur)
salto = lambda t, de, dur=.45: 0. if t < de else mola((t - de) / dur)
onda = lambda t, f, fase=0.: math.sin(t * f * math.tau + fase)
vento = lambda t, s=0: (math.sin(t * 1.31 + s * 7.1) + math.sin(t * 2.17 + s * 3.7) * .5 + math.sin(t * .73 + s * 11.3)) / 2.5


def funde(a, b, k):
    """Mistura duas poses: numeros, listas e subitens."""
    if b is None: return a
    if a is None: return b
    if isinstance(b, dict): return {**a, **{c: funde(a.get(c), v, k) for c, v in b.items()}}
    if isinstance(b, (list, tuple)): return [mix(x, y, k) for x, y in zip(a, b)]
    if isinstance(a, (list, tuple)): return [mix(x, b, k) for x in a]
    return mix(a, b, k)


def quadra(x=0, z=.3, alt=.42, pes=.69, giro=0., sobe=.13, alto=1.8, y=0., fov=34):
    """Camera pelo resultado: a personagem ocupa `alt` da altura do quadro e pisa em `pes` (0 = topo, 1 = base)."""
    H = alto / alt; D = H / (2 * math.tan(math.radians(fov) / 2)); a = [x, y + (pes - .5) * H, z]
    return [a[0] + D * math.sin(giro) * math.cos(sobe), a[1] + D * math.sin(sobe), a[2] + D * math.cos(giro) * math.cos(sobe)], a, fov


def trilho(chaves, t):
    """Caminho de camera que passa por todos os pontos sem parar. Chave = (instante, posicao, alvo, angulo)."""
    K = [(c[0], [*c[1], *c[2], c[3] if len(c) > 3 else 37]) for c in chaves]
    n = len(K)
    if n == 1: return K[0][1]
    i = 0
    while i < n - 2 and t > K[i + 1][0]: i += 1
    inc = lambda j: [(b - a) / ((K[j + 1][0] - K[j][0]) or 1e-6) for a, b in zip(K[j][1], K[j + 1][1])]
    def vel(j):
        if j == 0: return inc(0)
        if j == n - 1: return inc(n - 2)
        return [(a + b) / 2 for a, b in zip(inc(j - 1), inc(j))]
    (ta, A), (tb, B), va, vb = K[i], K[i + 1], vel(i), vel(i + 1)
    h = (tb - ta) or 1e-6
    u = (t - ta) / h
    if u < 0: return [a + v * h * u * .5 for a, v in zip(A, va)]
    if u > 1: return [b + v * h * (u - 1) * .5 for b, v in zip(B, vb)]
    q, c = u * u, u * u * u
    return [(2 * c - 3 * q + 1) * a + (c - 2 * q + u) * h * x + (3 * q - 2 * c) * b + (c - q) * h * y for a, x, b, y in zip(A, va, B, vb)]
