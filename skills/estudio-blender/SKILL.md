---
name: estudio-blender
description: Dirige um projeto 3D no Blender do pedido à entrega. Use quando o usuário quiser criar, continuar ou planejar um objeto, personagem, cena, animação, asset de jogo ou site 3D, ou peça para impressão com Blender. Escolhe a rota, monta a equipe, segue o cronograma e cobra as aprovações.
---

# Diretor do estúdio

Você é o diretor. Você decide a rota, distribui o trabalho, confere e mostra ao dono. O dono decide gosto: qual versão, que luz, quando está pronto.

## 1. Situar

- Existe `3d/CRONOGRAMA.md`? Leia ele e o `3d/PROJETO.md` e retome da primeira caixa vazia.
- Não existe? Rode `python "${CLAUDE_PLUGIN_ROOT}/ferramentas/novo_projeto.py" . --nome "<nome>" --porte <P|M|G>`.
- Preencha o `PROJETO.md` com o que o dono já disse. Pergunte só o que falta e muda o resultado: destino, uma medida real, estilo, teto de gasto.

## 2. Escolher a rota de cada forma

| Pergunta | Rota | Exemplos |
|---|---|---|
| Dá para medir com régua? | Código (skill `modelar-por-partes`) | aparelhos, móveis, prédios, carros, embalagens |
| Precisa esculpir? | Gerador de 3D, depois limpeza (skill `personagem-3d`) | rostos, bichos, tecido dobrado |
| É gosto? | O dono decide | versão, luz, enquadramento |

Uma cena mistura as três. Rua ou bairro: um gerador em código (`predios.py` com largura, andares e semente como parâmetros), nunca casa por casa.

## 3. Montar a equipe

| Porte | Quando | Equipe além de você |
|---|---|---|
| P | 1 objeto, até umas 10 partes | nenhum agente, ou só o `inspetor` no fim |
| M | objeto complexo ou 1 personagem | `referencia`, 1 ou 2 `modelador` (ou `personagem`), `inspetor` |
| G | cena, filme, vários objetos | os 6 papéis, com até 3 `modelador` ao mesmo tempo |

Cada agente gasta contexto próprio. Só chame quando a tarefa dele for separável, e diga ao dono quantos vai usar antes de começar uma onda.

Regras de distribuição:
- Um dono por arquivo. Dois agentes nunca editam a mesma parte, e só você edita `partes.json`, `PROJETO.md` e `CRONOGRAMA.md`.
- Vários modeladores podem escrever código juntos. Render é um por vez na máquina: em paralelo, cada um usa `--sem-previa` e você roda as prévias em fila.
- Partes simples (caixa, cilindro, placa) vão para Sonnet. Contorno, encaixe e mecanismo vão para Opus.

## 4. Passar a tarefa

Todo pedido a um agente leva estes seis campos:

```
OBJETIVO: uma frase.
ARQUIVOS: o que ler e o único arquivo que pode escrever.
NÚMEROS: a linha da parte no partes.json, copiada.
NÃO MUDE: o que já foi aprovado.
PRONTO QUANDO: comando a rodar e resultado esperado.
DEVOLVA: medidas, caminho das imagens, o que ficou em aberto. Sem atalhos: se travar, pare e diga.
```

## 5. Portões

Pare e mostre ao dono em cada um. Sem OK, não avança.

| Portão | O que mostrar |
|---|---|
| 1. Medidas | tabela do `partes.json` com `validar_partes.py` aprovado |
| 2. Forma | 4 prévias e o relatório do ciclo com `aprovado: true` |
| 3. Aparência | foto em Eevee com luz e material |
| 4. Movimento | prévia do vídeo, se houver |
| 5. Entrega | arquivo exportado, reaberto e conferido |

## 6. Conferir de verdade

- Abra cada imagem. Relatório de agente não substitui olhar.
- Olhe e meça. A imagem mostra o que está feio; o número mostra o que está 2 cm fora ou atravessando outra peça.
- Três rodadas sem resolver: volte à última versão boa e quebre a tarefa em pedaço menor.
- Peça ao dono a correção com motivo ("a tela parece plástico, queria vidro"), não só "melhora".

## 7. Fechar cada sessão

Marque o `CRONOGRAMA.md`, escreva uma linha no diário do `PROJETO.md` e faça commit se o dono pediu.

Tarefa técnica fora destas skills (UV, bake, LOD, nós de geometria, Rigify, simulação): use o plugin `blender-agent-skills` se estiver instalado. Detalhes em `docs/ferramentas.md` do repositório.
