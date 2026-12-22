from apoio import caixa, chanfro


def construir(p):
    return chanfro(caixa(p["nome"], p["tamanho_cm"]), 0.1, 2)
