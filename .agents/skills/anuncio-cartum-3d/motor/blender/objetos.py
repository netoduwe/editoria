"""Objetos, cartoes e efeitos. Medidas em metros. O que se mexe em cena e desenhado (cor chapada e traco); o cenario e pintado (fosco)."""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector
from . import base as B
from .arte import POSES, Arte, corta, curva, elip, redondo
from .util import dado, prende

D, F, T = B.desenho, B.fosco, B.traco


def _deita(o, eixo="z"):
    """Aplica um giro de 90 graus na propria malha."""
    o.data.transform(Matrix.Rotation(math.pi / 2, 4, eixo.upper()))
    return o


class Cartao:
    """Placa com arte na frente. pinta(arte) desenha em pixels (px de largura)."""
    def __init__(s, l, a, pinta=None, fundo="#FFFFFF", esp=.03, px=900, canto=.03, traco=.011):
        r = canto
        corpo = T(B.extruda([(x, -y) for x, y in redondo(-l / 2, -a / 2, l, a, r)], esp, D(fundo, 0, 0)), traco)
        s.arte = Arte(px, px * a / l, l - .012)
        s.o = B.grupo(corpo); s.f, s.z = None, esp / 2 + .004
        if pinta: s.refaz(pinta)

    def refaz(s, pinta):
        pinta(s.arte)
        s.f = s.arte.vira(s.f)
        s.f.parent = s.o; s.f.location.z = s.z; s.f.visible_shadow = False


def videozinho(cor, pose, l=.42, a=.3):
    def f(x):
        w, h = x.l, x.a
        x.ret(w * .035, h * .05, w * .93, h * .9, 36, cor).picto(pose, w * .38, h * .5, h * .62, "#FFFFFF")
        x.elipse(w * .82, h * .76, h * .13, h * .13, "#FFFFFF").poli([(w * .795, h * .69), (w * .795, h * .83), (w * .865, h * .76)], cor)
    return Cartao(l, a, f, px=520)


def bolacha(cor, pose, r=.15):
    """Selo redondo com um bonequinho."""
    x = Arte(300, 300, r * 2)
    x.elipse(150, 150, 163, 163, B.TINTA).elipse(150, 150, 150, 150, "#FFFFFF").elipse(150, 150, 134, 134, cor).picto(pose, 150, 150, 186, "#FFFFFF")
    return x.vira()


def celular(l=1.02, a=1.86):
    return Cartao(l, a, lambda x: x.ret(0, 0, x.l, x.a, 60, "#FFFDF8"), fundo="#2B2636", esp=.1, px=720, canto=.09, traco=.015)


def calendario(txt, cor="#D9582F"):
    """Folhinha com o prazo da garantia: "7 dias" vira numero grande e palavra pequena."""
    n, _, resto = txt.partition(" ")
    def f(x):
        w, h = x.l, x.a
        x.ret(18, 18, w - 36, h * .24, 30, cor)
        for k in (.3, .7): x.ret(w * k - 14, -26, 28, 84, 14, B.TINTA)
        x.texto(n, w / 2, h * .74, h * .62, "#2A1C22", cabe=w * .8).texto(resto, w / 2, h * .93, h * .25, "#2A1C22", cabe=w * .8)
    return Cartao(.44, .46, f, px=440, fundo="#FFFDF6", canto=.035)


def nota():
    return Cartao(.36, .19, lambda x: x.ret(20, 20, x.l - 40, x.a - 40, 22, "#5FAE6A").ret(34, 34, x.l - 68, x.a - 68, 16, "#8CCB86").elipse(x.l / 2, x.a / 2, 62, 62, "#3E8A50").texto("$", x.l / 2, x.a / 2 + 34, 96, "#F4FBE8"), px=520, fundo="#3E8A50", esp=.008, canto=.02, traco=.009)


def letreiro(txt, cor, alt=.4):
    x = Arte(1000, 1000, alt * 2.6)
    return x.texto(txt, 500, 640, 400, cor, traco=.075).vira()


