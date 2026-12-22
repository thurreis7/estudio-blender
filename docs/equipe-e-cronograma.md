# Equipe e cronograma

## Quantos agentes

**Um diretor e seis especialistas.** O diretor é a sua própria conversa no Claude Code. Os seis só entram quando o porte pede.

| Agente | Faz | Não faz | Modelo | Skill |
|---|---|---|---|---|
| Diretor (sessão principal) | rota, distribuição, portões, `partes.json` | decidir gosto por você | Opus 5.6 | `estudio-blender` |
| `referencia` | vistas em medidas | modelar | Opus | `referencia-mensuravel` |
| `modelador` (até 3) | uma parte por vez | mexer na parte de outro | Sonnet; Opus no difícil | `modelar-por-partes` |
| `personagem` | limpeza, ossos, pesos, clipes | gastar com gerador | Opus | `personagem-3d` |
| `luz-camera` | material, luz, foto, filme | mudar a forma aprovada | Opus | `cena-e-render` |
| `inspetor` | achar defeito | corrigir | Opus | lê o relatório do ciclo |
| `exportador` | exportar e reabrir | alterar o original | Sonnet | `exportar-3d` |

Por que não mais: acima de 3 modeladores a placa de vídeo vira fila, e cada agente gasta contexto próprio. Por que o inspetor é separado: quem constrói tende a aprovar o que fez.

Fable 5.2 faz sentido como diretor em trabalho de muitas horas. Custa o dobro do Opus por token.

## Por porte

| Porte | Exemplo | Agentes | Ao mesmo tempo |
|---|---|---|---|
| P | um aparelho, uma embalagem | diretor + `inspetor` | 1 |
| M | mascote, máquina com mecanismo | diretor + 3 ou 4 | até 2 |
| G | cena, filme, conjunto de assets | diretor + 6 papéis | até 3 |

## A sequência

```
Onda 1  medidas      referencia ─────────▶ PORTÃO 1  medidas
Onda 2  forma        modelador x1 a x3 ──▶ inspetor ─▶ PORTÃO 2  forma
                     personagem ─────────┘
Onda 3  aparência    luz-camera ─────────▶ PORTÃO 3  aparência
Onda 4  movimento    luz-camera ─────────▶ PORTÃO 4  movimento
Onda 5  entrega      exportador ─▶ inspetor ─▶ PORTÃO 5  entrega
```

O que pode correr junto: só os agentes da onda 2, cada um no seu arquivo. O resto é em sequência porque um depende do outro.

Os modelos com as caixas para marcar estão em [`modelos/`](../modelos). O `novo_projeto.py` copia o do porte escolhido.

## Prazo

Não há prazo em horas aqui de propósito: depende do objeto, da máquina e de quantas vezes você pede ajuste. Cada cronograma tem uma tabela para anotar o tempo real, e ela vira a sua régua. Como ordem de grandeza, casos publicados pelos próprios autores estão em [custos.md](custos.md).
