# Estúdio Blender

Um estúdio 3D dentro do Claude Code: você descreve, o Claude escreve o código, o Blender constrói, e ninguém avança sem a sua aprovação.

![Monitor de exemplo, montado e em vista explodida](docs/exemplo.png)

O monitor acima foi feito inteiro por este repositório, sem modelo baixado. O código dele está em [`exemplo/`](exemplo).

## O que tem aqui

| Parte | Conteúdo |
|---|---|
| **6 skills** | diretor, referência, modelagem, personagem, luz e render, exportação |
| **6 agentes** | `referencia`, `modelador`, `personagem`, `luz-camera`, `inspetor`, `exportador` |
| **3 cronogramas** | porte P, M e G, em ondas, com 5 portões de aprovação |
| **Scripts** | montam, medem folga e invasão, renderizam, exportam e reabrem o arquivo |

## Usar em um projeto seu

Precisa de [Blender 5.x](https://www.blender.org/download/), Python 3.10+ e Claude Code. O ffmpeg é opcional, para vídeo.

```powershell
gh repo clone thurreis7/estudio-blender C:\dev\estudio-blender
```

Instale uma vez, para valer em todas as pastas:

```powershell
claude plugin marketplace add C:\dev\estudio-blender
```

```powershell
claude plugin install estudio-blender@estudio-blender --scope user
```

Em cada projeto que precisar de 3D:

```powershell
python C:\dev\estudio-blender\ferramentas\novo_projeto.py C:\dev\meu-projeto --nome "Meu objeto" --porte P
```

Isso cria a pasta `3d/` no projeto. Abra o Claude Code na pasta do projeto e escreva:

```
/estudio-blender:estudio-blender quero um [objeto] para [site/jogo/vídeo/impressão]. Ele tem [medida real].
```

## O caminho

```
medidas ─▶ PORTÃO 1 ─▶ forma ─▶ PORTÃO 2 ─▶ aparência ─▶ PORTÃO 3 ─▶ movimento ─▶ PORTÃO 4 ─▶ entrega ─▶ PORTÃO 5
```

A regra que decide quase tudo: **dá para medir com régua? Código. Precisa esculpir? Gerador. É gosto? Você.**

## Ler nesta ordem

1. [Como funciona](docs/como-funciona.md)
2. [Equipe e cronograma](docs/equipe-e-cronograma.md)
3. [Custos](docs/custos.md)
4. [Ferramentas](docs/ferramentas.md)
5. [Fontes e créditos](docs/fontes.md)

## Rodar o exemplo

```powershell
python ferramentas\bl.py ferramentas\ciclo.py -- --projeto exemplo
```

```powershell
python ferramentas\bl.py ferramentas\cena.py -- --blend exemplo\saida\montagem.blend --modo explodida
```

Blender fora do lugar padrão? Defina a variável `BLENDER_EXE`.

## O que já foi testado e o que não foi

Testado no Blender 5.3, Windows, placa AMD integrada: criação de projeto, ciclo de montagem, reprovação de defeitos plantados, foto, explosão, vídeo e exportação nos três formatos.

Ainda não testado: a equipe de agentes trabalhando junta em um projeto real, a etapa de personagem e a abertura dos arquivos em Unity, Unreal, Roblox e fatiador. macOS e Linux também não.

## Licença

MIT para o que está aqui. As ferramentas citadas têm licença própria.
