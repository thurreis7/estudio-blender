"""python -m unittest discover -s ferramentas -p "teste_*.py" """
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from validar_partes import validar  # noqa: E402

BASE = {
    "tamanho_total_cm": [10, 10, 7],
    "partes": [
        {"nome": "base", "tamanho_cm": [10, 10, 2], "posicao_cm": [0, 0, 0], "prende_em": "chao"},
        {"nome": "torre", "tamanho_cm": [4, 4, 5], "posicao_cm": [0, 0, 2], "prende_em": "base"},
    ],
}


class Validar(unittest.TestCase):
    def setUp(self):
        self.d = copy.deepcopy(BASE)

    def test_certo(self):
        self.assertEqual(validar(self.d), [])

    def test_parte_flutuando(self):
        self.d["partes"][1]["posicao_cm"][2] = 3
        self.assertIn("flutua a 1.00 cm", validar(self.d)[0])

    def test_pai_inexistente(self):
        self.d["partes"][1]["prende_em"] = "nada"
        self.assertIn("nao existe", validar(self.d)[0])

    def test_corrente_circular(self):
        self.d["partes"][0]["prende_em"] = "torre"
        self.assertTrue(any("nunca chega ao chao" in e for e in validar(self.d)))

    def test_total_errado(self):
        self.d["tamanho_total_cm"][2] = 9
        self.assertIn("total em Z", validar(self.d)[0])

    def test_nome_invalido_e_repetido(self):
        self.d["partes"][1]["nome"] = "Alça"
        self.assertIn("minusculo", validar(self.d)[0])
        self.d["partes"][1]["nome"] = "base"
        self.assertTrue(any("repetido" in e for e in validar(self.d)))

    def test_medida_ausente(self):
        del self.d["partes"][1]["tamanho_cm"]
        self.assertIn("tamanho_cm", validar(self.d)[0])


class NovoProjeto(unittest.TestCase):
    def rodar(self, pasta, *extra):
        return subprocess.run([sys.executable, os.path.join(AQUI, "novo_projeto.py"), pasta, *extra],
                              capture_output=True, text=True, encoding="utf-8")

    def test_cria_e_nao_sobrescreve(self):
        with tempfile.TemporaryDirectory() as raiz:
            os.mkdir(os.path.join(raiz, ".claude"))
            cfg = os.path.join(raiz, ".claude", "settings.json")
            with open(cfg, "w", encoding="utf-8") as f:
                json.dump({"env": {"X": "1"}, "enabledPlugins": {"outro@loja": True}}, f)
            r = self.rodar(raiz, "--nome", "Teste", "--porte", "G", "--ligar-plugin")
            self.assertEqual(r.returncode, 0, r.stderr)
            alvo = os.path.join(raiz, "3d")
            for arq in ("CLAUDE.md", "PROJETO.md", "CRONOGRAMA.md", "partes.json", "ferramentas/ciclo.py"):
                self.assertTrue(os.path.isfile(os.path.join(alvo, arq)), arq)
            with open(cfg, encoding="utf-8") as f:
                novo = json.load(f)
            self.assertEqual(novo["env"], {"X": "1"})
            self.assertTrue(novo["enabledPlugins"]["outro@loja"])
            self.assertTrue(novo["enabledPlugins"]["estudio-blender@estudio-blender"])
            with open(os.path.join(alvo, "PROJETO.md"), "w", encoding="utf-8") as f:
                f.write("meu texto")
            self.assertNotEqual(self.rodar(raiz).returncode, 0)
            with open(os.path.join(alvo, "PROJETO.md"), encoding="utf-8") as f:
                self.assertEqual(f.read(), "meu texto")

    def test_sem_ligar_plugin_nao_mexe_na_configuracao(self):
        with tempfile.TemporaryDirectory() as raiz:
            self.assertEqual(self.rodar(raiz).returncode, 0)
            self.assertFalse(os.path.exists(os.path.join(raiz, ".claude")))


if __name__ == "__main__":
    unittest.main()