def imagem(arq, larg, alt):
    """Figura com transparencia, do maior tamanho que cabe em larg x alt."""
    img = bpy.data.images.load(str(arq), check_existing=True)
    e = min(larg / img.size[0], alt / img.size[1])
    def faz(m, n):
        t = n.a.nodes.new("ShaderNodeTexImage"); t.image = img
        n.fim(n("ShaderNodeMixShader", t.outputs[1], n("ShaderNodeBsdfTransparent"), B._emite(n, t.outputs[0])))
    o = B.plano(img.size[0] * e, img.size[1] * e, B._mat(("img", str(arq)), faz))
    uv = o.data.uv_layers.new()
    for i, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = p
    return o


def meia(cor="#FFF6E8", det="#F2664B"):
    g = B.grupo(T(B.cano([(0, .2, 0), (0, .12, 0), (.006, .07, 0), (.03, .04, 0), (.07, .03, 0), (.12, .028, 0), (.16, .03, 0)], .04, D(cor)), .009),
                T(B.esfera(.0425, D(det), .165, .03, 0, n=20), .009), T(B.esfera(.044, D(det), .012, .04, 0, n=20), .008), T(B.anel(.036, .014, D(cor), 0, .2, 0), .007))
    for y in (.17, .135): B.anel(.041, .007, D(det), 0, y, 0).parent = g
    return g


def galao():
    return B.grupo(T(B.torno([(.02, 0), (.15, 0), (.165, .02), (.165, .13), (.152, .145), (.165, .16), (.165, .27), (.14, .34), (.05, .38), (.045, .43), (.02, .43)], D("#5DB6E4", .2, .3))), T(B.cil(.055, .055, .05, D("#FFFFFF"), 0, .445, 0), .009),
                   B.cil(.1675, .1675, .08, D("#FFFDF6"), 0, .215, 0))


def cadeira(cor="#F6C445"):
    md, c = D("#A8683F"), D(cor)
    g = [T(B.bloco(.5, .06, .46, c, 0, .45, 0, .028), .010)]
    for x in (-.21, .21): g += [T(B.cil(.022, .018, .44, md, x, .22, z), .008) for z in (-.19, .19)] + [T(B.cil(.021, .021, .52, md, x, .7, -.2), .008)]
    return B.grupo(*g, T(B.bloco(.5, .15, .045, c, 0, .87, -.2, .022), .010), T(B.bloco(.44, .08, .035, c, 0, .67, -.2, .016), .008))


def tapetinho(cor="#7B62C9"):
    return B.grupo(T(B.bloco(1.75, .03, .66, D(cor), 0, .016, 0, .014), .009), *(B.bloco(.03, .004, .62, D("#B7A5F0"), x, .032, 0, .001) for x in (-.72, .72)))


def haltere(cor="#3B3A4A"):
    p = [_deita(B.cil(.022, .022, .34, D("#9AA1B2")))] + [_deita(T(B.cil(r, r, .042, D(cor, .3, .2)), .010)) for _ in (0, 1) for r in (.095, .078)]
    for o, x in zip(p[1:], (.11, .155, -.11, -.155)): o.location.x = x
    for o in p: o.location.y = .095
    return B.grupo(*p)


def kettlebell(cor="#3B3A4A"):
    return B.grupo(T(B.esfera(.125, D(cor, .3, .2), 0, .115, 0, (1, .94, 1))), T(B.anel(.068, .021, D(cor, .3, .2), 0, .265, 0, "xy"), .009))


def seta(cor="#F2664B"):
    return T(B.extruda([(-.11, .3), (.11, .3), (.11, .02), (.27, .02), (0, -.32), (-.27, .02), (-.11, .02)][::-1], .1, D(cor)), .018)


