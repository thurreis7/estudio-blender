---
name: referencia-mensuravel
description: Transforma ideia, foto ou desenho em vistas planas e em um partes.json com medidas, posição, cor, material e encaixe de cada parte. Use antes de modelar qualquer objeto no Blender, ou quando partes flutuam, se atravessam ou saem do tamanho.
---

# Referência que dá para medir

Foto em perspectiva serve para olhar, não para medir. Quem mede em perspectiva chuta, e a peça flutua.

## 1. Vistas planas

Consiga frente, lado e topo em `ref/frente.png`, `ref/lado.png`, `ref/cima.png`. Se não houver, entregue este pedido para o dono usar no gerador de imagem dele:

```
Vista ortográfica de [frente/lado direito/topo] de [objeto], câmera reta, sem perspectiva.
Fundo branco liso, luz uniforme, sem sombra e sem reflexo.
Mesma escala nas três vistas. Nada cortado nas bordas. Sem texto nem logotipo.
```

Confira antes de usar: as vistas mostram o mesmo objeto, com as mesmas peças? Discordaram? Escreva no `PROJETO.md` qual vale.

Objeto com mecanismo (dobradiça, junta, pistão): peça também um close de cada mecanismo, de frente e de lado. Parte que não dá para entender pela referência é referência faltando, não licença para inventar.

## 2. Escala

Ache uma medida real e tire o resto dela por proporção em pixels. Referências úteis: cartão de banco 8,56 x 5,4 cm, porta 2,1 m, folha A4 21 x 29,7 cm.

## 3. partes.json

```json
{"nome": "tela", "tamanho_cm": [19, 0.6, 14], "posicao_cm": [-3, -5.7, 5],
 "cor": "#0B1B2B", "material": "plastico_brilho", "prende_em": "corpo",
 "encaixe_cm": 0, "eixo_explosao": [0, -1, 0]}
```

- `tamanho_cm`: X largura, Y profundidade, Z altura, com a peça já na posição final.
- `posicao_cm`: centro da base da parte, medido a partir do centro da base do objeto. A frente é -Y.
- `prende_em`: a parte que segura esta, ou `"chao"`. É o que permite medir se algo flutua.
- `encaixe_cm`: quanto a peça pode entrar na outra (pino, parafuso). Zero se só encosta.
- `eixo_explosao`: direção em que ela sai na vista explodida.
- `material`: `plastico_fosco`, `plastico_brilho`, `borracha`, `metal_escovado`, `metal_polido`, `vidro`, `luz`.

Uma parte é o que seria uma peça separada no objeto de verdade. Comece pelo que muda a silhueta.

## 4. Portão 1

Rode `python ferramentas/validar_partes.py partes.json` até passar. Mostre a lista em tabela e espere o OK. Número errado aqui custa uma linha; depois de modelar, custa refazer.
