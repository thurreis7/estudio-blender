---
name: modelar-por-partes
description: Modela objetos de superfície dura no Blender por código, uma parte por vez, com medida e prévia a cada rodada. Use para construir ou corrigir aparelhos, móveis, embalagens, veículos, prédios e ruas a partir de um partes.json.
---

# Modelar uma parte por vez

Pedir o objeto inteiro de uma vez enche o contexto de imagens e o Claude esquece as primeiras peças.

## Uma parte

Escreva `partes/<nome>.py` com uma função:

```python
from apoio import caixa, chanfro, cortar

def construir(p):                       # p = a linha da parte no partes.json
    corpo = caixa(p["nome"], p["tamanho_cm"])
    cortar(corpo, caixa("corte", [19.2, 1.2, 14.2], [-3, -6, 2.9]))
    return chanfro(corpo, 0.35)         # corte primeiro, chanfro depois
```

- Origem no centro da base, já na orientação final. O montador posiciona.
- `apoio.py` tem `caixa`, `cilindro`, `chanfro`, `cortar`, `juntar` e `material`. Forma diferente: `bmesh` direto.
- Contorno irregular: limiarize a vista plana, trace, simplifique para cerca de 30 pontos e extrude.
- Toda quina recebe chanfro. Quina viva é o que mais denuncia computação gráfica.
- Peça repetida nasce de laço ou função com parâmetros, nunca copiada.

## A rodada

```
python ferramentas/bl.py ferramentas/ciclo.py -- --projeto . --so <nome>
```

1. Leia `previas/<nome>/relatorio.json`. Erro de medida se corrige antes de olhar a imagem.
2. Abra as 4 prévias ao lado da referência e liste as diferenças em cm.
3. Corrija e repita. **Máximo de 3 rodadas**; depois pare e mostre o que falta.

Para conferir o encaixe com a vizinha: `--so <nome>,<parte em que prende>`.

## A montagem

```
python ferramentas/bl.py ferramentas/ciclo.py -- --projeto .
```

O relatório reprova quando: medida ou posição fora de 0,1 cm, parte flutuando, parte atravessando outra além do `encaixe_cm`, triângulos acima do limite, tamanho total errado. Aviso de aresta aberta importa se o destino for impressão 3D.

A primeira montagem sempre sai mais simples que a referência. Planeje uma **segunda passada** só de detalhe: parafusos, frisos, vãos, desgaste. Ela não é conserto, é etapa.

## Prédios e ruas

Um arquivo `predios.py` com uma função por tipo (casa, loja, torre) e parâmetros de largura, profundidade, andares, telhado, cor e semente. Gere 10 variações em fila e mostre antes de montar a rua. Na rua, vizinho nunca repete. Prédio e mobiliário urbano não vão para gerador de imagem para 3D: ele devolve bases quase quadradas e um ônibus esticado fica achatado.
