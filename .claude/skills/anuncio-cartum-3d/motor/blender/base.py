"""Alicerce no Blender: eixos (y para cima, z para a frente), materiais, formas macias e traco de tinta."""
import math
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

FONTES = Path(__file__).resolve().parents[1] / "fontes"
TINTA = "#2A1C22"
E = {}  # estado: mundo (raiz girada), colecao atual, materiais


def zera():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    E.clear()
    E.update(mats={}, col=bpy.context.scene.collection)
    E["mundo"] = m = bpy.data.objects.new("mundo", None)
    m.rotation_euler.x = math.pi / 2  # dentro dela y aponta para cima e z para a camera
    E["col"].objects.link(m)


def colecao(nome):
    c = bpy.data.collections.new(nome)
    bpy.context.scene.collection.children.link(c)
    E["col"] = c
    return c


def linear(cor):
    """'#RRGGBB' -> cor linear, a que o Blender usa por dentro."""
    if not isinstance(cor, str): return tuple(cor[:3])
    v = [int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)


def mescla(a, b, k):
    a, b = linear(a), linear(b)
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def tom(cor, k):
    """Clareia (k > 0) ou escurece (k < 0)."""
    return mescla(cor, "#FFFFFF" if k > 0 else "#000000", abs(k))


# ---------- objetos ----------
def poe(o, x=0, y=0, z=0, giro=0, s=1):
    o.location, o.scale = (x, y, z), (s, s, s) if not isinstance(s, (tuple, list)) else s
    o.rotation_mode, o.rotation_euler = "ZYX", (0, giro, 0)
    return o


def _novo(nome, dado, x=0, y=0, z=0):
    o = bpy.data.objects.new(nome, dado)
    E["col"].objects.link(o)
    o.parent = E["mundo"]
    return poe(o, x, y, z)


def grupo(*filhos, x=0, y=0, z=0):
    g = _novo("grupo", None, x, y, z)
    for f in filhos: f.parent = g
    return g


def malha(verts, faces, mat, x=0, y=0, z=0, liso=True, nome="forma"):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    if liso: me.shade_smooth()
    me.materials.append(mat)
    return _novo(nome, me, x, y, z)


def _bm(monta, mat, x, y, z, liso=True, antes=None):
    bm = bmesh.new()
    monta(bm)
    if antes: bmesh.ops.transform(bm, matrix=antes, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("forma")
    bm.to_mesh(me); bm.free()
    if liso: me.shade_smooth()
    me.materials.append(mat)
    return _novo("forma", me, x, y, z)


def bloco(l, a, p, mat, x=0, y=0, z=0, r=.03):
    """Caixa de cantos macios."""
    r = min(r, l / 2.02, a / 2.02, p / 2.02)
    def monta(bm):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((l, a, p, 1)))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=5, profile=.5, affect="EDGES")
    o = _bm(monta, mat, x, y, z)
    o.modifiers.new("n", "WEIGHTED_NORMAL").weight = 100
    return o


def esfera(r, mat, x=0, y=0, z=0, escala=(1, 1, 1), n=32):
    def monta(bm): bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n * 2 // 3, radius=r)
    return _bm(monta, mat, x, y, z, antes=Matrix.Diagonal((*escala, 1)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))


def esferas(lista, mat, n=16):
    """Varias bolas numa malha so: [(x, y, z, raio), ...]"""
    def monta(bm):
        for x, y, z, r in lista: bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n * 3 // 4, radius=r, matrix=Matrix.Translation((x, y, z)))
    return _bm(monta, mat, 0, 0, 0)


def torno(perfil, mat, x=0, y=0, z=0, n=48, tampa=True):
    """Gira um perfil [(raio, altura), ...] em volta do eixo de pe."""
    v = [(r * math.cos(i / n * math.tau), h, r * math.sin(i / n * math.tau)) for r, h in perfil for i in range(n)]
    f = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(len(perfil) - 1) for i in range(n)]
    if tampa: f += [tuple(range(n)), tuple(range((len(perfil) - 1) * n, len(perfil) * n))[::-1]]
    o = malha(v, f, mat, x, y, z)
    o.modifiers.new("q", "EDGE_SPLIT").split_angle = .7
    return o


cil = lambda r1, r2, a, mat, x=0, y=0, z=0, n=40: torno([(r2, -a / 2), (r1, a / 2)], mat, x, y, z, n)


