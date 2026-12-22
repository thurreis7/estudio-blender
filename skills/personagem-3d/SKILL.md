---
name: personagem-3d
description: Leva personagem, bicho ou forma orgânica do desenho ao modelo com esqueleto e animação. Gerador faz a forma; Claude limpa, monta ossos, pesos e clipes no Blender. Use para mascotes, personagens de jogo, criaturas, e para roupa que estica ou malha que rasga.
---

# Personagem

Personagem feito só em código sai com cara de robô de brinquedo. O gerador faz a forma, o Claude faz todo o resto.

## 1. Folha de vistas

```
Folha de personagem: frente, lado direito e costas, corpo inteiro, mesma altura, ortográfica.
Pose em A, braços afastados do corpo, pernas separadas, MÃOS VAZIAS e abertas.
Fundo cinza claro liso, luz uniforme, sem sombra, sem texto.
Cor de cada peça de roupa: [liste].
```

- Mão vazia sempre: o que estiver na mão funde com ela. Objeto vai em folha própria.
- Mande 3 ou 4 vistas verdadeiras. Só com a frente, o gerador inventa as costas.
- Lado esquerdo que é o espelho do direito não serve.

## 2. Gerar

| Rota | Custo | Observação |
|---|---|---|
| Tripo (API) | cerca de US$ 0,20 a 0,60 por modelo | pago: peça o OK do dono com o valor antes de cada geração |
| Hunyuan3D local | sem taxa | exige placa NVIDIA; confira a licença |

Cada vista vai no campo do lado que ela mostra. Vista trocada gera um segundo rosto na nuca. A chave da API fica em variável de ambiente: nunca em arquivo do projeto, nunca impressa.

## 3. Limpar (antes de qualquer osso)

Virar para a frente do projeto, pés em z = 0, altura real, aplicar transformações. Unir vértices duplicados, recalcular normais, listar buracos e partes soltas. Reduzir uma cópia e assar cor e normal do original nela.

Limites de partida: Roblox até 20 mil por malha, herói de jogo 40 a 70 mil, multidão 3 mil.

## 4. Separar e achar juntas

- Marque cada face como uma parte (cabeça, tronco, braço, mão, perna, casaco), usando cor **e** posição.
- Renderize frente e lado com grade de 5 cm, escreva `juntas.json` em metros e desenhe os pontos por cima. O dono confere os pontos antes dos ossos.
- Use nomes do Mixamo (`Hips`, `Spine`, `LeftArm`) para o Unity reconhecer sozinho.

## 5. Pesos por regra

Pesos automáticos primeiro, depois corrija por código:
- tronco, gola e casaco têm peso 0 em osso de braço;
- cabeça, mãos e cinto ficam 100% no próprio osso (o cinto no quadril);
- pano comprido ganha 2 ossos próprios, frente e costas;
- no máximo 4 ossos por vértice, normalizado;
- nunca suavize peso entre duas partes marcadas: é daí que saem os espinhos.

Falhou no automático? Ligue os ossos a uma cópia em voxel e transfira os pesos.

## 6. Poses de prova

Braços a 90 graus, braços à frente, um passo com cada perna, cabeça a 60 graus. Em cada pose imprima a aresta mais esticada em relação ao repouso e os 10 piores vértices com o osso deles. Máximo de 3 rodadas.

## 7. Clipes

Todos partem da mesma pose de repouso. Joelho e cotovelo dobram para um lado só. Pé no chão com IK. Confira por número: deslizamento do pé, ponto mais baixo acima do piso, último quadro igual ao primeiro nos ciclos. Depois assista.

Para FBX, exporte cada clipe como faixa NLA e reabra o arquivo para contar os clipes.
