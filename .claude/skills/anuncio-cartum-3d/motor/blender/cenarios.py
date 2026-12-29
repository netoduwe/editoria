"""Lugares. Cada um monta a mobilia com as cores do projeto e devolve a luz. Para criar outro, acrescente uma funcao em LUGARES.
Regra de cor: parede clara e calma em cima, cor3 embaixo, cor1 nos tecidos. A cor viva fica para a personagem."""
import math
from . import base as B, objetos as O
from .util import vento

F, poe = B.fosco, B.poe
CREME, MADEIRA, NOGUEIRA = "#FFF4DC", "#C98A4B", "#A9602F"


def _tabuas(n, cor):
    s = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", saida=3)).node
    v = n("ShaderNodeCombineXYZ", s.outputs[2], s.outputs[0], 0.)
    k = n("ShaderNodeTexBrick", v, B.tom(cor, -.22), B.tom(cor, .16), B.tom(cor, -.72), Scale=1., offset=.37)
    for a, b in (("Mortar Size", .005), ("Brick Width", 1.7), ("Row Height", .17), ("Mortar Smooth", .4)): k.node.inputs[a].default_value = b
    veio = n("ShaderNodeTexNoise", n("ShaderNodeVectorMath", v, (1.2, 16., 1.), operation="MULTIPLY"), Scale=2., Detail=4.)
    return n.mistura(n("ShaderNodeMapRange", veio, .42, .72, 0., .5), k, B.tom(cor, -.45))


def _parede(n, cor): return B.aquarela(n, cor, 1.15, .62)


def _ripas(n, cor):
    """Madeira pintada em ripas de pe."""
    x = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", saida=3)).node.outputs[0]
    f = n.conta("ABSOLUTE", n.conta("SUBTRACT", n.conta("FRACT", n.conta("MULTIPLY", x, 4.6)), .5))
    c = B.aquarela(n, cor, .8, 1.9)
    c = n.mistura(n("ShaderNodeMapRange", f, .455, .475, 0., .62), c, B.tom(cor, -.62))
    return n.mistura(n("ShaderNodeMapRange", f, .40, .455, 0., .22), c, B.tom(cor, .5))


def tapete(r, meio, borda, x=0, z=.9):
    g = B.grupo(B.cil(r, r, .016, F(borda, .98), 0, .010, 0, 120), B.cil(r * .84, r * .84, .016, F(CREME, .98), 0, .0125, 0, 120), B.cil(r * .80, r * .80, .016, F(meio, .98), 0, .015, 0, 120))
    return poe(g, x, 0, z)


def comodo(parede, baixo):
    """Sala de tres paredes: pintura manchada em cima, ripas embaixo, frisos creme."""
    rp, pa, rb, h = F(CREME), F(parede, .97, _parede), F(baixo, .8, _ripas), .98
    B.plano(11, 9, F(MADEIRA, .55, _tabuas), 0, 0, 1.6, True)
    B.plano(11, 7, pa, 0, h + 3.5, -2.1); B.plano(11, h, rb, 0, h / 2, -2.09)
    B.bloco(11, .07, .07, rp, 0, h, -2.07, .02); B.bloco(11, .14, .05, rp, 0, .07, -2.07, .015)
    for s in (-1, 1):
        for q in (poe(B.plano(9, 7, pa), s * 3.3, h + 3.5, 1.6, -s * math.pi / 2), poe(B.plano(9, h, rb), s * 3.29, h / 2, 1.6, -s * math.pi / 2)): q.visible_shadow = False  # o sol atravessa a lateral
        B.bloco(.07, .07, 9, rp, s * 3.27, h, 1.6, .02); B.bloco(.05, .14, 9, rp, s * 3.27, .07, 1.6, .015)


def quarto(c):
    comodo(c["parede"], c["cor3"])
    poe(O.cama(c["cor1"], CREME), -.35, 0, -1.22)
    md, gv = F(NOGUEIRA), F("#C67A40")
    poe(B.grupo(B.bloco(.52, .56, .44, md, 0, .30, 0, .03), *(o for y in (.42, .18) for o in (B.bloco(.44, .19, .02, gv, 0, y, .222, .008), B.esfera(.024, F(c["cor2"]), 0, y, .245)))), 1.42, 0, -1.72)
    poe(O.abajur(CREME, c["cor1"]), 1.42, .58, -1.72); poe(O.janela(cort=c["cor1"]), 2.02, 2.02, -2.05); poe(tapete(2.15, B.mescla(c["cor2"], "#F3BE9C", .82), c["cor1"]), 0, 0, 1.0)
    poe(O.quadro(.56, .74, "sol", [NOGUEIRA, c["cor1"], c["cor3"]]), -.62, 2.0, -2.06); poe(O.quadro(.42, .54, "folha", [NOGUEIRA, c["cor3"]]), .10, 2.16, -2.06); poe(O.vaso(1.2, 5, c["cor1"]), -2.35, 0, -1.5)
    return dict(dir=(3.4, 4.6, 3.6), cor="#FFDFAE", forca=2.5, ceu="#FFE9CC")


