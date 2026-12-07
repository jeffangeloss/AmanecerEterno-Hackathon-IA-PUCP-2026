"""Pruebas de armar_contexto.py. Correr desde docs/equipo/: python3 -m unittest"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import armar_contexto as ac


def _repo_falso(raiz, extra=None):
    (raiz / "docs" / "equipo" / "tareas").mkdir(parents=True)
    (raiz / "AGENTS.md").write_text("# Agentes\n", encoding="utf-8")
    (raiz / "docs" / "equipo" / "00_estado.md").write_text("# Estado\n", encoding="utf-8")
    (raiz / "docs" / "equipo" / "tareas" / "T01_x.md").write_text(
        "# Tarea 1\n" + (extra or ""), encoding="utf-8")


def _correr(raiz, **kw):
    with contextlib.redirect_stdout(io.StringIO()) as out, \
            contextlib.redirect_stderr(io.StringIO()):
        codigo = ac.main(raiz, **kw)
    return codigo, out.getvalue()


class ArmarContextoTest(unittest.TestCase):
    def test_genera_con_rotulos_en_orden(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            _repo_falso(raiz)
            codigo, _ = _correr(raiz)
            self.assertEqual(codigo, 0)
            texto = (raiz / "CONTEXTO_PARA_IA.md").read_text(encoding="utf-8")
            pos = [texto.index(ac.rotulo(r)) for r in
                   ("AGENTS.md", "docs/equipo/00_estado.md", "docs/equipo/tareas/T01_x.md")]
            self.assertEqual(pos, sorted(pos))

    def test_ip_falsa_sale_1_y_no_escribe(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            _repo_falso(raiz, extra="host " + ".".join(["10", "20", "30", "40"]) + "\n")
            codigo, salida = _correr(raiz)
            self.assertEqual(codigo, 1)
            self.assertFalse((raiz / "CONTEXTO_PARA_IA.md").exists())
            self.assertIn("T01_x.md", salida)

    def test_solo_revisar_no_escribe(self):
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(t)
            _repo_falso(raiz)
            codigo, _ = _correr(raiz, solo_revisar=True)
            self.assertEqual(codigo, 0)
            self.assertFalse((raiz / "CONTEXTO_PARA_IA.md").exists())


if __name__ == "__main__":
    unittest.main()
