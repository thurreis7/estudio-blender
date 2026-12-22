"""Exporta e confere: reabre o arquivo em cena vazia e compara medida, partes e triangulos.

Uso: python ferramentas/bl.py ferramentas/exportar.py -- --blend saida/montagem.blend --alvo web
Alvos: web (GLB), engine (FBX), impressao (STL em milimetros). --max-tris reduz a malha.
"""
import argparse
import os
import sys

import bmesh
import bpy
from mathutils import Vector


def argumentos():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", required=True)
    ap.add_argument("--alvo", choices=["web", "engine", "impressao"], required=True)
    ap.add_argument("--max-tris", type=int, default=0)
    ap.add_argument("--saida", default="")
    return ap.parse_args(sys.argv[sys.argv.index("--") + 1:])


def malhas():
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def medir():
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tris, pts = 0, []
    for o in malhas():
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
        pts += [o.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    tam = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    ossos = sum(len(o.data.bones) for o in bpy.context.scene.objects if o.type == "ARMATURE")
    return {"partes": len(malhas()), "tris": tris, "tam": tam, "ossos": ossos}


def reduzir(alvo):
    atual = medir()["tris"]
    if alvo and atual > alvo:
        for o in malhas():
            m = o.modifiers.new("reduzir", "DECIMATE")
            m.ratio = alvo / atual * 0.98
        print("REDUZIDO de", atual, "para", medir()["tris"])


def fundir_para_impressao():
    """Une tudo em um solido so: a impressora precisa de uma malha fechada."""
    dg = bpy.context.evaluated_depsgraph_get()
    novos = []
    for o in malhas():
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        me.transform(o.matrix_world)
        novos.append(bpy.data.objects.new("solido", me))
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for o in novos:
        bpy.context.scene.collection.objects.link(o)
    base = novos[0]
    for o in novos[1:]:
        m = base.modifiers.new("uniao", "BOOLEAN")
        m.operation, m.solver, m.object = "UNION", "EXACT", o
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(base.evaluated_get(dg), depsgraph=dg)
    base.modifiers.clear()
    base.data = me
    for o in novos[1:]:
        bpy.data.objects.remove(o, do_unlink=True)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    abertas = sum(1 for e in bm.edges if not e.is_manifold)
    restam, pedacos = set(bm.verts), 0
    while restam:
        pedacos += 1
        fila = [restam.pop()]
        while fila:
            for e in fila.pop().link_edges:
                for v in e.verts:
                    if v in restam:
                        restam.discard(v)
                        fila.append(v)
    bm.to_mesh(me)
    bm.free()
    return abertas, pedacos


def main():
    a = argumentos()
    blend = os.path.abspath(a.blend)
    bpy.ops.wm.open_mainfile(filepath=blend)
    pasta = os.path.abspath(a.saida or os.path.dirname(blend))
    os.makedirs(pasta, exist_ok=True)
    nome = os.path.splitext(os.path.basename(blend))[0]
    problemas = []
    reduzir(a.max_tris)
    if a.alvo == "impressao":
        abertas, pedacos = fundir_para_impressao()
        if pedacos > 1:
            problemas.append(f"{pedacos} pedacos soltos: faca as partes se cruzarem com 'encaixe_cm'")
        if abertas:
            problemas.append(f"{abertas} arestas abertas: o solido nao esta fechado")
    antes = medir()

    if a.alvo == "web":
        arq = os.path.join(pasta, nome + ".glb")
        bpy.ops.export_scene.gltf(filepath=arq, export_format="GLB", export_apply=True)
    elif a.alvo == "engine":
        arq = os.path.join(pasta, nome + ".fbx")
        # Apply Transform fica desligado: o manual do Blender avisa que quebra armatures
        bpy.ops.export_scene.fbx(filepath=arq, add_leaf_bones=False, bake_space_transform=False,
                                 use_mesh_modifiers=True, object_types={"MESH", "ARMATURE", "EMPTY"})
    else:
        arq = os.path.join(pasta, nome + ".stl")
        bpy.ops.wm.stl_export(filepath=arq, global_scale=1000)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    if a.alvo == "web":
        bpy.ops.import_scene.gltf(filepath=arq)
    elif a.alvo == "engine":
        bpy.ops.import_scene.fbx(filepath=arq)
    else:
        bpy.ops.wm.stl_import(filepath=arq, global_scale=0.001)
    depois = medir()

    for i, eixo in enumerate("XYZ"):
        if abs(antes["tam"][i] - depois["tam"][i]) > max(antes["tam"][i] * 0.002, 1e-4):
            problemas.append(f"{eixo} mudou de {antes['tam'][i]:.4f} m para {depois['tam'][i]:.4f} m")
    for campo in ("partes", "tris", "ossos"):
        if antes[campo] != depois[campo]:
            problemas.append(f"{campo}: {antes[campo]} antes, {depois[campo]} depois de reabrir")
    cm = " x ".join(f"{v * 100:.2f}" for v in depois["tam"])
    print(f"ARQUIVO {arq} | {os.path.getsize(arq) / 1024:.0f} KB | {depois['partes']} partes | "
          f"{depois['tris']} tris | {cm} cm")
    for p in problemas:
        print("ERRO", p)
    if problemas:
        sys.exit(1)
    print("CONFERIDO: o arquivo reabre igual ao original")


main()
