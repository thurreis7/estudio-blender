"""Pecas prontas para os scripts de parte. Medidas de entrada em cm, malha em metros.

Toda peca nasce com a origem no centro da base, que e o que o partes.json espera.
"""
import math

import bmesh
import bpy

CM = 0.01


def _objeto(nome, bm):
    malha = bpy.data.meshes.new(nome)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(malha)
    bm.free()
    obj = bpy.data.objects.new(nome, malha)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def caixa(nome, tamanho_cm, desloca_cm=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    tx, ty, tz = tamanho_cm
    dx, dy, dz = desloca_cm
    for v in bm.verts:
        v.co = ((v.co.x * tx + dx) * CM, (v.co.y * ty + dy) * CM, ((v.co.z + 0.5) * tz + dz) * CM)
    return _objeto(nome, bm)


def cilindro(nome, diametro_cm, comprimento_cm, eixo="Z", lados=48, desloca_cm=(0, 0, 0),
             diametro_topo_cm=None):
    """Cilindro ou tronco de cone. A caixa que o envolve apoia a base em z=0."""
    topo = diametro_cm if diametro_topo_cm is None else diametro_topo_cm
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=diametro_cm / 2,
                          radius2=topo / 2, depth=comprimento_cm)
    maior = max(diametro_cm, topo) / 2
    for v in bm.verts:
        x, y, z = v.co
        if eixo == "Z":
            x, y, z = x, y, z + comprimento_cm / 2
        elif eixo == "X":
            x, y, z = z, y, -x + maior
        elif eixo == "Y":
            x, y, z = x, -z, y + maior
        else:
            raise ValueError("eixo precisa ser X, Y ou Z")
        v.co = ((x + desloca_cm[0]) * CM, (y + desloca_cm[1]) * CM, (z + desloca_cm[2]) * CM)
    return _objeto(nome, bm)


def chanfro(obj, largura_cm=0.2, segmentos=3, angulo=35):
    """Quina arredondada: sem ela o render parece de computador."""
    m = obj.modifiers.new("chanfro", "BEVEL")
    m.width = largura_cm * CM
    m.segments = segmentos
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angulo)
    m.harden_normals = True
    for f in obj.data.polygons:
        f.use_smooth = True
    return obj


def cortar(obj, cortador):
    """Subtrai o cortador e o apaga. Corte antes, chanfro depois."""
    m = obj.modifiers.new("corte", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.solver = "EXACT"
    m.object = cortador
    aplicar(obj)
    bpy.data.objects.remove(cortador, do_unlink=True)
    return obj


def aplicar(obj):
    """Congela os modificadores na malha."""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    nova = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), depsgraph=dg)
    obj.modifiers.clear()
    obj.data = nova
    return obj


def juntar(nome, objetos):
    """Une varias pecas em um objeto so, ja com modificadores aplicados."""
    bm = bmesh.new()
    for o in objetos:
        aplicar(o)
        o.data.transform(o.matrix_world)
        bm.from_mesh(o.data)
        bpy.data.objects.remove(o, do_unlink=True)
    suave = [f.smooth for f in bm.faces]
    obj = _objeto(nome, bm)
    obj.data.polygons.foreach_set("use_smooth", suave)
    return obj


RECEITAS = {
    # nome: (metalico, rugosidade, transmissao, verniz)
    "plastico_fosco": (0.0, 0.55, 0.0, 0.0),
    "plastico_brilho": (0.0, 0.2, 0.0, 0.4),
    "borracha": (0.0, 0.85, 0.0, 0.0),
    "metal_escovado": (1.0, 0.35, 0.0, 0.0),
    "metal_polido": (1.0, 0.12, 0.0, 0.0),
    "vidro": (0.0, 0.03, 1.0, 0.0),
    "luz": (0.0, 0.5, 0.0, 0.0),
}


def material(receita, cor_hex):
    """Material procedural com leve variacao de rugosidade. Sem imagem externa."""
    nome = f"{receita}_{cor_hex.lstrip('#').lower()}"
    if nome in bpy.data.materials:
        return bpy.data.materials[nome]
    if receita not in RECEITAS:
        raise ValueError(f"material '{receita}' desconhecido. Opcoes: {', '.join(RECEITAS)}")
    metal, rug, trans, verniz = RECEITAS[receita]
    h = cor_hex.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    cor = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb] + [1]

    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    nos, liga = mat.node_tree.nodes, mat.node_tree.links
    p = next(n for n in nos if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = cor
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rug
    p.inputs["Transmission Weight"].default_value = trans
    p.inputs["Coat Weight"].default_value = verniz
    if receita == "luz":
        p.inputs["Emission Color"].default_value = cor
        p.inputs["Emission Strength"].default_value = 2.0
    elif receita != "vidro":
        ruido = nos.new("ShaderNodeTexNoise")
        ruido.inputs["Scale"].default_value = 60
        faixa = nos.new("ShaderNodeMapRange")
        faixa.inputs["To Min"].default_value = max(rug - 0.06, 0.02)
        faixa.inputs["To Max"].default_value = min(rug + 0.06, 1.0)
        liga.new(ruido.outputs[0], faixa.inputs["Value"])
        liga.new(faixa.outputs["Result"], p.inputs["Roughness"])
    return mat
