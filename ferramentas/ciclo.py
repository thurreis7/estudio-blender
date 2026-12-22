"""Uma rodada completa: monta as partes, mede e renderiza previas. Tudo em um Blender so.

Uso: python ferramentas/bl.py ferramentas/ciclo.py -- --projeto . [--so tela,alca] [--sem-previa]
Grava saida/montagem.blend, previas/*.png e previas/relatorio.json. Sai com 1 se reprovar.
"""
import argparse
import importlib.util
import json
import math
import os
import sys
import time

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import apoio  # noqa: E402
from validar_partes import validar  # noqa: E402

TOL_CM = 0.1
INICIO = time.time()


def passo(nome):
    print(f"[{time.time() - INICIO:5.1f}s] {nome}", flush=True)


def argumentos():
    ap = argparse.ArgumentParser()
    ap.add_argument("--projeto", default=".")
    ap.add_argument("--so", default="", help="nomes separados por virgula")
    ap.add_argument("--sem-previa", action="store_true")
    ap.add_argument("--res", type=int, default=768)
    return ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


def montar(raiz, partes):
    objs = {}
    for p in partes:
        caminho = os.path.join(raiz, "partes", p["nome"] + ".py")
        if not os.path.isfile(caminho):
            sys.exit(f"FALTA o script partes/{p['nome']}.py")
        spec = importlib.util.spec_from_file_location("parte_" + p["nome"], caminho)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        obj = mod.construir(p)
        obj.name = p["nome"]
        obj.location = Vector(p["posicao_cm"]) * apoio.CM
        if not any(obj.data.materials):  # o corte booleano pode deixar um material vazio
            obj.data.materials.clear()
            obj.data.materials.append(apoio.material(p["material"], p["cor"]))
        obj["prende_em"] = p["prende_em"]
        obj["eixo_explosao"] = p.get("eixo_explosao", [0, 0, 1])
        objs[p["nome"]] = obj
    bpy.context.view_layer.update()
    return objs


def medir_malha(obj, dg):
    """Malha avaliada no mundo: arvore de busca, limites em cm e defeitos."""
    ev = obj.evaluated_get(dg)
    bm = bmesh.new()
    bm.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    bm.transform(obj.matrix_world)
    cos = [v.co.copy() for v in bm.verts]
    mn = [min(c[i] for c in cos) / apoio.CM for i in range(3)]
    mx = [max(c[i] for c in cos) / apoio.CM for i in range(3)]
    dados = {
        "tris": sum(len(f.verts) - 2 for f in bm.faces),
        "arestas_abertas": sum(1 for e in bm.edges if not e.is_manifold),
        "faces_sem_area": sum(1 for f in bm.faces if f.calc_area() < 1e-12),
        "min": mn, "max": mx, "cos": cos, "arvore": BVHTree.FromBMesh(bm),
    }
    bm.free()
    return dados


def dentro(ponto, arvore):
    """Paridade de raio: o ponto esta dentro da malha fechada?"""
    direcao, n, origem = Vector((0.5773, 0.5771, 0.5777)).normalized(), 0, ponto.copy()
    while n < 200:
        local, _, _, _ = arvore.ray_cast(origem, direcao)
        if local is None:
            break
        n += 1
        origem = local + direcao * 1e-6
    return n % 2 == 1


def vao_cm(a, b):
    if a["arvore"].overlap(b["arvore"]):
        return 0.0
    d = min(min(t["arvore"].find_nearest(c)[3] for c in o["cos"]) for o, t in ((a, b), (b, a)))
    return d / apoio.CM


def invasao_cm(a, b):
    """Quanto uma parte entra na outra (cm), medido pelos vertices que caem dentro."""
    pior = 0.0
    for o, t in ((a, b), (b, a)):
        for c in o["cos"]:
            if all(t["min"][i] < c[i] / apoio.CM < t["max"][i] for i in range(3)):
                d = t["arvore"].find_nearest(c)[3] / apoio.CM
                if d > pior and dentro(c, t["arvore"]):
                    pior = d
    return pior


def conferir(partes, objs, dados, parcial):
    dg = bpy.context.evaluated_depsgraph_get()
    med = {n: medir_malha(o, dg) for n, o in objs.items()}
    erros, avisos, linhas = [], [], []
    for p in partes:
        n, m = p["nome"], med[p["nome"]]
        tam = [m["max"][i] - m["min"][i] for i in range(3)]
        base = [(m["max"][0] + m["min"][0]) / 2, (m["max"][1] + m["min"][1]) / 2, m["min"][2]]
        for i, eixo in enumerate("XYZ"):
            if abs(tam[i] - p["tamanho_cm"][i]) > TOL_CM:
                erros.append(f"{n}: {eixo} mede {tam[i]:.2f} cm, o combinado e {p['tamanho_cm'][i]}")
            if abs(base[i] - p["posicao_cm"][i]) > TOL_CM:
                erros.append(f"{n}: base em {eixo}={base[i]:.2f} cm, o combinado e {p['posicao_cm'][i]}")
        if m["arestas_abertas"]:
            avisos.append(f"{n}: {m['arestas_abertas']} arestas abertas (malha nao fechada)")
        if m["faces_sem_area"]:
            avisos.append(f"{n}: {m['faces_sem_area']} faces sem area")
        pai = p["prende_em"]
        folga = None
        if pai in med:
            folga = vao_cm(m, med[pai])
            if folga > TOL_CM and not invasao_cm(m, med[pai]):  # enterrada na outra e invasao, nao folga
                erros.append(f"{n}: flutua a {folga:.2f} cm de '{pai}'")
        linhas.append({"parte": n, "tris": m["tris"], "tamanho_cm": [round(v, 2) for v in tam],
                       "prende_em": pai, "folga_cm": None if folga is None else round(folga, 3)})
    nomes = list(med)
    pais = {p["nome"]: p["prende_em"] for p in partes}
    encaixes = {p["nome"]: p.get("encaixe_cm", 0) for p in partes}
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            prof = invasao_cm(med[a], med[b])
            permitido = encaixes[a] if pais[a] == b else encaixes[b] if pais[b] == a else 0
            if prof > permitido + TOL_CM:
                erros.append(f"{a} entra {prof:.2f} cm em {b} (permitido {permitido})")
    total = sum(m["tris"] for m in med.values())
    limite = dados.get("orcamento_tris")
    if limite and total > limite:
        erros.append(f"{total} triangulos, o limite e {limite}")
    if not parcial:
        for i, eixo in enumerate("XYZ"):
            real = max(m["max"][i] for m in med.values()) - min(m["min"][i] for m in med.values())
            if abs(real - dados["tamanho_total_cm"][i]) > TOL_CM:
                erros.append(f"total em {eixo}: {real:.2f} cm, o alvo e {dados['tamanho_total_cm'][i]}")
    return {"aprovado": not erros, "parcial": parcial, "tris": total, "erros": erros,
            "avisos": avisos, "partes": linhas}


