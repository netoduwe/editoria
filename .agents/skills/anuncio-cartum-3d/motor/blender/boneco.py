"""Personagem desenhado: cor chapada, traco de caneta e rosto de cartum, com corpo de verdade para sombra e giro de camera."""
import math
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from . import base as B
from .arte import Arte, curva, elip, redondo
from .util import dado, funde, mix, mola, prende, suave, vento

V = lambda x=0., y=0., z=0.: Vector((x, y, z))

# Medidas em metros, no espaco do personagem: +z e a frente, +x a direita de quem ve de frente.
NEUTRO = dict(x=0, z=0, y=0, giro=0, quadril=.64, qz=0, qx=0, inclina=0, lado=0, reto=0, cabX=0, cabY=0, cabZ=0, segue=.3,
              maoE=[-.3, .6, .06], maoD=[.3, .6, .06], punho=[.25, .25], peE=[-.1, 0, 0], peD=[.1, 0, 0], peInc=0, abre=.15,
              pulo=0, tomba=0, balanca=0, estica=0, treme=0,
              rosto=dict(olho=1, px=0, py=0, sobra=0, brava=0, sorriso=.35, boca=0, redondo=0, cora=.3, suor=0, dente=0))
_r = lambda **k: {**dict(olho=1, px=0, py=0, sobra=0, brava=0, sorriso=0, boca=0, redondo=0, cora=.3, suor=0, dente=0), **k}
CARAS = dict(
    calma=_r(sorriso=.45), feliz=_r(sorriso=1, boca=.42, sobra=.35, cora=.9, dente=1), riso=_r(sorriso=1, boca=.72, olho=0, sobra=.5, cora=1.2, dente=1),
    susto=_r(sorriso=-.2, boca=1, redondo=1, olho=1.4, sobra=1.1, suor=1, cora=0), dor=_r(sorriso=-1, boca=.85, olho=.05, brava=-1, sobra=.1, suor=1, dente=1, cora=1.2),
    medo=_r(sorriso=-.7, olho=1.3, brava=-1, sobra=.6, suor=.8, cora=0), triste=_r(sorriso=-.8, olho=.62, brava=-.9, py=.4), duvida=_r(sorriso=-.35, olho=.66, brava=-.2, sobra=.5),
    cansada=_r(sorriso=-.65, olho=.52, brava=-.75, py=.2), foco=_r(sorriso=.1, olho=1, brava=.12, sobra=.15), alivio=_r(sorriso=.9, olho=0, sobra=.4, cora=1))


def p(cara=None, **k):
    """Pose: p('susto', cabX=.2, rosto=dict(px=.4))"""
    if cara: k["rosto"] = {**CARAS[cara], **k.get("rosto", {})}
    return k


# cada parte chega num tempo: a cabeca puxa, a mao arrasta
ATRASO = dict(cabX=-.05, cabY=-.06, rosto=-.04, maoE=.07, maoD=.05, punho=.1, lado=.02, cabZ=.06)
# pe e deslocamento nao balancam: pe que escorrega parece falso
LISO = {"treme", "x", "z", "y", "peE", "peD", "peInc", "reto", "giro", "segue", "pulo"}


def atua(t, chaves, base=None):
    """Le [(instante, pose, duracao), ...] e devolve a pose em t."""
    b = {**NEUTRO, **(base or {})}
    r = {}
    for c in b:
        v = b[c]
        for em, pose, *dur in chaves:
            if c not in pose: continue
            k = (t - em - ATRASO.get(c, 0)) / (dur[0] if dur else .55)
            if k > 0: v = funde(v, pose[c], prende(k * 2.6) if c == "rosto" else suave(k) if c in LISO else mola(k))
        r[c] = v
    return r


