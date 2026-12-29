"""Uma funcao por cena do roteiro (o nome e o "id" do projeto.json).
c.w('palavra') devolve o instante em que ela e dita: prenda gestos, camera e sons nele e a cena se ajusta a qualquer voz.
Cada acao tem tres tempos: prepara (vai para o lado contrario), estoura, assenta. quadra() posiciona a camera pelo tamanho da personagem."""
import math
from blender import objetos as O
from blender.arte import POSES, corta, elip, letras
from blender.base import mescla
from blender.boneco import atua, p
from blender.util import mix, onda, passo, prende, quadra, salto, vento

SENTADA = dict(quadril=.60, qz=-.20, peE=[-.10, 0, .20], peD=[.12, 0, .16], maoE=[-.27, .56, .02], maoD=[.27, .56, .02], punho=[.15, .15])
COSTAS = [-.10, .76, -.20]


def poe_marca(c, o, t, em, y, some=9e9, gira=0., fase=0):
    """Sinal desenhado no ar (! ou ?), que salta e respira."""
    c.move(o, y=y + .02 * vento(t, 34 + fase), rz=gira + .05 * vento(t, 30 + fase), t=salto(t, em, .4) * (1 - passo(t, some, .2)))


def meia(c):
    h, pega, trava, lomb = c.heroi, c.w("pegar", .3), c.w("travou", .8), c.w("lombar", .65)
    c.poe(O.meia(), .52, 0, .95, .5, 1.25); raios = O.Dor(); ex = c.poe(O.letreiro("!", c.cores["cor2"], .62), -.62, 2.2, -.2)
    pose = [(-9, p("feliz", x=-.18, z=.55, giro=.75, cabX=.12, cabZ=-.08, maoE=[-.24, .60, .10], maoD=[.24, .64, .10], rosto=dict(boca=0))),
            (c.de + .12, p("calma", quadril=.655, inclina=-.10, cabX=.30, maoD=[.26, .82, .20], rosto=dict(px=.4, py=.5)), .35),
            (max(c.de + .40, c.w("abaixar", .15) - .10), p("foco", quadril=.55, qz=-.20, inclina=1.42, cabX=-.10, maoD=[.12, .12, .50], maoE=[-.20, .42, .16], peE=[-.10, 0, -.06], peD=[.11, 0, .14], punho=[.3, 0], rosto=dict(px=.3, py=.4)), 1.0),
            (lomb - .05, p(inclina=1.50, quadril=.53, maoD=[.10, .07, .54], cabX=-.02, rosto=dict(boca=.12)), .5),
            (trava - .06, p("dor", estica=-.10, inclina=1.30, punho=[.9, .9], rosto=dict(suor=0)), .12),
            (trava + .05, p("susto", estica=.07, quadril=.65, qz=.02, inclina=-.34, lado=.10, cabX=-.38, cabZ=.10, maoE=COSTAS, maoD=[.52, 1.16, .30], punho=[.5, 0], peD=[.20, .20, .10], peE=[-.08, 0, 0], treme=1), .34),
            (trava + .62, p("dor", estica=0, quadril=.58, qz=-.10, inclina=.62, lado=-.05, cabX=-.30, cabZ=-.12, maoE=COSTAS, maoD=[.40, .74, .42], punho=[.6, .05], peD=[.17, 0, .12], treme=.45), .42)]
    def quadro(t, fala):
        h.poe(atua(t, pose), t); raios.poe(h.no_mundo("lombar"), t, salto(t, trava, .25), c.cam); poe_marca(c, ex, t, trava + .02, 2.25, trava + .75, .10)
    return dict(cenario="quarto", quadro=quadro, tremor=lambda t: .05 * math.exp(-(t - trava) * 7) if t > trava else 0,
                camera=[(c.de, *quadra(.05, .5, .41, .70, -.10)), (pega, *quadra(.12, .5, .42, .69, -.04)), (trava - .05, *quadra(.16, .5, .45, .69, .02)), (trava + .16, *quadra(-.02, .5, .52, .735, .07)), (c.ate, *quadra(-.08, .5, .56, .74, .12))],
                sons=[(pega + .1, "pano", .5), (trava, "travou"), (trava, "peso", .8)])


