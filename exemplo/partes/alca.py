from apoio import caixa, chanfro, cortar


def construir(p):
    tx, ty, tz = p["tamanho_cm"]
    alca = caixa(p["nome"], p["tamanho_cm"])
    cortar(alca, caixa("vao", [tx - 4, ty * 2, tz - 1.2], [0, 0, -0.1]))
    return chanfro(alca, 0.3, 3)
