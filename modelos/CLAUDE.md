# 3D: {{NOME}}

Trabalhe de dentro desta pasta (`3d/`). Contexto do projeto: `PROJETO.md`. Onde paramos: `CRONOGRAMA.md`.

## Regras que não mudam
- Medidas em centímetros no `partes.json`, malha em metros. Origem no centro da base, Z para cima, frente em -Y.
- O `partes.json` é a fonte da verdade. Mudou uma medida? Muda lá primeiro, com o OK do dono.
- Cada parte é um arquivo `partes/<nome>.py` com `construir(p)`. Um agente mexe em uma parte por vez.
- Nada de modelo, textura ou imagem baixada da internet sem o dono aprovar a licença.
- Máximo de 3 rodadas de correção por parte. Na terceira, pare e mostre o que falta.
- Um render por vez na máquina. Mais de dois minutos: em segundo plano.
- Render final (Cycles) só depois do OK na prévia (Eevee).
- "Pronto" exige o relatório do ciclo com `"aprovado": true` e a imagem aberta e olhada.

## Comandos
```
python ferramentas/validar_partes.py partes.json
python ferramentas/bl.py ferramentas/ciclo.py -- --projeto . --so <parte>
python ferramentas/bl.py ferramentas/ciclo.py -- --projeto .
python ferramentas/bl.py ferramentas/cena.py -- --blend saida/montagem.blend --modo foto
python ferramentas/bl.py ferramentas/exportar.py -- --blend saida/montagem.blend --alvo web
```