def pergunta(c):
    v, a, raios = c.w("você", .7), c.w("aconteceu", .4), O.Dor(); q = c.poe(O.letreiro("?", c.cores["cor2"], .5), .50, 1.95, .5)
    pose = [(-9, p("dor", x=-.18, z=.55, giro=.60, quadril=.58, qz=-.10, inclina=.62, cabX=-.30, cabZ=-.12, maoE=COSTAS, maoD=[.40, .74, .42], punho=[.6, .05], peD=[.17, 0, .12], peE=[-.08, 0, 0])),
            (c.de - .02, p("medo", giro=.25, inclina=.34, cabX=-.24, cabY=-.12, quadril=.61, qz=-.05, rosto=dict(redondo=1, boca=.35)), .45), (a, p(cabZ=.12, maoD=[.38, .92, .40], punho=[.5, .05]), .45), (v, p("cansada", cabZ=-.12, cabX=-.20, maoD=[.24, 1.0, .50], punho=[.5, .30], rosto=dict(sobra=.5, suor=1)), .4)]
    def quadro(t, fala):
        c.heroi.poe(atua(t, pose), t, fala * .55); raios.poe(c.heroi.no_mundo("lombar"), t, .85, c.cam); poe_marca(c, q, t, v - .05, 1.86, gira=-.14)
    return dict(cenario="quarto", lente=.03, quadro=quadro, sons=[(v, "pop", .5)], camera=[(c.de, *quadra(-.08, .5, .56, .74, .12)), (c.ate, *quadra(-.06, .5, .72, .89, .20, .10))])


def medo(c):
    passa, mas, med, fica = c.w("passa", .3), c.w("mas", .5), c.w("medo", .6), c.w("fica", .75)
    c.poe(O.meia(), .62, 0, 1.35, 2.2, 1.25)
    pose = [(-9, p("cansada", **SENTADA, x=.05, z=-.42, giro=.45, inclina=.34, cabX=.12)),
            (passa - .30, p("riso", inclina=-.10, cabX=-.18, cabZ=.10, maoE=[-.40, .54, -.10], maoD=[.40, .54, -.10], estica=.02), .55),
            (mas - .05, p("triste", cabX=.05, cabZ=0, inclina=.10, estica=0, maoE=[-.24, .56, .1], maoD=[.24, .56, .1]), .35),
            (med - .02, p("medo", inclina=.42, cabX=-.22, cabY=.25, maoE=[.05, .98, .26], maoD=[-.05, .92, .28], punho=[.6, .6], peE=[-.05, .0, .10], peD=[.05, 0, .10], abre=-.3, treme=.35), .45),
            (fica + .30, p(cabY=-.35, cabX=.02, rosto=dict(px=-.5)), .7)]
    esc = lambda t: passo(t, mas, .8)
    return dict(cenario="quarto", quadro=lambda t, fala: c.heroi.poe(atua(t, pose), t), sons=[(passa, "plim", .5)], clima=lambda t: (1 - .36 * esc(t), .38 * esc(t)),
                camera=[(c.de, *quadra(.10, -.4, .42, .70, -.16)), (mas, *quadra(.10, -.4, .44, .70, -.06)), (c.ate, *quadra(.08, -.4, .54, .74, .08, .24))])


def levanta(c):
    l, d, raios = c.w("levanta", .15), c.w("devagar", .6), O.Dor(7, .8)
    pose = [(-9, p("cansada", **SENTADA, x=.05, z=-.42, giro=.55, inclina=.30)),
            (l - .15, p("foco", inclina=.95, cabX=-.30, maoE=[-.20, .52, .16], maoD=[.20, .50, .20], punho=[.5, .5], rosto=dict(sorriso=-.5)), .45),
            (l + .35, p("dor", quadril=.55, qz=-.08, inclina=.98, cabX=-.45, maoE=COSTAS, maoD=[.24, .46, .26], treme=.4, peE=[-.10, 0, .10], peD=[.12, 0, .12]), .5),
            (d, p("cansada", quadril=.59, qz=-.04, z=-.18, inclina=.60, cabX=-.28, maoD=[.34, .62, .30], treme=0, rosto=dict(suor=1)), 1.1)]
    def quadro(t, fala):
        c.heroi.poe(atua(t, pose), t); raios.poe(c.heroi.no_mundo("lombar"), t, .9 * salto(t, l + .30, .3) * (1 - .55 * passo(t, d + .4, .5)), c.cam)
    return dict(cenario="quarto", quadro=quadro, sons=[(d + .5, "passo", .5)], camera=[(c.de, *quadra(.10, -.3, .43, .71, -.28)), (c.ate, *quadra(.08, -.2, .49, .73, -.10))])


