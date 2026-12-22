# Como funciona

## A ideia em um minuto

O Claude não clica no Blender. Ele escreve Python, o Blender executa, e o resultado volta como imagem e número.

```
VOCÊ      diz o que quer e uma medida real
  ▼
CLAUDE    escreve as medidas, depois o código de cada parte
  ▼
BLENDER   constrói, mede e renderiza, sem abrir janela
  ▼
CLAUDE    compara com a referência. Errado? corrige, até 3 vezes
  ▼
VOCÊ      aprova no portão, e só aí avança
```

## As quatro regras que sustentam tudo

1. **Régua ou escultura.** Dá para medir com régua? Código. Precisa esculpir? Gerador de 3D, e o Claude limpa e anima. É gosto? Você decide.
2. **Número antes de forma.** A lista de medidas é aprovada antes de existir qualquer malha.
3. **Uma parte por vez.** Pedido grande enche o contexto e o Claude esquece o começo.
4. **Olhar e medir.** A imagem mostra o feio. O número mostra o que está 1 cm fora. Um não substitui o outro.

A quarta regra apareceu no próprio teste deste repositório: os números aprovaram o monitor de exemplo, e só a imagem mostrou que a alça estava com a cor errada.

## Dois jeitos de ligar o Claude ao Blender

| | Sem janela (padrão aqui) | MCP for Blender |
|---|---|---|
| Como é | o Claude roda scripts e abre as imagens | o Claude mexe no Blender que está aberto na sua tela |
| Bom para | projeto grande, repetição, render longo | aprender, explorar, ajuste fino ao vivo |
| Instalar | só o Blender | `uvx mcp-for-blender setup` |
| Cuidado | um render por vez na máquina | executa qualquer Python que o Claude mandar: salve antes. Só uma sessão conectada |

O artigo original cita o pacote `blender-mcp`. Ele mudou de nome para `mcp-for-blender`; o antigo continua funcionando. A partir da versão 2.4.0 a licença é GPL-3.0.

## Vocabulário mínimo

| Termo | O que é |
|---|---|
| Malha | a forma, feita de triângulos |
| Chanfro (bevel) | quina arredondada |
| Material procedural | cor e textura por fórmula, sem imagem |
| Assar (bake) | transformar detalhe em imagem para o modelo ficar leve |
| Armature, pesos | o esqueleto, e quanto cada osso puxa cada ponto |
| Eevee / Cycles | render rápido para prévia / render realista para o final |
| GLB, FBX, STL | arquivo para site, jogo e impressora 3D |