def sala(c):
    comodo(c["parede"], c["cor1"])
    poe(O.sofa(c["cor3"], CREME, c["cor2"]), .85, 0, -1.45); poe(O.vaso(1.55, 8, c["cor2"]), -1.55, 0, -1.5); poe(O.janela(cort=c["cor3"]), -.95, 2.0, -2.05); poe(tapete(2.15, "#E9BE86", c["cor3"]), 0, 0, 1.0)
    poe(O.quadro(.62, .82, "sol", [NOGUEIRA, c["cor2"], c["cor3"]]), .72, 1.98, -2.06); poe(O.quadro(.40, .52, "folha", [NOGUEIRA, c["cor1"]]), 1.42, 2.16, -2.06)
    poe(B.grupo(B.cil(.16, .17, .03, F("#4A3328"), 0, .015, 0), B.cil(.014, .014, 1.5, F("#4A3328"), 0, .75, 0), poe(O.abajur(CREME, "#4A3328", 1.35), 0, 1.32, 0)), 2.25, 0, -1.6)
    return dict(dir=(-3.4, 4.6, 3.6), cor="#FFE2B4", forca=2.5, ceu="#FFECD2")


def fora(c):
    def ceu(m, n):
        y = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", saida=3)).node.outputs[1]
        a = n.mistura(n("ShaderNodeMapRange", y, 0., 15., 0., 1.), B.linear("#CDEBF2"), B.linear("#3E9BD8"))
        g = n("ShaderNodeTexNoise", n("ShaderNodeTexCoord", saida=3), Scale=.11, Detail=6.)
        n.fim(B._emite(n, n.mistura(n("ShaderNodeMapRange", g, .5, .7, 0., .35), a, B.linear("#EAF6F2"))))
    B.esfera(40, B._mat("ceu", ceu), n=48).visible_shadow = False
    B.plano(60, 60, F("#8CC15A", 1.), 0, 0, 0, True); B.cil(2.0, 2.0, .016, F("#EFD49A", 1.), 0, .008, .9, 120)
    for x, z, r, a, k in ((-5, -11, 6, 1.9, "#7DB653"), (5, -12, 7, 2.3, "#93C763"), (0, -16, 10, 3, "#6BA75A"), (-10, -14, 6, 2.6, "#93C763")): B.esfera(1, F(k, 1.), x, -.2, z, (r, a, r * .6), 48)
    for x, z, s, k in ((-2.7, -3.6, .9, 1), (2.9, -4.4, 1.1, 2), (-4.3, -6, 1.2, 3), (4.7, -6.6, 1.1, 4), (1.4, -8, .9, 5), (-1.5, -7.4, .8, 6)): poe(O.arvore(k, "#4E9A4F" if k % 2 else "#3C8A56"), x, 0, z, 0, s)
    nuv = [(poe(O.nuvem(i + 1), x, y, z, 0, s), x) for i, (x, y, z, s) in enumerate(((-2.7, 4.6, -11, 1.2), (2.9, 5.6, -13, 1.5), (.2, 7.6, -15, 1.7), (-5, 7.2, -14, 1.5)))]
    for i in range(60):
        a, r = i * 2.4, 2.2 + (i * 37 % 50) / 12; x, z = math.cos(a) * r, math.sin(a) * r + .2
        if z <= 2.6: poe(B.grupo(B.cil(.006, .006, .13, F("#4C8A3E"), 0, .065, 0, 8), B.esfera(.028, F((CREME, c["cor2"], c["cor1"])[i % 3]), 0, .135, 0, (1, .7, 1), 12)), x, 0, z)
    def vive(t):
        for i, (o, x) in enumerate(nuv): o.location.x = x + t * .04 * (1 + i * .3) - 1.0
    return dict(dir=(3, 5, 3.6), cor="#FFEEC6", forca=2.7, ceu="#DDEBF5", vive=vive)


def palco(c):
    """Parede com arco pintado, dois vasos e tapete: fundo quieto para a chamada."""
    comodo(c["parede"], c["parede"]); ar = F(c["cor1"])
    O._deita(B.anel(1.02, .085, ar, 0, 1.55, -2.02, n=80), "x")
    poe(O.vaso(1.25, 3, c["cor1"]), -1.42, 0, -.95); poe(O.vaso(1.15, 9, c["cor1"]), 1.42, 0, -.95); poe(tapete(1.75, "#E9BE86", c["cor3"]), 0, 0, .6)
    return dict(dir=(3.2, 4.8, 4.0), cor="#FFE2B4", forca=2.5, ceu="#FFECD2")


LUGARES = dict(quarto=quarto, sala=sala, fora=fora, palco=palco)