class Dor:
    """Clarao vermelho e estilhacos pulsando em volta de um ponto do corpo, sempre virados para a camera."""
    def __init__(s, n=9, t=1.):
        s.n, s.t, s.x = n, t, Arte(1000, 1000, 1.)
        s.f = s.x.elipse(500, 500, 1, 1, "#FF6B3D").vira(); s.f.visible_shadow = False
        s.h, s.b = B.plano(1, 1, B.halo("#F5230F")), B.plano(1, 1, B.halo("#FFD08A"))
        s.h.visible_shadow = s.b.visible_shadow = False; s.o = B.grupo(s.f, s.h, s.b)

    def poe(s, p, t, f, cam):
        for o in (s.f, s.h, s.b): o.hide_render = f < .01
        if f < .01: return
        z = Vector(p); c = cam.matrix_local
        s.o.matrix_local = Matrix.Translation(z + (c.translation - z).normalized() * .34) @ c.to_3x3().to_4x4() @ Matrix.Scale(s.t, 4)
        q = math.floor(t * 10); r = dado(q * 13 + 7); bate = .5 + .5 * math.sin(t * 17)
        for i in range(s.n):
            a = i / s.n * math.tau + (r.random() - .5) * .30; d, e = 172 + r.random() * 36 + 26 * bate, prende(f) * (95 + r.random() * 95); w = 17 + r.random() * 8
            u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); c0 = np.array([500., 500.]) + u * d
            m = np.array([c0 - v * w * .35, c0 + u * e * .55 - v * w, c0 + u * e * .50 + v * w * .1, c0 + u * e, c0 + u * e * .42 + v * w * 1.05, c0 + u * e * .46 - v * w * .05])
            s.x.quebrada([*m, m[0]], 19, B.TINTA)
            for k in ((0, 1, 2, 5), (5, 2, 3, 4)): s.x.poli(m[list(k)], ("#FFD04A", "#FF8A3D")[i % 2], k[0] == 0)
        s.x.vira(s.f)
        k = (.62 + .07 * bate) * prende(f * 1.1); s.h.scale = (k,) * 3; s.b.scale = (k * .34,) * 3; s.h.location.z, s.b.location.z = -.02, -.01


class Confete:
    """Papel picado que sobe e cai a partir de t = 0."""
    def __init__(s, n=70, cores=("#D9582F", "#EDB03A", "#2F7A78", "#FFF4DC"), sem=21):
        r = dado(sem); s.n = n
        s.d = np.array([((r.random() - .5) * 2.6, 2.6 + r.random() * 2.2, (r.random() - .3) * 1.5, r.random() * 7, 3 + r.random() * 6) for _ in range(n)])
        s.o = B.malha(np.zeros((n * 4, 3)), [range(i * 4, i * 4 + 4) for i in range(n)], B.chapado(), liso=False)
        c = np.repeat(np.array([[*B.linear(cores[i % len(cores)]), 1] for i in range(n)], np.float32), 1, 0)
        s.o.data.attributes.new("cor", "FLOAT_COLOR", "FACE").data.foreach_set("color", c.ravel())

    def poe(s, t, x=0, y=1, z=0):
        s.o.hide_render = not 0 < t < 5
        if s.o.hide_render: return
        vx, vy, vz, f, w = s.d.T; ar = (1 - math.exp(-1.5 * t)) / 1.5
        c = np.stack([x + vx * ar + np.sin(t * 2 + f) * .08, np.maximum(.01, y + vy * ar - .63 * t * t), z + vz * ar], 1)
        a, b = f + t * w, t * w * .7
        u = np.stack([np.cos(b), np.sin(b) * np.sin(a), -np.sin(b) * np.cos(a)], 1) * .024; v = np.stack([0 * a, np.cos(a), np.sin(a)], 1) * .015
        s.o.data.vertices.foreach_set("co", np.stack([c - u - v, c + u - v, c + u + v, c - u + v], 1).astype(np.float32).ravel()); s.o.data.update()