def cano(pontos, raio, mat, x=0, y=0, z=0, fechado=False, n=12):
    """Tubo que passa pelos pontos."""
    P = [Vector(p) for p in pontos]
    m = len(P)
    V, F, lado = [], [], None
    for i, p in enumerate(P):
        t = (P[(i + 1) % m] - P[i - 1] if fechado else P[min(m - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        lado = (lado or t.orthogonal())
        lado = (lado - t * lado.dot(t)).normalized()
        b = t.cross(lado)
        V += [p + (lado * math.cos(k / n * math.tau) + b * math.sin(k / n * math.tau)) * raio for k in range(n)]
    for i in range(m if fechado else m - 1):
        j = (i + 1) % m
        F += [(i * n + k, i * n + (k + 1) % n, j * n + (k + 1) % n, j * n + k) for k in range(n)]
    if not fechado: F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    return malha(V, F, mat, x, y, z)


def anel(R, r, mat, x=0, y=0, z=0, plano="xz", n=40):
    c = [(math.cos(i / n * math.tau) * R, math.sin(i / n * math.tau) * R) for i in range(n)]
    return cano([(a, 0, b) if plano == "xz" else (a, b, 0) for a, b in c], r, mat, x, y, z, True)


def plano(l, a, mat, x=0, y=0, z=0, chao=False):
    v = [(-l / 2, -a / 2), (l / 2, -a / 2), (l / 2, a / 2), (-l / 2, a / 2)]
    return malha([(p, 0, -q) if chao else (p, q, 0) for p, q in v], [(0, 1, 2, 3)], mat, x, y, z, False)


def extruda(pts, p, mat, x=0, y=0, z=0):
    """Recorte de papelao: um contorno com espessura p."""
    n = len(pts)
    v = [(a, b, s * p / 2) for s in (-1, 1) for a, b in pts]
    return malha(v, [range(n)[::-1], range(n, 2 * n), *((i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n))], mat, x, y, z, False)


# ---------- materiais ----------
class No:
    """Atalho para ligar nos: n = No(material); n('ShaderNodeMath', a, b, operation='ADD')"""
    def __init__(s, arv): s.a = arv
    def __call__(s, tipo, *ent, saida=0, **kw):
        n = s.a.nodes.new(tipo)
        nomes = {k: v for k, v in kw.items() if not hasattr(n, k)}
        for k, v in kw.items():
            if k not in nomes: setattr(n, k, v)
        for i, v in [*enumerate(ent), *((k.replace("_", " "), v) for k, v in nomes.items())]:
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): s.a.links.new(v, n.inputs[i])
            else: n.inputs[i].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and n.inputs[i].type == "RGBA" else v
        return n.outputs[saida]
    def conta(s, op, *v): return s("ShaderNodeMath", *v, operation=op)
    def mistura(s, k, a, b):
        n = s.a.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"
        for i, v in ((0, k), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.a.links.new(v, n.inputs[i])
            else: n.inputs[i].default_value = (*v, 1) if isinstance(v, tuple) else v
        return n.outputs[2]
    def fim(s, sh): s.a.links.new(sh, s.a.nodes.new("ShaderNodeOutputMaterial").inputs[0])


def _mat(chave, faz):
    if chave not in E["mats"]:
        m = E["mats"][chave] = bpy.data.materials.new(str(chave)[:40])
        m.use_nodes = True
        m.node_tree.nodes.clear()
        faz(m, No(m.node_tree))
    return E["mats"][chave]


def aquarela(n, cor, forte=1., escala=.75):
    """Mancha larga de tinta no papel, com grao fino por cima. E o que tira a cara de plastico."""
    pos = n("ShaderNodeTexCoord", saida=3); forte *= .3 + .7 * min(1, sum(linear(cor)) / 1.2)  # tinta escura mancha menos
    g = n("ShaderNodeTexNoise", pos, Scale=escala, Detail=6., Roughness=.62, Distortion=.9)
    c = n.mistura(n("ShaderNodeMapRange", g, .36, .56, 0., 1.), mescla(cor, "#D9803A", .20 * forte), linear(cor))
    c = n.mistura(n("ShaderNodeMapRange", g, .52, .72, 0., .8 * forte), c, tom(cor, .34))
    f = n("ShaderNodeTexNoise", pos, Scale=70., Detail=2.)
    return n.mistura(n("ShaderNodeMapRange", f, .45, .75, 0., .10 * forte), c, tom(cor, -.45))


def fosco(cor, rough=.9, textura=None, brilho=0.):
    """Material pintado dos cenarios. textura(n, cor) devolve a cor calculada por nos."""
    def faz(m, n):
        c = textura(n, cor) if textura else aquarela(n, cor, .55, 2.6)
        d = n("ShaderNodeBsdfPrincipled", c, Roughness=rough)
        b = d.node
        b.inputs["Specular IOR Level"].default_value = .15
        if brilho:
            b.inputs["Emission Color"].default_value = (*linear(cor), 1); b.inputs["Emission Strength"].default_value = brilho
        n.fim(d)
    return _mat(("fosco", cor, textura and textura.__name__, rough, brilho), faz)


def _clima():
    """Cor unica que multiplica tudo o que e desenhado: deixa escurecer e esfriar a cena inteira."""
    if "clima" not in E:
        g = E["clima"] = bpy.data.node_groups.new("clima", "ShaderNodeTree")
        g.interface.new_socket("Cor", in_out="OUTPUT", socket_type="NodeSocketColor")
        c, s = g.nodes.new("ShaderNodeRGB"), g.nodes.new("NodeGroupOutput")
        c.name = "cor"; c.outputs[0].default_value = (1, 1, 1, 1)
        g.links.new(c.outputs[0], s.inputs[0])
    return E["clima"]


def _emite(n, cor, forca=1.):
    g = n.a.nodes.new("ShaderNodeGroup"); g.node_tree = _clima()
    m = n.a.nodes.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"; m.inputs[0].default_value = 1
    n.a.links.new(g.outputs[0], m.inputs[7])
    if isinstance(cor, bpy.types.NodeSocket): n.a.links.new(cor, m.inputs[6])
    else: m.inputs[6].default_value = (*cor, 1)
    return n("ShaderNodeEmission", m.outputs[2], forca)


def desenho(cor=None, sombra=.24, luz=.16, corte=.0):
    """Cor de desenho com volume macio, como aerografo: clareia de um lado e escurece do outro. cor=None usa a cor de cada face."""
    def faz(m, n):
        base = n("ShaderNodeAttribute", attribute_name="cor") if cor is None else linear(cor)
        nv = n("ShaderNodeVectorTransform", n("ShaderNodeNewGeometry", saida=1), vector_type="NORMAL", convert_from="WORLD", convert_to="CAMERA")
        d = n("ShaderNodeVectorMath", nv, (.62, -.70, 0.), operation="DOT_PRODUCT", saida=1)
        def vezes(k):
            x = n.a.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*k, 1)
            if cor is None: n.a.links.new(base, x.inputs[6])
            else: x.inputs[6].default_value = (*base, 1)
            return x.outputs[2]
        k = n("ShaderNodeMapRange", d, corte, .98, 0., 1., interpolation_type="SMOOTHSTEP")
        c = n.mistura(k, vezes((1, 1, 1)), vezes((1 - sombra * 1.6, 1 - sombra * 2.5, 1 - sombra * 2.3)))
        c = n.mistura(n("ShaderNodeMapRange", d, -.95, -.1, luz, 0., interpolation_type="SMOOTHSTEP"), c, (1., .92, .78))
        n.fim(_emite(n, c))
    return _mat(("desenho", cor, sombra, luz, corte), faz)


def chapado():
    """Arte plana: a cor de cada face, sem sombra."""
    return _mat("chapado", lambda m, n: n.fim(_emite(n, n("ShaderNodeAttribute", attribute_name="cor"))))


def tinta():
    def faz(m, n):
        m.use_backface_culling = True
        m.use_backface_culling_shadow = True
        n.fim(_emite(n, linear(TINTA)))
    return _mat("tinta", faz)


def traco(o, e=.015, vivo=0.):
    """Contorno de caneta: casca escura virada para dentro. vivo > 0 faz a grossura variar, como traco a mao."""
    me = o.data
    me.materials.append(tinta())
    s = o.modifiers.new("traco", "SOLIDIFY")
    s.thickness, s.offset, s.use_flip_normals, s.use_rim, s.material_offset = e, 1, True, False, 1
    s.use_even_offset = False
    if vivo:
        g = o.vertex_groups.new(name="pena")
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        w = 1 - vivo + vivo * (.5 + .5 * np.sin(co[:, 0] * 13 + 1) * np.sin(co[:, 1] * 11 + 2 + co[:, 2] * 9))
        for i, v in enumerate(w): g.add([i], float(v), "REPLACE")
        s.vertex_group = "pena"
    return o


def halo(cor):
    """Mancha redonda e transparente (brilho de dor)."""
    def faz(m, n):
        m.surface_render_method = "BLENDED"
        p = n("ShaderNodeVectorMath", n("ShaderNodeTexCoord", saida=3), operation="LENGTH", saida=1)
        k = n("ShaderNodeMapRange", p, 0., .5, .95, 0., interpolation_type="SMOOTHSTEP")
        n.fim(n("ShaderNodeMixShader", k, n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission", linear(cor), 1.)))
    return _mat(("halo", cor), faz)


def clima(luz=1., frio=0.):
    c = [v * luz for v in (1 - .42 * frio, 1 - .26 * frio, 1 - .02 * frio)]
    _clima().nodes["cor"].outputs[0].default_value = (*c, 1)
    return c