def peso(c):
    ev, pe, pen, du, ab = c.w("evita", .02), c.w("peso", .2), c.w("pensa", .4), c.w("duas", .5), c.w("abaixar", .85)
    g = c.poe(O.galao(), .52, 0, .85, .3, 1.15)
    q = [(c.poe(O.letreiro("?", c.cores["cor2"], .42), -.42, 2.0, .1), pen + .1, 2.02, .16), (c.poe(O.letreiro("?", c.cores["cor1"], .58), .30, 2.12, .1), du + .12, 2.16, -.14)]
    pose = [(-9, p("foco", x=-.14, z=.45, giro=.80, inclina=.95, quadril=.58, qz=-.12, maoE=[-.06, .50, .48], maoD=[.20, .50, .50], cabX=-.10, punho=[.3, .3])),
            (pe - .25, p("susto", giro=.45, inclina=-.24, quadril=.64, qz=-.03, cabX=-.10, cabY=.20, maoE=[-.36, 1.16, .26], maoD=[.36, 1.16, .30], punho=[0, 0], estica=.04, peE=[-.16, 0, -.10], rosto=dict(boca=.6)), .42),
            (pen - .15, p("duvida", giro=.10, inclina=.05, cabX=-.14, cabY=.20, cabZ=.18, estica=0, maoE=[-.02, .82, .20], maoD=[.07, 1.03, .32], punho=[.75, .7], rosto=dict(px=.6, py=-.5)), .5),
            (du + .1, p(cabZ=-.18, cabY=-.30, lado=-.06, rosto=dict(px=-.6, py=-.4)), .45),
            (ab - .40, p("medo", giro=.55, cabX=.30, cabY=.05, cabZ=0, lado=0, inclina=.30, maoE=COSTAS, maoD=[.34, .80, .30], punho=[.5, 0], rosto=dict(py=.6, px=.3)), .5)]
    def quadro(t, fala):
        c.heroi.poe(atua(t, pose), t); c.move(g, rz=.12 * onda(t, 2.4) * math.exp(-max(0, t - pe + .2) * 3))
        for i, (o, em, y, r) in enumerate(q): poe_marca(c, o, t, em, y, ab - .1, r, i)
    return dict(cenario="sala", quadro=quadro, sons=[(ev + .15, "peso", .6), (pen + .1, "pop", .8), (du + .12, "pop")],
                camera=[(c.de, *quadra(.14, .5, .41, .69, .14)), (pe + .3, *quadra(.12, .5, .42, .69, .06)), (ab, *quadra(.06, .5, .46, .71, -.06)), (c.ate, *quadra(.06, .5, .48, .72, -.10))])


def recaida(c):
    d, te, ex, so, raios = c.w("dói", .1), c.w("tenta", .5), c.w("exercício", .65), c.w("solto", .75), O.Dor()
    cards = [O.videozinho(k, a) for k, a in zip(("#8A5A8C", "#C48A2C", "#4C6C8F", "#A8443A", "#6E7F4A", "#7A5B45"), POSES)]
    pose = [(-9, p("cansada", x=-.02, z=.5, giro=.55, inclina=.25)),
            (d - .05, p("dor", giro=.70, inclina=-.28, estica=.05, quadril=.63, cabX=-.35, maoE=COSTAS, maoD=[.46, 1.0, .30], punho=[.5, .1], peD=[.18, .12, .08], treme=.9), .3),
            (d + .45, p(inclina=.66, estica=0, quadril=.58, qz=-.10, cabX=-.28, maoD=[.36, .70, .40], peD=[.16, 0, .10], treme=.3), .4),
            (te - .15, p("duvida", giro=.10, inclina=0, quadril=.62, qz=0, cabX=-.06, cabY=.2, treme=0, maoE=[-.52, 1.05, .1], maoD=[.52, 1.05, .1], punho=[0, 0], rosto=dict(px=.5)), .45),
            (ex - .05, p("cansada", lado=.34, maoE=[-.30, 1.56, .08], maoD=[.50, .66, .1], peE=[-.40, .22, .02], cabY=-.3, rosto=dict(suor=1)), .42),
            (so, p("medo", lado=-.38, maoE=[-.52, .70, .1], maoD=[.30, 1.56, .08], peE=[-.10, 0, 0], peD=[.42, .28, .02], cabZ=.16, cabY=.3), .42)]
    def quadro(t, fala):
        c.heroi.poe({**atua(t, pose), "balanca": math.sin((t - te) * 7) * passo(t, te, .4) * .05}, t); raios.poe(c.heroi.no_mundo("lombar"), t, salto(t, d, .25) * (1 - passo(t, te - .1, .3)), c.cam)
        for i, o in enumerate(cards):
            a = math.pi * (-.10 + .24 * i) + .30 * math.sin((t - te) * 1.7)  # arco em volta da cabeca, sem cobrir o rosto
            c.move(o, math.cos(a) * .88, 1.36 + .84 * math.sin(a) + .05 * vento(t, 40 + i), .15 + .1 * (i % 2), 0, .35 * vento(t, 45 + i), .22 * vento(t, 50 + i), salto(t, te - .1 + i * .10, .5) * .95)
    return dict(cenario="sala", quadro=quadro, sons=[(d, "travou", .7), *((te - .1 + i * .11, "pop", .6) for i in (0, 2, 4))], tremor=lambda t: .03 * math.exp(-(t - d) * 6) if t > d else 0,
                camera=[(c.de, *quadra(0, .5, .46, .71, .10)), (d + .3, *quadra(-.02, .5, .54, .75, .06)), (te, *quadra(0, .5, .42, .71, 0)), (c.ate, *quadra(0, .5, .41, .72, -.10))])


