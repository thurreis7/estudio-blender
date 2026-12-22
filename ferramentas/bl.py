"""Roda um script no Blender sem abrir janela.

Uso: python ferramentas/bl.py ferramentas/ciclo.py -- --projeto .
Acha o Blender por BLENDER_EXE, PATH ou pasta padrao do sistema.
Sai com codigo diferente de zero se o script falhar.
"""
import glob
import os
import re
import shutil
import subprocess
import sys


def achar_blender():
    exe = os.environ.get("BLENDER_EXE")
    if exe:
        if not os.path.isfile(exe):
            sys.exit(f"BLENDER_EXE aponta para um arquivo que nao existe: {exe}")
        return exe
    padroes = [
        r"C:\Program Files\Blender Foundation\Blender *\blender.exe",
        "/Applications/Blender.app/Contents/MacOS/Blender",
    ]
    achados = [p for padrao in padroes for p in glob.glob(padrao)]
    if achados:
        # maior versao primeiro (5.10 > 5.9)
        return max(achados, key=lambda p: [int(n) for n in re.findall(r"\d+", p)])
    exe = shutil.which("blender")
    if exe:
        return exe
    sys.exit("Blender nao encontrado. Instale ou defina BLENDER_EXE.")


def avisar_se_ocupado():
    """Dois renders juntos ficam muito mais lentos. So avisa: o outro pode ser de outra sessao."""
    if os.name != "nt":
        return
    lista = subprocess.run(["tasklist", "/FI", "IMAGENAME eq blender.exe", "/NH"],
                           capture_output=True, text=True, errors="replace").stdout
    if "blender.exe" in lista.lower():
        print("AVISO outro Blender esta aberto nesta maquina: o render pode demorar bem mais", flush=True)


def main():
    args = sys.argv[1:]
    if args == ["--onde"]:
        print(achar_blender())
        return
    if not args:
        sys.exit(__doc__)
    script, resto = args[0], args[1:]
    if resto[:1] == ["--"]:
        resto = resto[1:]
    if not os.path.isfile(script):
        sys.exit(f"Script nao encontrado: {script}")
    # No Windows o OpenGL parte bem mais rapido que o Vulkan em segundo plano
    placa = ["--gpu-backend", "opengl"] if os.name == "nt" else []
    cmd = [achar_blender(), *placa, "-b", "--factory-startup", "--python-exit-code", "1",
           "--python", script, "--", *resto]
    avisar_se_ocupado()
    processo = subprocess.Popen(cmd)
    try:
        sys.exit(processo.wait())
    except KeyboardInterrupt:
        processo.kill()
        sys.exit("Interrompido")


if __name__ == "__main__":
    main()
