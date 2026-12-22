---
name: exportar-3d
description: Exporta do Blender para site (GLB), motor de jogo (FBX) ou impressora 3D (STL) e reabre o arquivo para provar que saiu certo. Use para entregar um modelo, reduzir peso para web, ou corrigir escala, orientação e malha aberta depois de exportar.
---

# Exportar e provar

Exportar sem reabrir não é entrega. O script exporta, abre em cena vazia e compara medida, partes, triângulos e ossos.

```
python ferramentas/bl.py ferramentas/exportar.py -- --blend saida/montagem.blend --alvo web --max-tris 100000
```

| `--alvo` | Arquivo | Para |
|---|---|---|
| `web` | GLB | three.js, React Three Fiber, model-viewer |
| `engine` | FBX | Unity, Unreal, Roblox |
| `impressao` | STL em mm, sólido único | fatiador |

## Site

- Até 100 mil triângulos e texturas de 1024 px. Mostre o peso do arquivo.
- Comprima com `npx @gltf-transform/cli optimize entrada.glb saida.glb` (baixa o pacote na primeira vez: avise).
- Material procedural não viaja no GLB: só cor, metal, rugosidade e emissão lisos. Precisa do detalhe? Asse em textura antes.

## Jogo

- Escala 1, sem *leaf bones*, *Apply Transform* desligado em malha com esqueleto.
- Clipes: confira a quantidade e o nome depois de reabrir.
- Roblox: até 20 mil triângulos por malha. Coloque um cubo de prova no arquivo e meça lá dentro, porque o importador pode mudar a escala.

## Impressão

- Malha fechada, parede de 2 mm ou mais, base plana.
- Peça que só encosta na vizinha sai solta. Para imprimir em um bloco só, faça as partes se cruzarem 0,1 cm ou mais e declare isso em `encaixe_cm`.
- O script funde tudo e reprova malha aberta e pedaço solto, mas **não mede espessura de parede**: confira no fatiador.
