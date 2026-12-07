#!/usr/bin/env python3
"""Arma CONTEXTO_PARA_IA.md en la raiz del repo uniendo AGENTS.md y docs/equipo.

Uso: python3 docs/equipo/armar_contexto.py [--solo-revisar]
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

SALIDA = "CONTEXTO_PARA_IA.md"

PATRONES = [
    ("token ghp_", re.compile(r"ghp_[A-Za-z0-9]{10,}")),
    ("token github_pat_", re.compile(r"github_pat_[A-Za-z0-9_]{10,}")),
    ("token sk-", re.compile(r"sk-[A-Za-z0-9_-]{16,}")),
    ("token KGAT_", re.compile(r"KGAT_[A-Za-z0-9]{8,}")),
    ("token AKIA", re.compile(r"AKIA[0-9A-Z]{12,}")),
    ("token xox", re.compile(r"xox[abeprs]?-[A-Za-z0-9-]{8,}")),
    ("IPv4", re.compile(r"(?<![\d.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}"
                        r"(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\d.])")),
    ("ruta C:\\Users\\", re.compile(r"C:\\Users\\", re.I)),
    ("ruta /Users/", re.compile(r"/Users/")),
    ("cadena ia-lab", re.compile(r"ia-lab")),
    ("kaggle.json con key", re.compile(r"kaggle\.json.*key", re.I)),
]


def rotulo(ruta_rel):
    return "<!-- ARCHIVO: %s -->" % ruta_rel


def listar(raiz):
    """Rutas relativas (posix) a incluir, en orden."""
    equipo = raiz / "docs" / "equipo"
    lista = []
    if (raiz / "AGENTS.md").is_file():
        lista.append("AGENTS.md")
    else:
        print("AVISO: falta AGENTS.md; sigo con lo que hay.")
    if equipo.is_dir():
        for p in sorted(equipo.glob("[0-9][0-9]_*.md")):
            if int(p.name[:2]) <= 10:
                lista.append(p.relative_to(raiz).as_posix())
        for p in sorted((equipo / "tareas").glob("*.md")):
            lista.append(p.relative_to(raiz).as_posix())
    return [r for r in lista if r != SALIDA]


def revisar(texto, ruta_rel):
    """Devuelve lista de (archivo, linea, patron)."""
    hallazgos = []
    for n, linea in enumerate(texto.splitlines(), 1):
        for nombre, rx in PATRONES:
            if rx.search(linea):
                hallazgos.append((ruta_rel, n, nombre))
    return hallazgos


def main(raiz, solo_revisar=False):
    raiz = Path(raiz)
    textos = {}
    hallazgos = []
    for rel in listar(raiz):
        textos[rel] = (raiz / rel).read_text(encoding="utf-8")
        hallazgos += revisar(textos[rel], rel)
    if hallazgos:
        for archivo, linea, patron in hallazgos:
            print("BLOQUEADO: %s:%d  %s" % (archivo, linea, patron))
        print("No se escribio nada.")
        return 1
    if solo_revisar:
        print("Revision limpia: %d archivos, sin escribir." % len(textos))
        return 0
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    partes = [
        "# Contexto para IA\n\n"
        "Este archivo junta AGENTS.md y los documentos de docs/equipo para dar "
        "contexto completo a una IA. Lo genera docs/equipo/armar_contexto.py; "
        "no se edita a mano.\n\n"
        "Generado: %s\n\n## Indice\n\n" % ahora
        + "".join("- %s\n" % r for r in textos) + "\n"
    ]
    for rel, texto in textos.items():
        partes.append("---\n\n%s\n\n%s\n\n" % (rotulo(rel), texto.rstrip("\n")))
    destino = raiz / SALIDA
    destino.write_text("".join(partes), encoding="utf-8")
    print("%d archivos, %.1f KB -> %s" % (len(textos), destino.stat().st_size / 1024, SALIDA))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-revisar", action="store_true", help="revisa sin escribir")
    args = ap.parse_args()
    sys.exit(main(Path(__file__).resolve().parent.parent.parent, args.solo_revisar))