def previas(objs, pasta, res):
    cena = bpy.context.scene
    cantos = [o.matrix_world @ Vector(c) for o in objs.values() for c in o.bound_box]
    mn = Vector([min(c[i] for c in cantos) for i in range(3)])
    mx = Vector([max(c[i] for c in cantos) for i in range(3)])
    centro, raio = (mn + mx) / 2, (mx - mn).length / 2
    # Cycles no processador: nao disputa a placa de video com outro Blender e dispensa a partida da GPU
    bpy.ops.preferences.addon_enable(module="cycles")
    cena.render.engine = "CYCLES"
    cena.cycles.device = "CPU"
    cena.cycles.samples = 24
    cena.cycles.use_denoising = True
    cena.view_settings.view_transform = "Standard"
    cena.world.use_nodes = True
    ceu = next(n for n in cena.world.node_tree.nodes if n.type == "BACKGROUND")
    ceu.inputs["Color"].default_value = (0.75, 0.78, 0.82, 1)
    ceu.inputs["Strength"].default_value = 0.7
    sol = bpy.data.objects.new("sol_previa", bpy.data.lights.new("sol_previa", "SUN"))
    sol.data.energy, sol.data.angle = 2.2, 0.2
    sol.rotation_euler = (math.radians(50), 0, math.radians(-35))
    cena.collection.objects.link(sol)
    cena.render.resolution_x = cena.render.resolution_y = res
    cena.render.film_transparent = False
    cam = bpy.data.objects.new("cam_previa", bpy.data.cameras.new("cam_previa"))
    cena.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = raio * 2.15
    cam.data.clip_start, cam.data.clip_end = raio * 0.01, raio * 20
    cena.camera = cam
    vistas = {"frente": (0, -1, 0), "direita": (1, 0, 0), "cima": (0, 0, 1), "tres_quartos": (0.7, -1, 0.6)}
    arquivos = []
    for nome, d in vistas.items():
        d = Vector(d).normalized()
        cam.location = centro + d * raio * 5
        cam.rotation_euler = (0, 0, 0) if nome == "cima" else (-d).to_track_quat("-Z", "Y").to_euler()
        cena.render.filepath = os.path.join(pasta, nome + ".png")
        bpy.ops.render.render(write_still=True)
        arquivos.append(cena.render.filepath)
        passo(f"previa {nome}")
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sol, do_unlink=True)
    return arquivos


def main():
    a = argumentos()
    raiz = os.path.abspath(a.projeto)
    with open(os.path.join(raiz, "partes.json"), encoding="utf-8") as f:
        dados = json.load(f)
    erros = validar(dados)
    if erros:
        print("\n".join("ERRO " + e for e in erros))
        sys.exit("partes.json reprovado: corrija os numeros antes de modelar")
    partes = dados["partes"]
    so = [s for s in a.so.split(",") if s]
    faltando = set(so) - {p["nome"] for p in partes}
    if faltando:
        sys.exit(f"--so cita partes que nao existem: {', '.join(sorted(faltando))}")
    if so:
        partes = [p for p in partes if p["nome"] in so]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        bpy.context.scene.world = bpy.data.worlds.new("mundo")
    bpy.context.scene.unit_settings.system = "METRIC"
    objs = montar(raiz, partes)
    passo("partes montadas")
    rel = conferir(partes, objs, dados, bool(so))
    passo("medidas conferidas")
    sufixo = "_" + "_".join(so) if so else ""
    pasta = os.path.join(raiz, "previas", sufixo.strip("_") or "montagem")
    os.makedirs(pasta, exist_ok=True)
    os.makedirs(os.path.join(raiz, "saida"), exist_ok=True)
    blend = os.path.join(raiz, "saida", f"montagem{sufixo}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if not a.sem_previa:
        rel["previas"] = previas(objs, pasta, a.res)
        passo("previas prontas")
    with open(os.path.join(pasta, "relatorio.json"), "w", encoding="utf-8") as f:
        json.dump(rel, f, ensure_ascii=False, indent=2)
    print("RELATORIO", json.dumps(rel, ensure_ascii=False, indent=2))
    if not rel["aprovado"]:
        sys.exit(1)


main()