# ---------- corpo ----------
class Tubo:
    """Tubo que se dobra a cada quadro. Secao = (ponto, raio de lado, raio de frente)."""
    def __init__(s, n_sec, n_volta, mat, cores=None, tinta=.015):
        s.S, s.N = n_sec + 6, n_volta
        f = [(a * n_volta + i, (a + 1) * n_volta + i, (a + 1) * n_volta + (i + 1) % n_volta, a * n_volta + (i + 1) % n_volta) for a in range(s.S - 1) for i in range(n_volta)]
        s.o = B.malha(np.zeros((s.S * n_volta, 3)), f, mat, nome="tubo")
        if cores:
            c = [cores(prende((a - 2.5) / (s.S - 7)), i / n_volta) for a in range(s.S - 1) for i in range(n_volta)]
            s.o.data.attributes.new("cor", "FLOAT_COLOR", "FACE").data.foreach_set("color", np.array([(*B.linear(x), 1) for x in c], np.float32).ravel())
        B.traco(s.o, tinta)
        a = np.arange(n_volta) / n_volta * math.tau
        s.cs = np.stack([np.cos(a), np.sin(a)], 1)

    def molda(s, sec, lado):
        n = len(sec)
        tan = lambda i: (sec[min(n - 1, i + 1)][0] - sec[max(0, i - 1)][0]).normalized()
        T = [tan(i) for i in range(n)]
        def tampa(i, d):
            q, rx, rz = sec[i]; r = min(rx, rz)
            return [(q + T[i] * (d * b * r), rx * a, rz * a, T[i]) for a, b in ((.97, .02), (.72, .7), (.3, .95))]
        todas = tampa(0, -1)[::-1] + [(*q, T[i]) for i, q in enumerate(sec)] + tampa(n - 1, 1)
        x, out = lado.copy(), []
        for q, rx, rz, t in todas:
            x = (x - t * x.dot(t)).normalized(); z = x.cross(t)
            out.append(np.array(q) + s.cs[:, :1] * rx * np.array(x) + s.cs[:, 1:] * rz * np.array(z))
        s.o.data.vertices.foreach_set("co", np.concatenate(out).astype(np.float32).ravel()); s.o.data.update()


def membro(a, alvo, l1, l2, polo):
    """Dois ossos com curva macia. Devolve (curva(u), fim, direcao da ponta)."""
    d = alvo - a
    tot, dist = l1 + l2, max(.05, d.length)
    est = max(1, min(1.12, dist / (tot * .995)))
    D = min(dist, tot * .995 * est); d.normalize(); l1 *= est; l2 *= est
    ca = prende((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1)
    q = (polo - d * polo.dot(d)).normalized()
    junta = a + d * (l1 * ca) + q * (l1 * math.sqrt(1 - ca * ca)); fim = a + d * D
    ctrl = junta - ((a + fim) / 2 - junta) * .62
    em = lambda u: a * (1 - u) ** 2 + ctrl * (2 * u * (1 - u)) + fim * (u * u)
    return em, fim, (fim - em(.86)).normalized()


def _capsula(r, a, n=10):
    """Dedo: pontos e faces, de pe a partir da origem."""
    an = [i / 4 * math.pi / 2 for i in range(5)]
    perf = [(r * math.sin(x), r - r * math.cos(x)) for x in an] + [(r * math.cos(x), r + a + r * math.sin(x)) for x in an]
    v = np.array([(q * math.cos(i / n * math.tau), h, q * math.sin(i / n * math.tau)) for q, h in perf for i in range(n)])
    f = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(len(perf) - 1) for i in range(n)]
    return v, f


def _gira(v, ex):
    return v @ np.array(ex.to_matrix()).T


