from apoio import caixa, chanfro, cortar


def construir(p):
    corpo = caixa(p["nome"], p["tamanho_cm"])
    # rebaixo da tela: 19,2 x 14,2 cm, 0,6 cm de fundo, a partir da face da frente (y = -6)
    cortar(corpo, caixa("corte", [19.2, 1.2, 14.2], [-3, -6, 2.9]))
    return chanfro(corpo, 0.35, 3)
