---
name: cena-e-render
description: Material, luz de estúdio, câmera, foto de produto, giro 360, vista explodida, montagem animada e curta-metragem no Blender. Use quando o modelo está pronto e precisa ficar bonito ou ganhar movimento, ou quando o render parece plano, preto, rosa ou falso.
---

# Luz, câmera e movimento

Modelo bom com luz ruim parece barato.

## Comandos prontos

```
python ferramentas/bl.py ferramentas/cena.py -- --blend saida/montagem.blend --modo foto
```

| `--modo` | Resultado |
|---|---|
| `foto` | 3 luzes, fundo infinito, câmera 85 mm, leve desfoque |
| `explodida` | cada parte sai pelo `eixo_explosao` |
| `giro` | 360 graus em 240 quadros |
| `montagem` | começa explodida e monta na ordem do `prende_em` |

Extras: `--motor cycles`, `--res 1920x1080`, `--fundo "#F2F4F7"`, `--abertura 0.8`, `--quadros 1-60`.

**Eevee é prévia. Cycles é final, e só depois do OK.**

## Ordem para ficar realista

1. **Luz e cor primeiro.** Elas viram a base para julgar o resto.
2. **Material.** Variação de rugosidade, marca de dedo, poeira. Textura na escala real (veio de madeira tem milímetros).
3. **Forma.** Chanfro, vão entre peças, leve irregularidade.
4. **Vida.** Objetos levemente tortos, grupos de 3 a 7, nada em fileira.
5. **Acabamento.** Brilho, vinheta e grão quase imperceptíveis.

Mude uma coisa por vez ("luz principal maior e mais perto"), nunca o conjunto todo.

## Objetos sobre objetos

Depois de espalhar itens, lance um raio para baixo de cada um, apoie na superfície e rode a conferência de invasão. Olhar não basta: xícara entrando no parapeito passa despercebida.

## Filme

1. Lista de planos: câmera e lente, o que se move, duração em quadros. Portão com o dono.
2. Um script por plano. Cada quadro depende só do próprio número, sem estado acumulado.
3. Prévia em Eevee de cada plano, portão, só então Cycles.
4. Meça 5 quadros finais e diga ao dono o tempo total antes de iniciar.
5. Render longo em faixas (`--quadros`) para poder retomar.

Nuvem com várias placas acelera, mas custa: mostre o valor e espere o OK.

## Defeitos comuns

| Sintoma | Causa provável |
|---|---|
| Rosa | textura não encontrada: empacote no `.blend` |
| Preto | sem luz, ou câmera dentro de um objeto |
| Mancha escura em face | normal invertida |
| Plano, sem volume | falta contorno, ou o preenchimento está forte demais |
| Bordas de brinquedo | falta chanfro |