class Mao:
    def __init__(s, lado, mat):
        s.lado, s.p = lado, []
        F, nv = [], 0
        o = B.esfera(1, mat, n=18); palma = np.array([x.co for x in o.data.vertices]) * (.046, .048, .031); pf = [tuple(q.vertices) for q in o.data.polygons]
        bpy.data.objects.remove(o)
        s.p.append((palma, None, None))
        F += pf; nv = len(palma)
        for i in range(4):  # tres dedos e o polegar, como nos desenhos
            v, f = _capsula(*((.0155, .024 - abs(i - 1) * .005) if i < 3 else (.0155, .02)))
            if i < 3: s.p.append((v, V((i - 1) * .029, .030, 0), Euler((0, 0, -(i - 1) * .30))))
            else: s.p.append((v, V(-lado * .032, -.010, .010), Euler((0, 0, lado * .95))))
            F += [tuple(a + nv for a in q) for q in f]; nv += len(v)
        s.o = B.malha(np.zeros((nv, 3)), F, mat, nome="mao"); B.traco(s.o, .011)

    def poe(s, m, fecha, t):
        out = [s.p[0][0]]
        for k, (v, o, e) in enumerate(s.p[1:]):
            r = (fecha * 1.9 + .05 * math.sin(t * 2 + k)) if k < 3 else fecha * .9
            out.append(_gira(_gira(v, Euler((r, 0, 0))), e) + np.array(o))
        s.o.data.vertices.foreach_set("co", np.concatenate(out).astype(np.float32).ravel()); s.o.data.update()
        s.m = m; s.o.matrix_local = m


R = .30  # raio da cabeca


def _cranio(v):
    """Cabeca de bola, so um tico mais larga na bochecha."""
    y = v[:, 1] / R
    k = np.where(y < 0, 1 + .035 * np.sin(-y * np.pi), 1 - .02 * y)
    return np.stack([v[:, 0] * k, v[:, 1] * .98, v[:, 2] * k * .94], 1)


