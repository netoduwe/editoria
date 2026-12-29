"""Desenho plano feito de formas: cartoes, telas, placas, letras, bonequinhos e rosto. Pixel para baixo, como em papel."""
import math
import bpy
import numpy as np
from . import base as B
from .util import mix, prende

_letras = {}


def letras(txt, fonte="jakarta-cartum.ttf"):
    """Contorno preenchido de um texto, altura de letra 1: (pontos, faces, largura)."""
    k = (txt, fonte)
    if k not in _letras:
        c = bpy.data.curves.new("t", "FONT")
        c.body, c.size, c.resolution_u = txt, 1, 6
        c.font = bpy.data.fonts.load(str(B.FONTES / fonte), check_existing=True)
        o = bpy.data.objects.new("t", c)
        bpy.context.scene.collection.objects.link(o)
        dg = bpy.context.evaluated_depsgraph_get()
        me = o.evaluated_get(dg).to_mesh()
        v = np.array([p.co[:2] for p in me.vertices]).reshape(-1, 2)
        f = [tuple(p.vertices) for p in me.polygons]
        larg = float(v[:, 0].max() + v[:, 0].min()) if len(v) else 0
        o.evaluated_get(dg).to_mesh_clear()
        bpy.data.objects.remove(o); bpy.data.curves.remove(c)
        _letras[k] = v, f, larg
    return _letras[k]


def elip(cx, cy, rx, ry=None, n=40, de=0., ate=math.tau):
    a = np.linspace(de, ate, n, endpoint=ate - de < math.tau - .01)
    return np.stack([cx + np.cos(a) * rx, cy + np.sin(a) * (rx if ry is None else ry)], 1)


def redondo(x, y, l, a, r, n=8):
    r = min(r, l / 2, a / 2)
    return np.concatenate([elip(cx, cy, r, n=n, de=d, ate=d + math.pi / 2) for cx, cy, d in ((x + l - r, y + a - r, 0), (x + r, y + a - r, math.pi / 2), (x + r, y + r, math.pi), (x + l - r, y + r, math.pi * 1.5))])


