from apoio import caixa, chanfro, juntar


def construir(p):
    tx, ty, tz = p["tamanho_cm"]
    alt = (tz - 2 * 0.8) / 3
    return juntar(p["nome"], [chanfro(caixa(f"t{i}", [tx, ty, alt], [0, 0, i * (alt + 0.8)]), 0.15, 2)
                              for i in range(3)])
