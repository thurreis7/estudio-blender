"""Cria a pasta 3d/ dentro de um projeto seu.

Uso: python ferramentas/novo_projeto.py C:\\dev\\meu-projeto --nome "Monitor" --porte P
Porte: P (1 objeto), M (objeto complexo ou personagem), G (cena, filme ou varios objetos).
Nao sobrescreve uma pasta 3d/ que ja exista. --atualizar troca apenas as ferramentas.
--ligar-plugin grava o plugin no projeto; so precisa onde ele nao esta instalado globalmente.
"""
import argparse
import datetime
import json
import os
import shutil
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "thurreis7/estudio-blender"
FERRAMENTAS = ("bl.py", "validar_partes.py", "apoio.py", "ciclo.py", "cena.py", "exportar.py")


def ligar_plugin(projeto):
    """Acrescenta o plugin ao .claude/settings.json sem mexer no que ja existe."""
    caminho = os.path.join(projeto, ".claude", "settings.json")
    cfg = {}
    if os.path.isfile(caminho):
        with open(caminho, encoding="utf-8-sig") as f:
            cfg = json.load(f)
    cfg.setdefault("extraKnownMarketplaces", {}).setdefault(
        "estudio-blender", {"source": {"source": "github", "repo": REPO}})
    cfg.setdefault("enabledPlugins", {}).setdefault("estudio-blender@estudio-blender", True)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
        f.write("\n")


def copiar_ferramentas(alvo):
    os.makedirs(os.path.join(alvo, "ferramentas"), exist_ok=True)
    for f in FERRAMENTAS:
        shutil.copyfile(os.path.join(RAIZ, "ferramentas", f), os.path.join(alvo, "ferramentas", f))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto")
    ap.add_argument("--nome", default="Projeto 3D")
    ap.add_argument("--porte", choices=["P", "M", "G"], default="P")
    ap.add_argument("--atualizar", action="store_true")
    ap.add_argument("--ligar-plugin", action="store_true")
    a = ap.parse_args()
    projeto = os.path.abspath(a.projeto)
    if not os.path.isdir(projeto):
        sys.exit(f"Pasta nao encontrada: {projeto}")
    alvo = os.path.join(projeto, "3d")
    if a.atualizar:
        if not os.path.isdir(alvo):
            sys.exit(f"Nao ha 3d/ em {projeto} para atualizar")
        copiar_ferramentas(alvo)
        print("Ferramentas atualizadas em", alvo)
        return
    if os.path.exists(alvo):
        sys.exit(f"Ja existe {alvo}. Use --atualizar para trocar so as ferramentas.")
    if a.ligar_plugin:
        ligar_plugin(projeto)
    for d in ("partes", "ref", "previas", "saida"):
        os.makedirs(os.path.join(alvo, d))
    copiar_ferramentas(alvo)
    trocas = {"{{NOME}}": a.nome, "{{PORTE}}": a.porte, "{{DATA}}": datetime.date.today().strftime("%d/%m/%Y")}
    modelos = {"CLAUDE.md": "CLAUDE.md", "PROJETO.md": "PROJETO.md", "partes.json": "partes.json",
               "gitignore": ".gitignore", f"CRONOGRAMA-{a.porte}.md": "CRONOGRAMA.md"}
    for origem, destino in modelos.items():
        with open(os.path.join(RAIZ, "modelos", origem), encoding="utf-8") as f:
            texto = f.read()
        for de, para in trocas.items():
            texto = texto.replace(de, para)
        with open(os.path.join(alvo, destino), "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
    print(f"Pronto: {alvo}\nAbra o Claude Code em {projeto} e escreva:\n"
          "  /estudio-blender:estudio-blender vamos comecar o projeto em 3d/")


if __name__ == "__main__":
    main()