def curva(a, b, c, d=None, n=14):
    """Curva de tres ou quatro pontos."""
    t = np.linspace(0, 1, n)[:, None]
    a, b, c = map(np.array, (a, b, c))
    if d is None: return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
    return (1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * np.array(d)


def corta(pts, x0, y0, x1, y1):
    """Apara um poligono num retangulo."""
    for i, lim, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for p, q in zip(pts, np.roll(pts, -1, 0)):
            dp, dq = (p[i] - lim) * s, (q[i] - lim) * s
            if dp >= 0: out.append(p)
            if dp * dq < 0: out.append(p + (q - p) * dp / (dp - dq))
        pts = np.array(out)
        if len(pts) < 3: return np.zeros((0, 2))
    return pts


class Arte:
    """Acumula formas em camadas e vira uma malha so. l x a em pixels, larg em metros."""
    def __init__(s, l=1000, a=1000, larg=1., passo=.0007):
        s.l, s.a, s.k, s.passo = l, a, larg / l, passo
        s.limpa()

    def limpa(s): s.V, s.F, s.C, s.n, s.nv = [], [], [], 0, 0

    def _poe(s, pts, faces, cor, sobe=True):
        pts = np.asarray(pts, float).reshape(-1, 2)
        if not len(pts): return s
        if sobe: s.n += 1
        s.V.append(s.mapa(pts, s.n)); s.F += [tuple(i + s.nv for i in f) for f in faces]
        s.C += [B.linear(cor)] * len(faces); s.nv += len(pts)
        return s

    def mapa(s, p, n): return np.stack([(p[:, 0] - s.l / 2) * s.k, (s.a / 2 - p[:, 1]) * s.k, np.full(len(p), n * s.passo)], 1)
    def poli(s, pts, cor, sobe=True): return s._poe(pts, [range(len(pts))], cor, sobe)
    def elipse(s, cx, cy, rx, ry, cor): return s.poli(elip(cx, cy, rx, ry), cor)
    def ret(s, x, y, l, a, r, cor): return s.poli(redondo(x, y, l, a, r), cor)

    def risco(s, pts, larg, cor, fecha=False):
        """Linha grossa de ponta redonda. larg pode ser uma lista (traco que engorda e afina)."""
        p = np.asarray(pts, float)
        if fecha: p = np.concatenate([p, p[:1]])
        w = np.broadcast_to(np.asarray(larg, float), len(p)) / 2
        t = np.gradient(p, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
        if fecha: t[0] = t[-1] = (t[0] + t[-1]) / max(1e-6, np.linalg.norm(t[0] + t[-1]))
        nn = np.stack([-t[:, 1], t[:, 0]], 1) * w[:, None]
        m = len(p)
        s._poe(np.concatenate([p + nn, p - nn]), [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], cor)
        if not fecha:
            for i in (0, -1): s.poli(elip(*p[i], w[i], n=16), cor, False)
        return s

    def quebrada(s, pts, larg, cor):
        """Linha com cantos redondos."""
        s.n += 1
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a, float), np.array(b, float)
            s.poli(np.concatenate([_meia(a, b, larg), _meia(b, a, larg)]), cor, False)
        return s

    def texto(s, txt, cx, cy, tam, cor, fonte="jakarta-cartum.ttf", cabe=None, traco=0.):
        """Texto centrado em cx, com a linha de base em cy."""
        v, f, w = letras(txt, fonte)
        if cabe and w * tam > cabe: tam = cabe / w
        pts = np.stack([cx + (v[:, 0] - w / 2) * tam, cy - v[:, 1] * tam], 1)
        if traco:  # contorno: um risco grosso em cada aresta da borda das letras, por baixo
            conta = {}
            for p in f:
                for a, b in zip(p, p[1:] + p[:1]): conta[min(a, b), max(a, b)] = conta.get((min(a, b), max(a, b)), 0) + 1
            s.n += 1
            for (a, b), n in conta.items():
                if n == 1 and np.linalg.norm(pts[a] - pts[b]) > 1e-4: s.poli(np.concatenate([_meia(pts[a], pts[b], traco * 2 * tam), _meia(pts[b], pts[a], traco * 2 * tam)]), B.TINTA, False)
        return s._poe(pts, f, cor)

    def picto(s, pose, cx, cy, tam, cor):
        """Bonequinho de sinalizacao."""
        cab, *ls = PICTOS[pose]
        e = tam / 100
        q = lambda p: (cx + p[0] * e, cy + p[1] * e)
        s.poli(elip(*q(cab), 12.5 * e), cor)
        for l in ls: s.quebrada([q(p) for p in l], 13 * e, cor)
        return s

    def vira(s, o=None, mat=None, **k):
        """Cria o objeto, ou refaz a malha dele quadro a quadro."""
        novo = o is None
        me = bpy.data.meshes.new("arte") if novo else o.data
        if not novo: me.clear_geometry()
        me.from_pydata(np.concatenate(s.V).tolist() if s.V else [], [], s.F)
        at = me.attributes.get("cor") or me.attributes.new("cor", "FLOAT_COLOR", "FACE")
        if s.C: at.data.foreach_set("color", np.c_[np.array(s.C), np.ones(len(s.C))].astype(np.float32).ravel())
        if novo:
            me.materials.append(mat or B.chapado())
            o = B._novo("arte", me, **k)
        me.update()
        s.limpa()
        return o


def _meia(a, b, w):
    d = math.atan2(a[1] - b[1], a[0] - b[0])
    return elip(*a, w / 2, n=9, de=d - math.pi / 2, ate=d + math.pi / 2)


# pose: cabeca e depois cada linha do corpo, num quadro de 100
PICTOS = {
    "alonga": [(0, -44), [(0, -24), (0, 14)], [(0, -18), (-24, -46)], [(0, -18), (24, -46)], [(0, 14), (-15, 50)], [(0, 14), (15, 50)]],
    "gira": [(-14, -42), [(-9, -24), (0, 14)], [(-8, -18), (-38, -26)], [(-8, -18), (20, -44)], [(0, 14), (-15, 50)], [(0, 14), (16, 50)]],
    "gato": [(-42, -12), [(-26, -4), (22, -10)], [(-24, -4), (-26, 36)], [(22, -10), (26, 14), (22, 36)], [(22, 36), (46, 36)]],
    "ponte": [(-46, 30), [(-32, 28), (4, -4)], [(-28, 30), (8, 34)], [(4, -4), (30, -6), (32, 36)]],
    "senta": [(-6, -44), [(-6, -24), (-4, 14)], [(-6, -18), (18, -34), (26, -52)], [(-4, 14), (26, 14), (26, 48)], [(-22, 16), (-22, 48)]],
    "joelho": [(-44, 16), [(-30, 20), (8, 24)], [(-22, 18), (6, -4)], [(8, 24), (16, -12), (38, 4)], [(8, 26), (46, 32)]],
}
POSES = list(PICTOS)