# ---------- mobilia ----------
def vaso(alt=.9, sem=3, cor="#E2703A"):
    r = dado(sem)
    g = B.grupo(B.cil(.17, .125, .26, F(cor), 0, .13, 0), B.cil(.185, .185, .05, F(cor), 0, .26, 0), B.cil(.155, .155, .02, F("#4A2D24"), 0, .28, 0))
    for i in range(13):
        k, V = .3 + r.random() * .55, []
        for j in range(13):
            u = j / 12; l = .085 * 2 * u * (1 - u) * 1.15 * (1.35 - .5 * u)
            V += [(s * l, u, u * u * k + abs(s) * l * .6) for s in (-1, 0, 1)]
        o = B.malha(V, [(a, a + 1, a + 4, a + 3) for j in range(12) for a in (j * 3, j * 3 + 1)], F(("#2F7D55", "#4A9A62", "#246548")[i % 3]), 0, .27, 0)
        B.poe(o, 0, .27, 0, i * 2.4, alt * (.55 + r.random() * .4)); o.parent = g
    return g


def janela(cor="#FFF6E2", cort="#D9582F"):
    x = Arte(512, 640, 1.12)
    for i in range(16): x.poli([(0, i * 40), (512, i * 40), (512, i * 40 + 41), (0, i * 40 + 41)], B.mescla("#FFFFFF", "#FFF9E6", i / 15), i == 0)
    for a, b, rx, ry, c in ((130, 650, 300, 190, "#C5E08A"), (430, 670, 270, 170, "#A5CF6E")): x.poli(corta(elip(a, b, rx, ry, 60), 0, 0, 512, 640), c)
    g = B.grupo(x.vira(z=.0)); m = F(cor)
    for l, a, p, q in ((1.28, .09, 0, .72), (1.28, .09, 0, -.72), (.09, 1.5, -.59, 0), (.09, 1.5, .59, 0), (.05, 1.4, 0, 0), (1.12, .05, 0, .10)): B.bloco(l, a, .08, m, p, q, .03, .015).parent = g
    B.bloco(1.46, .07, .22, m, 0, -.78, .08, .02).parent = g
    md = F("#8A5230"); _deita(B.cil(.022, .022, 2.2, md, 0, 1.02, .16)).parent = g
    for s in (-1, 1):
        B.esfera(.05, md, s * 1.11, 1.02, .16).parent = g
        V, nx, ny = [], 72, 20
        for j in range(ny + 1):
            for i in range(nx + 1):
                a, u = (i / nx - .5) * .44, j / ny; k = 1.06 - .10 * u
                V.append((a * k, u * 2.06 - 1.04, math.sin(a * 78) * .042 * (1.15 - .4 * u)))
        B.malha(V, [(j * 73 + i, j * 73 + i + 1, j * 73 + i + 74, j * 73 + i + 73) for j in range(ny) for i in range(nx)], F(cort), s * .74, 0, .16).parent = g
    return g


def quadro(l, a, tipo, cores):
    x = Arte(500, 500 * a / l, l - .04); w, h = x.l, x.a
    x.ret(0, 0, w, h, 4, cores[0]).ret(w * .08, h * .06, w * .84, h * .88, 4, "#FFF9EC")
    if tipo == "folha":
        x.risco(curva((w * .5, h * .86), (w * .44, h * .5), (w * .52, h * .18)), w * .025, cores[1])
        for i in range(6):
            for s in (-1, 1): x.poli(np.array([(math.cos(b) * .05 * w * math.cos(s * .95) - (math.sin(b) - 1) * -.13 * w * -math.sin(s * .95), math.cos(b) * .05 * w * math.sin(s * .95) + (math.sin(b) - 1) * .13 * w * math.cos(s * .95)) for b in np.linspace(0, math.tau, 24, False)]) + (w * .49, h * (.74 - i * .1)), cores[1])
    else:
        x.elipse(w * .5, h * .4, w * .24, w * .24, cores[1])
        x.poli(np.concatenate([[(w * .08, h * .94)], curva((w * .08, h * .68), (w * .35, h * .5), (w * .55, h * .68)), curva((w * .55, h * .68), (w * .75, h * .8), (w * .92, h * .62))[1:], [(w * .92, h * .94)]]), cores[2])
    return B.grupo(B.bloco(l, a, .03, F("#7A4B34"), r=.01), x.vira(z=.017))