def sequencia(c):
    sq, si, pl, ac = c.w("sequência", .4), c.w("simples", .5), c.w("play", .75), c.w("acompanhar", .85)
    f = c.poe(O.celular(), .42, 1.02, .1, -.2); k3, k2, k1, bege, cor = c.cores["cor3"], c.cores["cor2"], c.cores["cor1"], "#F1E7DA", c.cores["cor3"]
    velhas = ("#8A5A8C", "#C48A2C", "#4C6C8F", "#A8443A", "#6E7F4A"); cards = [O.videozinho(k, a) for k, a in zip(velhas, POSES)]
    ini = c.de + .10; chega = lambda i: sq - .15 + i * .15
    def tela(t):
        def pinta(x):
            l, a = x.l, x.a
            x.ret(14, 14, l - 28, a - 28, 52, "#FFFDF6")
            if t < pl + .3:
                x.texto("Sua sequência", l / 2, 132, 70, "#2A1C22")
                for i in range(5):
                    y, v = 218 + i * a * .1455, passo(t, chega(i) + .42, .25); m = lambda cc, b="#FFFDF6": mescla(b, cc, v)
                    x.ret(46, y, l - 92, a * .127, 30, m(cor, bege))
                    if v > .02:
                        x.picto(POSES[i], 150, y + a * .064, a * .092, m("#FFFFFF", bege)).ret(258, y + a * .036, 250 - i % 2 * 50, 20, 10, m("#FFFFFF", bege)).ret(258, y + a * .074, 170 + i % 2 * 40, 16, 8, m(mescla(cor, "#FFFFFF", .55), bege))
                        e, cx, cy = salto(t, chega(i) + .55, .35), l - 118, y + a * .064
                        if e > .05: x.elipse(cx, cy, 36 * e, 36 * e, k2).quebrada([(cx - 17 * e, cy + 1), (cx - 4 * e, cy + 14 * e), (cx + 18 * e, cy - 13 * e)], 10 * e, "#FFFFFF")
            v = passo(t, pl + .08, .3)
            if v > .01:  # a tela do play abre em circulo
                x.poli(corta(elip(l / 2, a / 2, v * a * .62, n=90), 14, 14, l - 14, a - 14), k3)
                if v > .6:
                    x.elipse(l / 2, a * .44, 270, 270, mescla(k3, "#FFFFFF", .14)).picto("gira" if int((t - pl) / .62) % 2 else "alonga", l / 2, a * .45, 470, "#FFFFFF")
                    x.ret(80, a - 150, l - 160, 16, 8, mescla(k3, "#FFFFFF", .35)).ret(80, a - 150, (l - 160) * prende(.08 + (t - pl) * .2), 16, 8, k2)
            b = passo(t, si, .3) * (1 - passo(t, pl + .1, .15))
            if b > .02:
                r = b * (1 - .14 * math.exp(-((t - pl) / .07) ** 2)); q = 66 * r
                x.elipse(l / 2, a / 2, 172 * r, 172 * r, "#FFFFFF").elipse(l / 2, a / 2, 150 * r, 150 * r, k1).poli([(l / 2 - q * .6, a / 2 - q), (l / 2 - q * .6, a / 2 + q), (l / 2 + q, a / 2)], "#FFFFFF")
        return pinta
    pose = [(-9, p("cansada", x=-.56, z=.55, giro=.30, cabX=.15, maoE=[-.24, .60, .1])),
            (ini + .20, p("susto", giro=.55, inclina=-.16, cabX=-.10, estica=.05, maoE=[-.36, 1.05, .2], maoD=[.34, 1.05, .22], punho=[0, 0], rosto=dict(suor=0, boca=.55, px=.4)), .4),
            (sq + .05, p("feliz", estica=0, inclina=.05, cabX=-.08, cabZ=-.10, maoE=[-.10, .92, .30], maoD=[.12, .92, .30], punho=[.5, .5], rosto=dict(px=.4)), .45),
            (pl - .45, p("feliz", giro=.80, inclina=-.10, maoD=[.20, .92, .10], punho=[.3, .7]), .25),
            (pl - .15, p("riso", giro=1.0, inclina=.28, cabX=-.20, maoD=[.10, 1.02, .58], maoE=[-.27, .62, -.12], punho=[.3, .45]), .3),
            (pl + .38, p("riso", giro=.10, inclina=-.08, cabX=0, cabY=.1, estica=.04, pulo=.05, maoE=[-.46, 1.42, .06], maoD=[.46, 1.42, .06], punho=[.05, .05]), .4),
            (ac + .05, p("feliz", estica=0, pulo=0, inclina=0, lado=-.28, maoE=[-.58, .92, .06], maoD=[.26, 1.58, .10]), .45)]
    def quadro(t, fala):
        e = salto(t, ini, .7); c.move(f, y=1.02 - 1.6 * (1 - e), ry=-.22 + .03 * vento(t, 60), rz=.1 * (1 - e), t=.4 + .6 * e); f.refaz(tela(t))
        for i, o in enumerate(cards):
            v, a, arco = passo(t, chega(i), .5), math.pi * (.98 - .20 * i) + .2 * math.sin((t - c.de) * 1.7), math.sin(passo(t, chega(i), .5) * math.pi)
            c.move(o, mix(math.cos(a) * .80 - .18, .40, v), mix(1.50 + .72 * math.sin(a), 1.5 - i * .27, v) + arco * .22, mix(.15, .2, v) + arco * .35, 0, -.2 * v, (1 - v) * .2 * vento(t, 50 + i), mix(.85, .55, v) if v < .98 else 0)
        c.heroi.poe(atua(t, pose), t)
    return dict(cenario="sala", quadro=quadro, sons=[(ini, "ar", .8), *((chega(i) + .42, "toque", .55) for i in range(5)), (pl, "plim")],
                camera=[(c.de, *quadra(.02, .4, .40, .69, -.12)), (si, *quadra(.02, .4, .42, .69, -.03)), (pl, *quadra(.04, .4, .45, .70, .03)), (c.ate, *quadra(.02, .4, .43, .70, .06))])


