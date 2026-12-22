# Ferramentas

Licença e atividade conferidas no GitHub em 22/12/2026.

## O que usar

| Ferramenta | Para quê | Licença | Recomendação |
|---|---|---|---|
| [blender-skills](https://github.com/EL4CTEO/blender-skills) | 28 skills técnicas: UV, bake, LOD, Rigify, nós de geometria, simulação | MIT | **instale junto** em projeto M ou G |
| [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) | Claude na janela aberta do Blender | GPL-3.0 (até 2.3.4, MIT) | quando quiser assistir |
| [glTF-Transform](https://github.com/donmccurdy/glTF-Transform) | comprimir GLB | MIT | toda entrega para site |
| [meshoptimizer](https://github.com/zeux/meshoptimizer) | reduzir e comprimir malha | MIT | jogos |
| [AutoRemesher](https://github.com/huxingyi/autoremesher) | refazer topologia de malha gerada | MIT | personagem |
| [xatlas](https://github.com/jpcy/xatlas) | abrir UV | MIT | sem atualização desde 2024 |
| [build123d](https://github.com/gumyr/build123d) | peça mecânica com corte e filete exatos | Apache-2.0 | impressão 3D e encaixe |
| [Material Maker](https://github.com/RodZill4/material-maker) | textura procedural | MIT | opcional |
| [Building Tools](https://github.com/ranjian0/building_tools) | prédios | MIT | opcional |
| [PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab) | reparar malha | GPL-3.0 | opcional |
| [RetopoFlow](https://github.com/CGCookie/retopoflow) | topologia à mão | verifique no repositório | opcional |
| [ArmorPaint](https://github.com/armory3d/armorpaint) | pintura de textura | verifique no repositório | opcional |
| [Tripo para Blender](https://github.com/Tripo-Developer/tripo-3d-for-blender) e [SDK](https://github.com/Tripo-Developer/tripo-python-sdk) | gerar modelo a partir de imagem | verifique no repositório | pago por uso |

Instalar o blender-skills, dentro do Claude Code:

```
/plugin marketplace add EL4CTEO/blender-skills
/plugin install blender-agent-skills@blender-agent-skills
```

## Métodos para estudar

- [AnyMachine](https://github.com/apekshik/anymachine) (MIT): máquina que anda, a partir de uma imagem, com 160 partes. Melhor exemplo de referência antes de geometria e de segunda passada planejada.
- [blender-cinematic-loops](https://github.com/amirmushichge/blender-cinematic-loops): direção de vídeo em laço. Sem licença declarada: estude, não copie.

## Esta máquina

Ryzen 5 8600G com Radeon 760M integrada, Blender 5.3.

- Prévia no processador: cerca de 2 a 3 s por vista de 768 px depois da primeira.
- Primeiro render em Eevee sem janela demora para partir: 22 s com OpenGL. Com o modo padrão, passou de 110 s com outro Blender aberto. Por isso o `bl.py` usa OpenGL no Windows.
- Hunyuan3D local não é opção: precisa de NVIDIA. Personagem vai pelo Tripo.
- Filme em Cycles é lento aqui. Meça 5 quadros antes de prometer prazo.