def abajur(cor="#FFF4DC", pe="#D9582F", t=1.):
    b = F(pe)
    return B.poe(B.grupo(B.torno([(.02, 0), (.085, 0), (.085, .02), (.03, .04), (.055, .10), (.06, .15), (.02, .21), (.016, .27)], b), B.torno([(.17, 0), (.10, .22)], F(cor, brilho=.55), 0, .24, 0, tampa=False)), s=t)


def _listras(n, cores):
    a, b = cores.split()
    x = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", saida=3)).node.outputs[0]
    f = n.conta("ABSOLUTE", n.conta("SUBTRACT", n.conta("FRACT", n.conta("MULTIPLY", x, 2.6)), .5))
    return n.mistura(n("ShaderNodeMapRange", f, .405, .415, 0., 1.), B.aquarela(n, a, .6, 2.), B.linear(b))


def cama(c1, c2):
    """Cama de casal de lado, com colcha de listra fina e barra clara."""
    md, br = F("#A9602F"), F("#FFF8EA")
    g = B.grupo(B.bloco(2.5, .22, 1.5, md, 0, .20, 0, .035), B.bloco(.10, 1.05, 1.56, md, 1.27, .52, 0, .05), B.bloco(2.4, .22, 1.42, br, 0, .40, 0, .08),
                B.bloco(1.86, .16, 1.50, F(f"{c1} {c2}", .95, _listras), -.24, .455, 0, .07), B.bloco(.20, .175, 1.51, br, .60, .455, 0, .07), B.bloco(1.86, .07, 1.53, br, -.24, .335, 0, .03))
    for x in (-1.15, 1.15):
        for z in (-.62, .62): B.bloco(.10, .12, .10, md, x, .06, z, .02).parent = g
    for z in (-.36, .36):
        t = B.esfera(.32, br, .95, .58, z, (.62, .32, .98)); t.rotation_euler.z = .24; t.parent = g
    return g


def sofa(cor="#D9582F", a1="#FFF4DC", a2="#E8A93A"):
    m = F(cor); g = B.grupo(B.bloco(2.3, .28, .86, m, 0, .27, 0, .08), B.bloco(2.3, .78, .28, m, 0, .54, -.32, .12))
    for s in (-1, 1):
        for o in (B.bloco(.26, .58, .88, m, s * 1.12, .38, .02, .12), B.bloco(.96, .20, .66, m, s * .49, .47, .08, .085), B.bloco(.96, .44, .20, m, s * .49, .74, -.16, .09), *(B.cil(.03, .02, .14, F("#6B4028"), s * 1.0, .07, z) for z in (-.28, .3))): o.parent = g
    for c, x, r in ((a1, -.76, .14), (a2, .80, -.18)):
        t = B.bloco(.42, .42, .16, F(c), x, .76, .02, .075); t.rotation_euler = (-.3, 0, r); t.parent = g
    return g


def arvore(sem=1, cor="#4FA35A"):
    r = dado(sem * 91 + 3); q = lambda: r.random() - .5
    return B.grupo(B.cil(.07, .11, 1.1, F("#8A5A3C"), 0, .5, 0), B.esferas([(q() * .85, 1.35 + (q() + .1) * .75, q() * .7, .3 + r.random() * .2) for _ in range(11)], F(cor), 20))


def nuvem(sem=1):
    r = dado(sem * 57 + 1); u = [i / 8 - .5 for i in range(9)]
    o = B.esferas([(a * 1.9, r.random() * .16, (r.random() - .5) * .3, (.34 + r.random() * .16) * (1 - abs(a) * .9)) for a in u], F("#FFFFFF", brilho=.35), 22); o.visible_shadow = False
    return o