def marca(c):
    em = c.w(c.marca["nome"].split()[0], .3) - .08; L = c.poe(nome_no_ar(c), 0, 2.62, -.1); cf = O.Confete()
    pose = [(-9, p("feliz", z=.6, x=-.75, giro=1.2, maoE=[-.24, .72, .24], maoD=[.24, .72, -.2])), (c.de, p(x=0, giro=.15), max(.5, em - c.de)), (em - .16, p(estica=-.12, quadril=.56, maoE=[-.30, .60, -.1], maoD=[.30, .60, -.1]), .16),
            (em, p("riso", estica=.06, quadril=.66, cabX=-.12, maoE=[-.40, 1.46, .06], maoD=[.40, 1.46, .06], punho=[0, 0]), .4), (em + .8, p("feliz", estica=0, maoE=[-.50, 1.22, .1], maoD=[.50, 1.22, .1]), .7)]
    def quadro(t, fala):
        c.move(L, rz=.05 * (1 - salto(t, em, .9)), t=salto(t, em, .6)); cf.poe(t - em, 0, 1.3, .2); a = passo(t, em - .3, .25); w = onda(t, 2.2)
        q = atua(t, pose); anda = dict(peE=[-.08, .10 * max(0, w), .16 * onda(t, 2.2, 1.57)], peD=[.08, .10 * max(0, -w), -.16 * onda(t, 2.2, 1.57)])
        c.heroi.poe({**q, **{k: [mix(x, y, a) for x, y in zip(v, q[k])] for k, v in anda.items()}, "pulo": .22 * max(0, math.sin(math.pi * prende((t - em) / .45)))}, t)
    return dict(cenario="fora", quadro=quadro, sons=[(em, "brilho")], camera=[(c.de, *quadra(0, .6, .40, .705, .10, .06)), (c.ate, *quadra(0, .6, .37, .72, -.04, .04))])


def rotina(c):
    ci, se, tr, sm = c.w("cinco", .1), c.w("sete", .2), c.w("três", .55), c.w("semana", .85)
    bol = [O.bolacha(c.cores["cor3"] if i < 5 else c.cores["cor1"], POSES[i % 6]) for i in range(7)]; em, dias = [tr + .05, tr + (sm - tr) * .5, sm], [0, 2, 4]; cal = c.poe(O.Cartao(1.55, .60, px=1100, fundo="#FFFDF6", canto=.05), 0, 2.4, .1)
    def folha(t):
        def pinta(x):
            for i, d in enumerate("STQQSSD"):
                cx = 92 + i * 152.6; x.texto(d, cx, 126, 82, "#2A1C22").ret(cx - 60, 176, 120, 190, 28, "#EFE4D3"); v = salto(t, em[dias.index(i)], .4) if i in dias else 0
                if v > .02: x.ret(cx - 60 * v, 271 - 95 * v, 120 * v, 190 * v, 28 * v, c.cores["cor3"]).quebrada([(cx - 30 * v, 271 + 4 * v), (cx - 8 * v, 271 + 30 * v), (cx + 34 * v, 271 - 28 * v)], 20 * v, "#FFFFFF")
        return pinta
    pose = [(-9, p("feliz", z=.6, maoE=[-.5, 1.0, .1], maoD=[.5, 1.0, .1], punho=[.05, .05]))]; a, i = c.de + .1, 0
    while a < c.ate:
        l = -1 if i % 2 else 1
        pose.append((a, p("riso" if i % 2 else "feliz", lado=.40 * l, maoE=[-.52, .62, .08] if l < 0 else [-.22, 1.64, .10], maoD=[.22, 1.64, .10] if l < 0 else [.52, .62, .08], peE=[-.20, 0, 0], peD=[.20, 0, 0], quadril=.59, estica=.02), .62)); a += .66; i += 1
    pose.append((sm + .05, p("riso", lado=0, quadril=.65, maoE=[-.42, 1.34, .08], maoD=[.42, 1.34, .08]), .45))
    def quadro(t, fala):
        some = passo(t, tr - .3, .35)
        for i, o in enumerate(bol):
            a = math.pi * (1 - i / 6); c.move(o, math.cos(a) * .86, 1.72 + math.sin(a) * .72 + .02 * vento(t, 70 + i), .2, rz=.07 * vento(t, 80 + i), t=1.1 * salto(t, ci - .1 + i * .07 if i < 5 else se + (i - 5) * .12, .45) * (1 - some))
        e = salto(t, tr - .15, .6); c.move(cal, y=2.45 + .4 * (1 - e) + .015 * vento(t, 90), rz=.03 * vento(t, 91), t=e); cal.refaz(folha(t)); c.heroi.poe(atua(t, pose), t)
    return dict(cenario="fora", quadro=quadro, sons=[*((ci - .1 + i * .07, "pop", .5) for i in (0, 2, 4)), *((t, "certo") for t in em)],
                camera=[(c.de, *quadra(0, .6, .40, .71, -.12, .06)), (tr, *quadra(0, .6, .41, .71, 0, .06)), (c.ate, *quadra(0, .6, .43, .715, .08, .06))])


