from apoio import chanfro, cilindro


def construir(p):
    d, comp, _ = p["tamanho_cm"]
    return chanfro(cilindro(p["nome"], d, comp, eixo="Y", lados=48), 0.25, 3)
