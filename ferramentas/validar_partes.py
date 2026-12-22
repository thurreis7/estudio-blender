"""Confere o partes.json antes de modelar. Nao precisa do Blender.

Uso: python ferramentas/validar_partes.py partes.json
Sai com 1 se houver erro. Um numero errado aqui custa uma linha; depois, custa refazer.
"""
import json
import re
import sys

TOL_CM = 0.05


def caixa(p):
    """Limites (min, max) da parte em cm. posicao_cm e o centro da base."""
    (tx, ty, tz), (x, y, z) = p["tamanho_cm"], p["posicao_cm"]
    return (x - tx / 2, y - ty / 2, z), (x + tx / 2, y + ty / 2, z + tz)


def vao(a, b):
    """Distancia em cm entre as caixas de duas partes (0 = encostam ou se cruzam)."""
    (amin, amax), (bmin, bmax) = caixa(a), caixa(b)
    d = [max(bmin[i] - amax[i], amin[i] - bmax[i], 0) for i in range(3)]
    return sum(v * v for v in d) ** 0.5


def _tres_numeros(v):
    return (isinstance(v, list) and len(v) == 3
            and all(isinstance(n, (int, float)) and not isinstance(n, bool) for n in v))


def validar(dados):
    erros = []
    partes = dados.get("partes")
    if not isinstance(partes, list) or not partes:
        return ["'partes' precisa ser uma lista com pelo menos uma parte"]
    if not _tres_numeros(dados.get("tamanho_total_cm")):
        erros.append("'tamanho_total_cm' precisa de 3 numeros [largura X, profundidade Y, altura Z]")

    nomes = {}
    for i, p in enumerate(partes):
        nome = p.get("nome")
        if not isinstance(nome, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", nome):
            erros.append(f"parte {i}: nome {nome!r} precisa ser minusculo, sem espaco nem acento")
            continue
        if nome in nomes:
            erros.append(f"{nome}: nome repetido")
        ok = True
        if not _tres_numeros(p.get("tamanho_cm")) or min(p["tamanho_cm"]) <= 0:
            erros.append(f"{nome}: 'tamanho_cm' precisa de 3 numeros maiores que zero")
            ok = False
        if not _tres_numeros(p.get("posicao_cm")):
            erros.append(f"{nome}: 'posicao_cm' precisa de 3 numeros (centro da base da parte)")
            ok = False
        if not p.get("prende_em"):
            erros.append(f"{nome}: falta 'prende_em' (nome de outra parte ou \"chao\")")
            ok = False
        if ok:
            nomes[nome] = p
    if erros:
        return erros

    for nome, p in nomes.items():
        pai = p["prende_em"]
        if pai == "chao":
            if abs(p["posicao_cm"][2]) > TOL_CM:
                erros.append(f"{nome}: prende no chao mas a base esta em z={p['posicao_cm'][2]} cm")
        elif pai not in nomes:
            erros.append(f"{nome}: prende em '{pai}', que nao existe")
        elif vao(p, nomes[pai]) > TOL_CM:
            erros.append(f"{nome}: flutua a {vao(p, nomes[pai]):.2f} cm de '{pai}'")
    if erros:
        return erros

    for nome in nomes:
        visto, atual = set(), nome
        while atual != "chao":
            if atual in visto:
                erros.append(f"{nome}: a corrente de 'prende_em' da volta e nunca chega ao chao")
                break
            visto.add(atual)
            atual = nomes[atual]["prende_em"]

    lims = [caixa(p) for p in nomes.values()]
    for i, eixo in enumerate("XYZ"):
        real = max(b[i] for _, b in lims) - min(a[i] for a, _ in lims)
        alvo = dados["tamanho_total_cm"][i]
        if abs(real - alvo) > TOL_CM:
            erros.append(f"total em {eixo}: as partes somam {real:.2f} cm, o alvo e {alvo} cm")
    return erros


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        dados = json.load(f)
    erros = validar(dados)
    for e in erros:
        print("ERRO", e)
    if erros:
        sys.exit(1)
    print(f"OK {len(dados['partes'])} partes, todas presas e dentro do tamanho total")


if __name__ == "__main__":
    main()