def cama(c):
    def quadro(t, fala):
        u = .5 - .5 * math.cos((t - c.de) * 4.2)
        c.heroi.poe(p("riso", x=-.02, z=-1.0, y=.46, giro=-math.pi / 2, reto=1, inclina=-1.42, segue=1, cabX=.50, cabY=.45, quadril=.18, peE=[-.09, mix(.03, .34, u), mix(.36, .30, u)], peD=[.09, .02, .40], peInc=-.1, maoE=[-.17, mix(.30, .52, u), mix(.10, .20, u)], maoD=[.20, .12, -.05], punho=[.3, .3]), t)
    return dict(cenario="quarto", quadro=quadro, sons=[(c.de, "toque", .5)], camera=[(c.de, *quadra(.26, -1.0, .50, .66, -.10, .24)), (c.ate, *quadra(.28, -1.0, .54, .66, .02, .24))])


def cadeira(c):
    c.poe(O.cadeira(c.cores["cor2"]), -.02, 0, .35, .60)
    pose = [(-9, p("feliz", x=0, z=.37, giro=.60, quadril=.58, qz=0, peE=[-.12, 0, .38], peD=[.13, 0, .34], maoE=[-.5, 1.0, .1], maoD=[.5, 1.0, .1], punho=[0, 0], cabY=-.25)), (c.de - .05, p("riso", lado=.26, estica=.03, maoE=[-.30, 1.56, .10], maoD=[.62, 1.02, .10]), .45), (c.de + .5, p("riso", lado=-.26, maoE=[-.62, 1.02, .10], maoD=[.30, 1.56, .10]), .5)]
    return dict(cenario="sala", quadro=lambda t, fala: c.heroi.poe(atua(t, pose), t), sons=[(c.de, "toque", .5)], camera=[(c.de, *quadra(.04, .4, .44, .70, .16)), (c.ate, *quadra(.04, .4, .48, .71, .04))])


def tapete(c):
    sem, ap = c.w("sem", .7), c.w("aparelho", .8); c.poe(O.tapetinho(c.cores["cor1"]), .02, .02, .75, -.10, 1.05)
    cois = [(c.poe(o, x, 0, z, r, 1.25), x, l) for o, x, z, l, r in ((O.haltere(), .78, 1.35, 1, 0), (O.haltere(), .50, 1.75, 1, .5), (O.kettlebell(), -.82, 1.4, -1, 0))]
    pose = [(-9, p("feliz", x=-.16, z=.75, giro=1.05, quadril=.17, qz=-.2, inclina=.2, segue=.2, peInc=-.9, peE=[-.14, .04, .42], peD=[.14, .04, .44], maoE=[-.2, .32, .3], maoD=[.2, .32, .32], punho=[.1, .1], cabY=-.5)),
            (c.de + .1, p("riso", inclina=.62, cabX=-.2, maoE=[-.13, .20, .42], maoD=[.13, .20, .44]), .7), (c.de + .95, p("feliz", inclina=.10, maoE=[-.2, .34, .26], maoD=[.2, .34, .28]), .6),
            (sem - .25, p("duvida", giro=.55, cabY=-.30, inclina=0, maoE=[-.46, .74, .20], maoD=[.46, .74, .20], punho=[0, 0]), .4), (ap - .05, p("riso", maoE=[-.56, .60, .12], maoD=[.56, .60, .12], cabX=-.12, estica=.04), .4)]
    def quadro(t, fala):
        c.heroi.poe(atua(t, pose), t)
        for i, (o, x, l) in enumerate(cois): v = passo(t, ap - .1 + i * .05, .55); c.move(o, x=x + l * v * 2.2, rz=-l * v * (.5 if i == 2 else 0))
    return dict(cenario="sala", quadro=quadro, sons=[(c.de, "toque", .5), (ap, "pano", 1.2)], camera=[(c.de, *quadra(.06, .8, .44, .68, -.18, .20)), (sem, *quadra(.04, .8, .47, .67, -.05, .18)), (c.ate, *quadra(.0, .8, .52, .68, .04, .16))])


