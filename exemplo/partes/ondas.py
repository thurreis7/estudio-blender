"""Tres curvas na tela: batimento, oxigenio e respiracao. Fitas solidas de 0,2 cm."""
import math

import bmesh
from apoio import CM, _objeto


def batimento(t):
    t = (t * 4) % 1
    for centro, larg, alt in ((0.2, 0.05, 0.18), (0.38, 0.016, -0.2), (0.42, 0.02, 1.0),
                              (0.47, 0.016, -0.35), (0.68, 0.07, 0.28)):
        if abs(t - centro) < larg * 3:
            return alt * math.exp(-((t - centro) / larg) ** 2)
    return 0


def construir(p):
    tx, ty, tz = p["tamanho_cm"]
    esp, n = 0.16, 260
    faixas = ((lambda t: batimento(t), tz * 0.68, tz * 0.32),
              (lambda t: 0.5 + 0.5 * math.sin(t * math.tau * 5), tz * 0.36, tz * 0.2),
              (lambda t: 0.5 + 0.5 * math.sin(t * math.tau * 2), 0, tz * 0.24))
    bm = bmesh.new()
    for f, z0, alt in faixas:
        v = [f(i / n) for i in range(n + 1)]
        mn, mx = min(v), max(v)
        meio = [(-tx / 2 + tx * i / n, z0 + esp / 2 + (y - mn) / (mx - mn) * (alt - esp)) for i, y in enumerate(v)]
        cols = []
        for i, (x, z) in enumerate(meio):
            (xa, za), (xb, zb) = meio[max(i - 1, 0)], meio[min(i + 1, n)]
            c = math.hypot(xb - xa, zb - za)
            # espessura perpendicular a curva, para o pico nao afinar
            ox, oz = -(zb - za) / c * esp / 2, (xb - xa) / c * esp / 2
            pts = [(min(max(x + k * ox, -tx / 2), tx / 2), min(max(z + k * oz, z0), z0 + alt)) for k in (-1, 1)]
            cols.append([bm.verts.new((px * CM, y * CM, pz * CM))
                         for (px, pz), y in ((pts[0], -ty / 2), (pts[0], ty / 2), (pts[1], ty / 2), (pts[1], -ty / 2))])
        for a, b in zip(cols, cols[1:]):
            for k in range(4):
                bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
        bm.faces.new(cols[0])
        bm.faces.new(cols[-1])
    return _objeto(p["nome"], bm)
