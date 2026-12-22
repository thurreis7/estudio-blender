"""Estudio de 3 luzes com camera 85 mm: foto, giro 360, vista explodida e montagem animada.

Uso: python ferramentas/bl.py ferramentas/cena.py -- --blend saida/montagem.blend --modo foto
Modos: foto, explodida (imagem) | giro, montagem (sequencia PNG + mp4 se houver ffmpeg)
Previa em Eevee; use --motor cycles so depois do OK. Cada quadro depende apenas do proprio
numero, entao da para renderizar faixas separadas com --quadros 1-60.
"""
import argparse
import math
import os
import shutil
import subprocess
import sys

import bpy
from mathutils import Matrix, Vector


def argumentos():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", required=True)
    ap.add_argument("--modo", choices=["foto", "explodida", "giro", "montagem"], default="foto")
    ap.add_argument("--motor", choices=["eevee", "cycles"], default="eevee")
    ap.add_argument("--amostras", type=int, default=0, help="0 = 32 no Eevee, 128 no Cycles")
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--duracao", type=int, default=0, help="quadros; 0 = padrao do modo")
    ap.add_argument("--quadros", default="", help="faixa, ex.: 1-60")
    ap.add_argument("--abertura", type=float, default=0.6, help="distancia da explosao")
    ap.add_argument("--fundo", default="#2A2D32")
    ap.add_argument("--saida", default="")
    return ap.parse_args(sys.argv[sys.argv.index("--") + 1:])


def suave(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def chegada(t):
    """Desacelera e passa um pouco do ponto antes de assentar em 1."""
    t = min(max(t, 0), 1) - 1
    return 1 + 2.2 * t ** 3 + 1.2 * t ** 2


def linear(hexa):
    h = hexa.lstrip("#")
    s = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in s] + [1]


def limites(objs, desloc=None):
    pts = [o.matrix_world @ Vector(c) + (desloc[o.name] if desloc else Vector())
           for o in objs for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return pts, mn, mx


def profundidade(o):
    n, atual = 0, o
    while atual and atual.get("prende_em") in bpy.data.objects:
        atual = bpy.data.objects[atual["prende_em"]]
        n += 1
    return n


def deslocamentos(objs, raio, abertura):
    """Cada parte sai pelo proprio eixo e acompanha o deslocamento da parte em que prende."""
    res = {}

    def de(o):
        if o.name not in res:
            pai = bpy.data.objects.get(o.get("prende_em", ""))
            eixo = Vector(o.get("eixo_explosao", (0, 0, 1)))
            passo = eixo.normalized() * raio * abertura if pai and eixo.length else Vector()
            res[o.name] = passo + (de(pai) if pai else Vector())
        return res[o.name]

    for o in objs:
        de(o)
    return res


def luz(nome, alvo, direcao, dist, tamanho, energia, cor):
    d = bpy.data.lights.new(nome, "AREA")
    d.size, d.energy, d.color = tamanho, energia, cor
    o = bpy.data.objects.new(nome, d)
    bpy.context.scene.collection.objects.link(o)
    direcao = Vector(direcao).normalized()
    o.location = alvo + direcao * dist
    o.rotation_euler = (-direcao).to_track_quat("-Z", "Y").to_euler()


def estudio(centro, raio, chao, fundo):
    cena = bpy.context.scene
    # fundo infinito: chao que sobe em curva atras do objeto
    larg, perfil = raio * 60, []
    r, fim = raio * 6, raio * 14
    perfil.append((-raio * 30, 0))
    for i in range(25):
        a = math.pi / 2 * i / 24
        perfil.append((fim + r * math.sin(a), r - r * math.cos(a)))
    perfil.append((fim + r, raio * 50))
    verts = [(x, y + centro.y, z + chao) for y, z in perfil for x in (centro.x - larg, centro.x + larg)]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(perfil) - 1)]
    m = bpy.data.meshes.new("fundo")
    m.from_pydata(verts, [], faces)
    for f in m.polygons:
        f.use_smooth = True
    mat = bpy.data.materials.new("fundo")
    mat.use_nodes = True
    p = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = linear(fundo)
    p.inputs["Roughness"].default_value = 0.7
    m.materials.append(mat)
    cena.collection.objects.link(bpy.data.objects.new("fundo", m))
    # a energia cresce com o quadrado da distancia, entao a luz serve para qualquer tamanho
    base = raio * raio
    luz("principal", centro, (-1, -1, 1.1), raio * 5, raio * 4, 420 * base, (1, 0.97, 0.93))
    luz("preenchimento", centro, (1.3, -1, 0.4), raio * 5, raio * 3, 190 * base, (0.92, 0.96, 1))
    luz("contorno", centro, (0.5, 1.3, 1.2), raio * 5, raio * 2.5, 520 * base, (1, 1, 1))
    mundo = cena.world or bpy.data.worlds.new("mundo")
    cena.world = mundo
    mundo.use_nodes = True
    no = next(n for n in mundo.node_tree.nodes if n.type == "BACKGROUND")
    no.inputs["Color"].default_value = (0.5, 0.55, 0.62, 1)
    no.inputs["Strength"].default_value = 0.15