def volta(c):
    me, co = c.w("mexer", .4), c.w("confiança", .75); pega = me + .05; m, cf = O.meia(), O.Confete(60)
    pose = [(-9, p("calma", x=-.18, z=.55, giro=.8, cabX=.25)), (c.de + .1, p("feliz", quadril=.52, qz=-.18, inclina=1.45, cabX=-.12, maoD=[.10, .12, .54], maoE=[-.30, .56, -.18], peE=[-.10, 0, -.06], peD=[.11, 0, .14], punho=[.2, .1]), me - c.de - .05),
            (pega, p(punho=[.2, .95], estica=-.06), .12), (pega + .14, p("riso", giro=.10, estica=.06, quadril=.66, qz=0, inclina=-.14, cabX=-.14, maoD=[.34, 1.46, .12], maoE=[-.24, .68, .02], peE=[-.10, 0, 0], peD=[.14, .10, 0]), .55), (pega + .8, p(peD=[.10, 0, 0], estica=0), .3), (co, p("riso", maoE=[-.40, 1.32, .08], punho=[.9, .95], cabZ=.12, lado=.10), .4)]
    def quadro(t, fala):
        c.heroi.poe(atua(t, pose), t)
        if t > pega + .04: c.segura(m, "D", [0, -.15, .035], [0, 1.2, 0]); m.scale = (1.2,) * 3
        else: c.poe(m, .52, 0, .95, .5, 1.25)
        cf.poe(t - co, -.05, 1.35, .3)
    return dict(cenario="quarto", quadro=quadro, sons=[(pega, "toque", .7), (co, "brilho")], camera=[(c.de, *quadra(.06, .5, .41, .69, -.14)), (pega + .1, *quadra(.06, .5, .44, .69, -.02)), (co, *quadra(-.10, .5, .44, .71, .06)), (c.ate, *quadra(-.10, .5, .48, .72, .10))])


def convite(c):
    o, q = c.w("conta", .4), c.w("fez", .8)
    pose = [(-9, p("calma", x=-.10, z=.5, giro=-.1, maoD=[.26, .7, .2])), (c.de + .02, p("feliz", cabZ=.14, inclina=.12, maoD=[.32, 1.16, .34], maoE=[-.26, .70, .02], punho=[.3, .1]), .35), (o, p(cabZ=-.12, lado=-.12, maoE=[-.14, .92, .30], maoD=[.18, .95, .32], punho=[.25, .25]), .4),
            (q - .12, p("riso", giro=.45, lado=.22, inclina=0, cabZ=.12, estica=.03, maoD=[.60, 1.16, .20], maoE=[-.24, .72, .1], punho=[0, 0]), .35)]
    return dict(cenario="quarto", quadro=lambda t, fala: c.heroi.poe(atua(t, pose), t, fala * .8), sons=[(q, "pop", .6)], camera=[(c.de, *quadra(-.08, .5, .50, .715, -.08)), (c.ate, *quadra(-.04, .5, .55, .73, .04))])