class Rosto(Arte):
    """Folha de 1024 x 1024 colada na frente da cabeca."""
    def mapa(s, q, n):
        a, b = (q[:, 0] / 1024 - .5) * 2, (q[:, 1] / 1024 - .5) * 2
        return _cranio(np.stack([np.sin(a) * np.cos(b), -np.sin(b), np.cos(a) * np.cos(b)], 1) * R) * (1.004 + n * .0016)

    def poli(s, pts, cor, sobe=True):
        """Preenche em aneis a partir do meio, para acompanhar a curva da cabeca."""
        pts = np.asarray(pts, float); m, c = len(pts), pts.mean(0)
        an = [c + (pts - c) * k for k in (.25, .5, .75, 1)]
        f = [range(m)] + [(j * m + i, (j + 1) * m + i, (j + 1) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(3) for i in range(m)]
        return s._poe(np.concatenate(an), f, cor, sobe)


def _pena(a, meio, b, n=14): return np.interp(np.linspace(0, 1, n), [0, .5, 1], [a, meio, b])


def desenha(x, f, c):
    """Rosto de poucos tracos: olho de ponto, sobrancelha grossa e boca que manda na cena."""
    esc, pele, cab = B.TINTA, c["pele"], c["corCabelo"]
    for s in (-1, 1):
        for k, g in ((1, .10), (.72, .10), (.44, .12)): x.elipse(512 + s * 268, 640, 88 * k, 60 * k, B.mescla(pele, "#F0463C", g * (.5 + f["cora"]) * (2.1 - k)))
    for s in (-1, 1):
        cx, cy, ab = 512 + s * 158, 492, prende(f["olho"], 0, 1.4)
        if ab < .12:
            cur = 22 if f.get("pisca") else -46 if f["sorriso"] > .1 else 0
            if cur: x.risco(curva((cx - 62, cy + 20), (cx, cy + 20 + cur * 1.6), (cx + 62, cy + 20)), _pena(16, 28, 16), esc)
            else:  # olho espremido de dor: ">" e "<"
                x.quebrada([(cx + s * 58, cy - 44), (cx - s * 44, cy + 2), (cx + s * 58, cy + 46)], 26, esc)
        else:
            k = prende((ab - 1.02) / .22); pal = prende((.86 - ab) / .5)  # k: olho arregalado; pal: palpebra caida
            if k > .02 or pal > .02:
                m = max(k, prende(pal * 3)); w, h = 40 + 62 * m, mix(56, 116, k) if k > .02 else mix(56, 84, prende(pal * 3))
                x.elipse(cx, cy, w + 11, h + 11, esc); x.elipse(cx, cy, w, h, "#FFFDF7")
                pr = mix(38, 30, k); px, py = cx + f["px"] * 40, cy + f["py"] * 40
                x.elipse(px, py + 18 * pal, pr, pr * 1.12, esc)
                if pal > .02:
                    corte = cy - h - 14 + (h * 1.25) * pal; tampa = np.array([q for q in elip(cx, cy, w + 12, h + 12, 60) if q[1] <= corte])
                    if len(tampa) > 3: x.poli(tampa, pele if not c.get("sombra") else c["sombra"])
                    meia = (w + 12) * math.sqrt(max(0, 1 - ((corte - cy) / (h + 12)) ** 2)); x.risco([(cx - meia, corte), (cx + meia, corte)], 20, esc)
            else:
                px, py = cx + f["px"] * 34, cy + f["py"] * 34
                x.elipse(px, py, 40, 60 * min(1, ab), esc).elipse(px - 11, py - 22 * min(1, ab), 12, 15 * min(1, ab), "#FFFFFF")
        by, inc = cy - 142 - f["sobra"] * 52, f["brava"] * 44
        x.risco(curva((cx - 70, by + (-inc if s < 0 else inc) + 12), (cx, by - 26), (cx + 70, by + (inc if s < 0 else -inc) + 12)), _pena(14, 34, 20) if s < 0 else _pena(20, 34, 14), B.tom(cab, -.25) if c["cabelo"] != "careca" else esc)
    x.elipse(512, 606, 40, 28, B.mescla(pele, "#C4503A", .42)).elipse(502, 598, 13, 8, B.mescla(pele, "#FFFFFF", .5))  # nariz de botao
    sr = f["sorriso"]; w = mix(78 + abs(sr) * 44 + f["boca"] * 46, 74 + f["boca"] * 34, f["redondo"]); my, cn, ab = 726, -sr * 42, f["boca"] * mix(126, 190, f["redondo"])
    if f["boca"] < .06: x.risco(curva((512 - w, my + cn * .7), (512, my - cn), (512 + w, my + cn * .7)), _pena(16, 24, 16), esc)
    else:
        if f["redondo"] > .5: boca = elip(512, my + 34, w, 30 + ab * .62)
        else:
            topo, fundo = my + cn * .15 + (22 if sr >= 0 else -ab * .45), my + ab * (.75 if sr < 0 else 1.25) + 12
            boca = np.concatenate([curva((512 - w, my + cn * .6), (512, topo), (512 + w, my + cn * .6), n=18), curva((512 + w, my + cn * .6), (512 + w * .85, fundo), (512 - w * .85, fundo), (512 - w, my + cn * .6), n=24)[1:-1]])
        x.poli(boca, "#5E1220"); y0, y1 = boca[:, 1].min(), boca[:, 1].max()
        if (boca[:, 1] > mix(y0, y1, .55)).sum() > 4:
            q = boca.copy(); q[:, 1] = np.maximum(q[:, 1], mix(y0, y1, .62) + ((q[:, 0] - 512) / w) ** 2 * (y1 - y0) * .3); x.poli(np.minimum(q, [9e9, y1]), "#EE7276")
        if f["dente"] > .4: q = boca.copy(); q[:, 1] = np.minimum(q[:, 1], np.maximum(mix(y0, y1, .36), y0 + 20)); x.poli(q, "#FFFDF7")
        x.risco(boca, 24, esc, True)


class Boneco:
    """Cabeca de bola, corpo pequeno, braco e perna de cano. Quem conta a historia e a pose."""
    def __init__(s, cfg=None):
        c = s.c = {**dict(pele="#F2BE95", cabelo="chanel", corCabelo="#3A2430", blusa="#EDA52B", listra="#FFF3DC", calca="#24505A", tenis="#FFF6E8", oculos=False, tamanho=1), **(cfg or {})}
        s.G = B.grupo()
        pele, cores = B.desenho(c["pele"], .13), B.desenho()
        s.tronco = Tubo(30, 32, cores, lambda u, a: c["calca"] if u < .20 else c["listra"] if u < .245 or u > .93 else c["blusa"], tinta=.017)
        s.pesc = Tubo(4, 16, pele, tinta=.010)
        s.pernas = [Tubo(18, 16, B.desenho(c["calca"]), tinta=.014) for _ in "ED"]
        s.bracos = [Tubo(18, 14, cores, lambda u, a: c["listra"] if u > .9 else c["blusa"], tinta=.014) for _ in "ED"]
        s.maos = [Mao(l, pele) for l in (-1, 1)]
        s.pes = []
        for _ in "ED":
            f = B.esfera(.07, B.desenho(c["tenis"]), escala=(.86, .78, 1.45)); v = np.array([q.co for q in f.data.vertices]) + (0, .042, .045); v[:, 1] = np.maximum(v[:, 1], .012)
            f.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
            sola = B.esfera(.074, B.desenho(c["blusa"]), 0, .012, .045, (.92, .18, 1.48)); s.pes.append(B.grupo(B.traco(f, .013), B.traco(sola, .012)))
        s.cab = B.grupo()
        cr = B.esfera(R, B.desenho(c["pele"], .11), n=64); cr.data.vertices.foreach_set("co", _cranio(np.array([q.co for q in cr.data.vertices])).astype(np.float32).ravel())
        partes, s.solto = [B.traco(cr, .018, .25)], []
        if c["cabelo"] in ("careca", "curto", "coque"):
            for l in (-1, 1): partes.append(B.traco(B.esfera(.052, pele, l * .295, -.03, -.01, (.6, 1, .85), 20), .014))
        cab = _cabelo(c); partes += cab
        if c["oculos"]:
            ar = B.desenho(B.TINTA, 0)
            for l in (-1, 1):
                a = B.anel(.082, .010, ar, l * .093, .012, .287, "xy"); a.rotation_euler.y = l * .33
                partes += [a, B.cano([(l * .172, .03, .255), (l * .25, .035, .17), (l * .30, .03, .02)], .009, ar)]
            partes.append(B.cano([(-.022, .012, .312), (0, .024, .318), (.022, .012, .312)], .0085, ar))
        s.face = Rosto(); s.face.elipse(512, 512, 9, 9, "#000000"); s.folha = s.face.vira(); s.folha.visible_shadow = False
        s.gotas = [_gota() for _ in range(2)]
        for q in [*partes, s.folha, *s.gotas]: q.parent = s.cab
        for q in [s.cab, s.tronco.o, s.pesc.o, *(t.o for t in s.pernas + s.bracos + s.maos), *s.pes]: q.parent = s.G
        s.pontos = {}

    def poe(s, q, t=0., fala=0.):
        q = {**NEUTRO, **q}; e = s.c["tamanho"]
        resp, bal = math.sin(t * 2.1) * .006, vento(t, 1); tr = q["treme"] * math.sin(t * 71) * .02
        k = q["estica"]
        gm = Matrix.Translation((q["x"] + tr, q["y"] + q["pulo"], q["z"])) @ Matrix.Rotation(q["tomba"], 4, "X") @ Matrix.Rotation(q["giro"], 4, "Y") @ Matrix.Rotation(q["balanca"], 4, "Z") @ Matrix.Diagonal((e * (1 - k * .5), e * (1 + k), e * (1 - k * .5), 1))
        s.G.matrix_local = s.gm = gm
        inc, H, n = q["inclina"], V(q["qx"], q["quadril"] + resp, q["qz"]), 30
        reto = mix(.35, 1, q["reto"])
        k, sec = H - V(0, .06 * math.cos(inc * reto), .06 * math.sin(inc * reto)), []
        for i in range(n):  # coluna que curva por igual
            u = i / (n - 1); f = mix(reto, 1, prende(u * 1.25)); a, b = (inc + bal * .012) * f, (q["lado"] + vento(t, 4) * .01 + tr * 2) * f
            d = V(math.sin(b), math.cos(b) * math.cos(a), math.cos(b) * math.sin(a))
            r = float(np.interp(u, [0, .06, .12, .195, .205, .26, .42, .6, .75, .85, .92, .97, 1], [.105, .128, .138, .142, .158, .158, .150, .142, .136, .120, .095, .070, .058]))
            sec.append((k.copy(), r * (1 + (resp * 2 if u > .4 else 0)), r * (.80 + .08 * math.sin(math.pi * prende(u * 1.6)))))
            k = k + d * (.60 / (n - 1))
        s.tronco.molda(sec, V(1, 0, 0))
        topo, dT = sec[-1][0], d; lT = (V(1, 0, 0) - dT * dT.x).normalized(); fT = lT.cross(dT)
        cab = Euler((inc * q["segue"] + q["cabX"] + vento(t, 2) * .02, q["cabY"] + vento(t, 5) * .025, -q["lado"] * .5 + q["cabZ"] + vento(t, 3) * .02 + tr * 3), "ZXY").to_matrix()
        cima = cab @ V(0, 1, 0); pc = topo + dT * .035 + cima * .245
        s.cab.matrix_local = Matrix.Translation(pc) @ cab.to_4x4()
        a, b = topo - dT * .03, pc - cima * .18
        s.pesc.molda([(a.lerp(b, u), .045, .045) for u in (0, .33, .66, 1)], V(1, 0, 0))
        for i, l in enumerate((-1, 1)):
            omb = sec[23][0] + lT * (l * .112); al = V(*q["maoD" if i else "maoE"]) + V(vento(t, 12 + i) * .006 + tr * l, resp + vento(t, 8 + i) * .008, 0)
            polo = Matrix.Rotation(inc * .6, 3, "X") @ V(l * (.55 + q["abre"]), -.45, -.7)
            em, fim, dr = membro(omb, al, .285, .285, polo)
            s.bracos[i].molda([(em(u * .95 / 17), mix(.047, .038, u / 17), mix(.047, .038, u / 17)) for u in range(18)], fT)
            z = V(1, .1 * l, 0).cross(dr)
            z = z.normalized() if z.length_squared > .05 else V(0, 0, 1)
            xx = dr.cross(z).normalized()
            pu = q["punho"]
            s.maos[i].poe(Matrix.Translation(fim) @ Matrix((xx, dr, z)).transposed().to_4x4(), pu[i] if isinstance(pu, (list, tuple)) else pu, t)
            an = inc * reto; c0 = V(q["qx"] + l * .066, H.y - .035 * math.cos(an), H.z - .035 * math.sin(an))
            em, fim, _ = membro(c0, V(*q["peD" if i else "peE"]) + V(0, .085, 0), .325, .325, V(l * .22, .12, 1))
            s.pernas[i].molda([(em(u / 17), mix(.060, .044, u / 17), mix(.060, .044, u / 17)) for u in range(18)], V(1, 0, 0))
            s.pes[i].matrix_local = Matrix.Translation(fim - V(0, .085, 0)) @ Euler((q["peInc"], l * .22, 0), "ZXY").to_matrix().to_4x4()
        cost = V(1, 0, 0).cross((sec[11][0] - sec[6][0]).normalized())
        s.pontos = dict(lombar=sec[9][0] - cost * .10, peito=sec[19][0], topo=pc + cima * .3)
        f = dict(q["rosto"]); pis = (t + .7) % 3.1
        if f["olho"] > .3 and pis < .16: f["olho"] *= abs(pis - .08) / .08; f["pisca"] = 1
        if fala > 0: f["boca"] = max(f["boca"] * .35, fala)
        desenha(s.face, f, s.c); s.face.vira(s.folha)
        for i, o in enumerate(s.gotas):  # suor que escorre e pinga
            k = (t * .9 + i * .5) % 1; v = f["suor"] * min(1, k * 5) * (1 - prende((k - .75) * 4)); l = 1 - 2 * i
            o.hide_render = v < .05
            B.poe(o, l * (.335 + .03 * k), .20 - .26 * k * k, .10, 0, max(.01, v * (1.15 - .25 * i)))
            for h in o.children: h.hide_render = o.hide_render

    def no_mundo(s, k): return s.gm @ s.pontos[k]


def _gota():
    pf = [(0.001, .085), (.010, .066), (.022, .040), (.034, .012), (.037, -.008), (.030, -.030), (.016, -.042), (.001, -.045)]
    o = B.torno(pf, B.desenho("#8FD3F2", .2, .7), n=24, tampa=False); o.modifiers.clear(); B.traco(o, .010); o.visible_shadow = False
    return B.grupo(o)


def _cabelo(c):
    m, r, tipo = B.desenho(c["corCabelo"], .22, .22), dado(77), c["cabelo"]
    if tipo == "careca": return []
    if tipo == "cachos":
        bolas = []
        for i in range(70):
            th, ph = math.acos(1 - (i + .5) / 70 * 1.55), i * 2.39996
            if math.cos(ph) > 0 and th > .60 + .7 * abs(math.sin(ph)) ** 3: continue
            f = R * (.97 + r.random() * .06); bolas.append((math.sin(th) * math.sin(ph) * f, math.cos(th) * f, math.sin(th) * math.cos(ph) * f * .95, .066 + r.random() * .022))
        return [B.traco(B.esferas(bolas, m), .017, .3)]
    # touca: do alto da cabeca ate a linha do cabelo, que muda em volta do rosto, e dali para dentro
    n, chanel = 128, tipo in ("chanel", "longo")
    az = np.arange(n) / n * math.tau; frente = np.minimum(az, math.tau - az)
    fim = np.interp(frente, [0, .45, .85, 1.12, 1.35, 1.7, 2.2, math.pi], [.86, .90, 1.05, 1.62, 2.10, 2.22, 2.26, 2.28] if chanel else [.78, .84, 1.02, 1.32, 1.52, 1.85, 2.15, 2.2])
    fim = fim + np.where(frente < 1.1, .20 * np.sin(az - .30) * np.cos(np.minimum(frente / 1.1, 1) * math.pi / 2), 0)  # franja de lado
    fim = np.convolve(np.r_[fim[-7:], fim, fim[:7]], np.hanning(17)[1:-1] / np.hanning(17).sum(), "valid")
    abre = np.interp(frente, [0, .8, 1.2, math.pi], [.0, .02, .15, .13]) if chanel else 0 * az  # pontas para fora
    out, lin = [], [(u, 1.07) for u in np.linspace(.03, 1, 34)] + [(1.015, 1.045), (1.01, 1.0), (.97, .94)]
    casca = lambda u, k: _cranio(np.stack([np.sin(fim * u) * np.sin(az), np.cos(fim * u), np.sin(fim * u) * np.cos(az)], 1) * R) * (k + abre * np.clip(u * 1.5 - .5, 0, 1) ** 2)[:, None]
    v = np.concatenate([casca(u, k) for u, k in lin])
    q = [(a * n + j, (a + 1) * n + j, (a + 1) * n + (j + 1) % n, a * n + (j + 1) % n) for a in range(len(lin) - 1) for j in range(n)]
    out.append(B.traco(B.malha(v, [*q, tuple(range(n))], m), .018, .25))
    fio = B.desenho(B.tom(c["corCabelo"], .16), 0, 0)  # tres fios claros, desenhados
    for g, a, b in ((.62, .30, .86), (.95, .34, .80), (-.75, .36, .84)):
        j = int(g / math.tau * n) % n; out.append(B.cano([casca(u, 1.075)[(j + int(6 * (u - a))) % n] for u in np.linspace(a, b, 12)], .0055, fio)); out[-1].visible_shadow = False
    if tipo == "coque": out.append(B.traco(B.esfera(.105, m, 0, .37, -.06), .016))
    if tipo == "longo": out.append(B.traco(B.esfera(.25, m, 0, -.20, -.12, (1.08, 1.15, .55)), .016))
    return out