def camera(pontos, centro, raio, proporcao, foco):
    cena = bpy.context.scene
    dados = bpy.data.cameras.new("camera")
    dados.lens = 85
    cam = bpy.data.objects.new("camera", dados)
    cena.collection.objects.link(cam)
    direcao = Vector((0.55, -1, 0.42)).normalized()
    rot = (-direcao).to_track_quat("-Z", "Y").to_matrix()
    tan_x = (dados.sensor_width / 2 / dados.lens) * min(proporcao, 1)
    tan_y = (dados.sensor_width / 2 / dados.lens) / max(proporcao, 1)
    # afasta ate todos os cantos caberem com 14% de margem
    dist = 0
    for p in pontos:
        loc = rot.transposed() @ (p - centro)
        dist = max(dist, loc.z + max(abs(loc.x) / tan_x, abs(loc.y) / tan_y) / 0.86)
    cam.matrix_world = Matrix.Translation(centro + direcao * dist) @ rot.to_4x4()
    dados.clip_start, dados.clip_end = dist * 0.01, dist * 50
    dados.dof.use_dof = foco
    dados.dof.focus_distance = dist - raio * 0.4
    # abertura que borra no maximo ~2 px (em 1280) na borda do objeto, em qualquer escala
    f, d, r = dados.lens, dist * 1000, raio * 1000
    borrao = dados.sensor_width * 2 / 1280
    dados.dof.aperture_fstop = f * f * r / (borrao * d * (d + r))
    cena.camera = cam


def motor(nome, amostras):
    cena = bpy.context.scene
    if nome == "eevee":
        cena.render.engine = "BLENDER_EEVEE"
        cena.eevee.taa_render_samples = amostras or 32
        cena.eevee.use_raytracing = True
        return "EEVEE"
    bpy.ops.preferences.addon_enable(module="cycles")
    cena.render.engine = "CYCLES"
    cena.cycles.samples = amostras or 128
    cena.cycles.use_adaptive_sampling = True
    cena.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = tipo
        except TypeError:
            continue
        gpus = [d for d in prefs.get_devices_for_type(tipo) if d.type == tipo]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == tipo
            cena.cycles.device = "GPU"
            return f"CYCLES {tipo} {gpus[0].name}"
    cena.cycles.device = "CPU"
    return "CYCLES CPU"