def acao(c):
    st, ng, di, tq, ho = c.w("sete", .15), c.w("gostou", .38), c.w("dinheiro", .5), c.w("toque", .68), c.w("hoje", .9)
    pl, cal, seta, cf = c.poe(placa(c, 1.90), 0, 2.44, -.6), O.calendario(c.marca.get("garantia") or "7 dias", c.cores["cor1"]), c.poe(O.seta(c.cores["cor1"]), 0, .3, 3.0), O.Confete(60, sem=5); notas = [O.nota() for _ in range(5)]
    pose = [(-9, p("feliz", z=.35, giro=.12, maoE=[-.24, .66, .14], maoD=[.24, .66, .14])), (c.de + .1, p("riso", cabX=-.10, maoE=[-.44, 1.30, .05], maoD=[.44, 1.30, .05], punho=[0, 0], estica=.03), .45),
            (st - .1, p("feliz", estica=0, giro=-.10, lado=.08, maoE=[-.24, .66, .10], maoD=[.42, 1.12, .24], punho=[.2, .6]), .4),
            (ng - .15, p("duvida", giro=.1, lado=0, cabZ=.18, quadril=.63, maoE=[-.46, .96, .24], maoD=[.46, .96, .24], punho=[0, 0]), .35), (di - .25, p("susto", cabX=-.15, cabZ=0, maoE=[-.20, .98, .36], maoD=[.20, .98, .36], punho=[0, 0], rosto=dict(suor=0, boca=.4)), .3), (di + .35, p("riso", maoE=[-.13, .90, .34], maoD=[.13, .90, .34], punho=[.7, .7]), .4),
            (tq - .10, p("feliz", cabX=.12, inclina=.22, maoE=[-.24, .64, .02], maoD=[.12, .52, .46], punho=[.2, .5], rosto=dict(py=.4)), .35), (ho - .15, p(estica=-.10, quadril=.57, inclina=.1, maoE=[-.3, .6, -.1], maoD=[.3, .6, -.1]), .15), (ho, p("riso", estica=.05, quadril=.66, cabX=-.08, inclina=0, maoE=[-.44, 1.40, .06], maoD=[.44, 1.40, .06], punho=[0, 0]), .45)]
    def quadro(t, fala):
        c.heroi.poe({**atua(t, pose), "pulo": .12 * max(0, math.sin(math.pi * prende((t - ho) / .4)))}, t, fala * .5)
        c.move(pl, y=2.44 + 1.4 * (1 - salto(t, c.de + .02, .7)), rz=.10 * math.exp(-(t - c.de) * 1.6) * math.sin((t - c.de) * 6) + .008 * vento(t, 95))
        c.move(cal, .62, 1.30, .62, 0, -.15, -.08 + .04 * vento(t, 96), salto(t, st - .02, .45) * (1 - passo(t, ng - .15, .2)))
        for i, o in enumerate(notas):
            k = passo(t, di - .30 + i * .09, .55); f = 1 - passo(t, di + .95, .25)
            c.move(o, mix((-.55, .5, -.2, .65, .05)[i], (i - 2) * .045, k), mix(2.5, .98 + abs(i - 2) * -.012, k) + .25 * math.sin(k * math.pi), mix(-.2, .82 + i * .012, k), 0, (1 - k) * 2.6 * (i - 2), mix(1.2 * (i - 2), (2 - i) * .22, k), min(1, k * 6) * f)
        c.move(seta, y=.24 + .05 * math.cos((t - tq) * 7.4), t=salto(t, tq, .5) * .52); cf.poe(t - ho, 0, 1.4, .3)
    return dict(cenario="palco", quadro=quadro, sons=[(c.de + .05, "ar", .7), (st, "plim"), (di, "toque", .6), (tq, "pop"), (ho, "brilho")],
                camera=[(c.de, *quadra(0, .35, .395, .72, .10, .08)), (di, *quadra(0, .35, .42, .72, .02, .08)), (tq, *quadra(0, .35, .405, .72, -.04, .08)), (c.ate, *quadra(0, .35, .42, .72, 0, .08))])


def _linhas(c, x, larg, y, cor=None):
    ps = c.marca["nome"].split(); n = math.ceil(len(ps) / 2); ls = [" ".join(l) for l in (ps[:n], ps[n:]) if l]
    tam = min([190] + [larg / letras(l)[2] for l in ls]); return ls, tam


def nome_no_ar(c):
    """Nome da marca solto no ceu: o logo do projeto ou o nome escrito com contorno."""
    logo = c.logo(1.75, 1.1)
    if logo: return logo
    x = O.Arte(1000, 520, 1.8); ls, tam = _linhas(c, x, 900, 0)
    for i, l in enumerate(ls): x.texto(l, 500, 250 + (i - (len(ls) - 1) / 2) * tam * .88 + tam * .34, tam, "#FFFDF6", traco=.05)
    return x.vira()


def placa(c, larg):
    """Placa pendurada com o logo da marca ou, sem logo, com o nome escrito, e a fila de movimentos."""
    logo = c.logo(larg * .74, larg * .56 * .62)
    def arte(x):
        if not logo:
            ls, tam = _linhas(c, x, x.l * .80, 0); m = x.a * .36
            for i, l in enumerate(ls): x.texto(l, x.l / 2, m + tam * .34 + (i - (len(ls) - 1) / 2) * tam * .86, tam, c.cores["cor3"])
        for i in range(5): cx = x.l * (.26 + .12 * i); x.elipse(cx, x.a * .84, 40, 40, c.cores["cor1"] if i % 2 else c.cores["cor3"]).picto(POSES[i], cx, x.a * .84, 48, "#FFFFFF")
    q = O.Cartao(larg, larg * .56, arte, canto=.05, fundo="#FFFDF6")
    if logo: logo.parent = q.o; logo.location.z = .022; logo.location.y = larg * .055
    for s in (-1, 1): O.T(O.B.cil(.012, .012, 3, O.D(c.cores["cor1"]), s * larg * .36, larg * .28 + 1.5, -.02), .008).parent = q.o
    return q