def main():
    a = argumentos()
    blend = os.path.abspath(a.blend)
    bpy.ops.wm.open_mainfile(filepath=blend)
    cena = bpy.context.scene
    objs = [o for o in cena.objects if o.type == "MESH"]
    if not objs:
        sys.exit("O arquivo nao tem malha nenhuma")
    larg, alt = (int(v) for v in a.res.lower().split("x"))
    video = a.modo in ("giro", "montagem")
    _, mn, mx = limites(objs)
    raio = (mx - mn).length / 2
    desl = deslocamentos(objs, raio, a.abertura)
    aberto = a.modo in ("explodida", "montagem")
    chao = mn.z
    if a.modo == "giro":  # enquadra o cilindro que o objeto varre
        eixo = (mn + mx) / 2
        r = max(math.hypot(p.x - eixo.x, p.y - eixo.y) for p in limites(objs)[0])
        pontos = [Vector((eixo.x + r * math.cos(k * math.pi / 8), eixo.y + r * math.sin(k * math.pi / 8), z))
                  for k in range(16) for z in (mn.z, mx.z)]
    else:
        pontos, mn, mx = limites(objs, desl if aberto else None)
        chao = min(chao, mn.z)
    centro = (mn + mx) / 2
    raio_cena = (mx - mn).length / 2

    estudio(centro, raio_cena, chao, a.fundo)
    camera(pontos, centro, raio_cena, larg / alt, foco=a.modo == "foto")

    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    fim = 1
    if a.modo == "explodida":
        for o in objs:
            o.location += desl[o.name]
    elif a.modo == "giro":
        fim = a.duracao or 240
        pivo = bpy.data.objects.new("pivo", None)
        cena.collection.objects.link(pivo)
        pivo.location = ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, 0)
        bpy.context.view_layer.update()
        for o in objs:
            o.parent = pivo
            o.matrix_parent_inverse = pivo.matrix_world.inverted()
        for q in range(1, fim + 1):
            pivo.rotation_euler.z = math.tau * suave((q - 1) / fim)
            pivo.keyframe_insert("rotation_euler", index=2, frame=q)
    elif a.modo == "montagem":
        ordem = sorted((o for o in objs if desl[o.name].length > 0), key=profundidade)
        passo = 12
        fim = a.duracao or 12 + passo * len(ordem) + 24
        ritmo = (fim - 36) / max(len(ordem), 1)
        for i, o in enumerate(ordem):
            casa = o.location.copy()
            for q in range(1, fim + 1):
                t = chegada((q - 12 - i * ritmo) / max(ritmo, 1))
                o.location = casa + desl[o.name] * (1 - t) if q >= 12 + i * ritmo else casa + desl[o.name]
                o.keyframe_insert("location", frame=q)

    cena.frame_start, cena.frame_end = 1, fim
    cena.render.fps = a.fps
    cena.render.resolution_x, cena.render.resolution_y = larg, alt
    cena.render.resolution_percentage = 100
    cena.view_settings.view_transform = "AgX"
    cena.view_settings.look = "AgX - Medium High Contrast"
    print("MOTOR", motor(a.motor, a.amostras))
    pasta = os.path.abspath(a.saida or os.path.join(os.path.dirname(blend), a.modo))
    os.makedirs(pasta, exist_ok=True)
    cena.render.image_settings.file_format = "PNG"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(pasta, f"cena_{a.modo}.blend"), copy=True)

    if not video:
        cena.render.filepath = os.path.join(pasta, f"{a.modo}_{a.motor}.png")
        bpy.ops.render.render(write_still=True)
        print("PRONTO", cena.render.filepath)
        return
    ini, ult = (int(v) for v in a.quadros.split("-")) if a.quadros else (1, fim)
    for q in range(ini, ult + 1):
        destino = os.path.join(pasta, "quadros", f"{q:04d}.png")
        cena.frame_set(q)
        cena.render.filepath = destino
        bpy.ops.render.render(write_still=True)
    if a.quadros:
        print("PRONTO faixa", ini, ult)
        return
    if not shutil.which("ffmpeg"):
        print("PRONTO quadros em", pasta, "(instale o ffmpeg para gerar o mp4)")
        return
    mp4 = os.path.join(pasta, f"{a.modo}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i",
                    os.path.join(pasta, "quadros", "%04d.png"), "-c:v", "libx264", "-pix_fmt",
                    "yuv420p", "-crf", "18", mp4], check=True)
    print("PRONTO", mp4)


main()
