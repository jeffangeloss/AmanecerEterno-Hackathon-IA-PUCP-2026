"""Baja los pesos del modelo final y los verifica contra models/final/manifest.json (MD5 y tamaño).

    python models/descargar_pesos.py                 # verifica; si falta algo, baja el Release y extrae lo que falta
    python models/descargar_pesos.py --verificar     # solo verifica, sin red
    python models/descargar_pesos.py --zip RUTA.zip  # usa un zip ya descargado en vez de bajarlo

Solo biblioteca estándar. Es idempotente: si los 39 archivos ya coinciden con el manifiesto no baja nada.
El zip del Release (models_final.zip) trae la carpeta final/ con los mismos archivos del manifiesto.
"""
import argparse
import hashlib
import json
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

URL = 'https://github.com/jeffangeloss/AmanecerEterno-Hackathon-IA-PUCP-2026/releases/download/pesos-v1/models_final.zip'
MODELS = Path(__file__).resolve().parent


def md5(ruta, bloque=1 << 22):
    h = hashlib.md5()
    with open(ruta, 'rb') as f:
        for b in iter(lambda: f.read(bloque), b''):
            h.update(b)
    return h.hexdigest()


def verificar(destino, archivos):
    """Devuelve la lista de (nombre, motivo) de los archivos ausentes o distintos del manifiesto."""
    malos = []
    for nombre, info in archivos.items():
        f = destino / nombre
        if not f.is_file():
            malos.append((nombre, 'falta'))
        elif f.stat().st_size != info['bytes']:
            malos.append((nombre, f"tamaño {f.stat().st_size} != {info['bytes']}"))
        elif md5(f) != info['md5']:
            malos.append((nombre, 'md5 distinto'))
    return malos


def bajar(url, ruta):
    print(f'bajando {url}', flush=True)
    with urllib.request.urlopen(url) as r, open(ruta, 'wb') as f:
        total, hecho, previo = int(r.headers.get('Content-Length') or 0), 0, -1
        for b in iter(lambda: r.read(1 << 20), b''):
            f.write(b)
            hecho += len(b)
            if total and hecho * 10 // total != previo:
                previo = hecho * 10 // total
                print(f'  {hecho / 1e6:.0f} de {total / 1e6:.0f} MB', flush=True)


def extraer(zip_ruta, destino, nombres):
    """Extrae solo los archivos de `nombres`; acepta el zip con o sin la carpeta final/ al inicio."""
    destino = destino.resolve()
    with zipfile.ZipFile(zip_ruta) as z:
        en_zip = {}
        for n in z.namelist():
            rel = n[len('final/'):] if n.startswith('final/') else n
            en_zip[rel] = n
        for nombre in nombres:
            if nombre not in en_zip:
                print(f'  el zip no trae {nombre}')
                continue
            f = (destino / nombre).resolve()
            if destino not in f.parents:
                raise SystemExit(f'ruta fuera de destino: {nombre}')
            f.parent.mkdir(parents=True, exist_ok=True)
            with z.open(en_zip[nombre]) as o, open(f, 'wb') as w:
                for b in iter(lambda: o.read(1 << 22), b''):
                    w.write(b)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--destino', default=str(MODELS / 'final'), help='carpeta de los pesos (por defecto models/final)')
    ap.add_argument('--url', default=URL)
    ap.add_argument('--zip', help='zip local del Release, en vez de bajarlo')
    ap.add_argument('--verificar', action='store_true', help='solo verifica, sin bajar')
    a = ap.parse_args(argv)
    destino = Path(a.destino)
    man = json.loads((destino / 'manifest.json').read_text(encoding='utf-8'))
    archivos = man['archivos']
    malos = verificar(destino, archivos)
    if not malos:
        print(f'OK: {len(archivos)} archivos de {destino.name}/ coinciden con manifest.json ({man["total_bytes"] / 1e6:.0f} MB)')
        return 0
    print(f'{len(malos)} de {len(archivos)} archivos faltan o no coinciden: ' + ', '.join(n for n, _ in malos[:5]) + (' ...' if len(malos) > 5 else ''))
    if a.verificar:
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        z = a.zip or str(Path(tmp) / 'models_final.zip')
        if not a.zip:
            bajar(a.url, z)
        extraer(z, destino, [n for n, _ in malos])
    malos = verificar(destino, archivos)
    for n, motivo in malos:
        print(f'  {n}: {motivo}')
    if malos:
        print(f'ERROR: {len(malos)} archivos siguen sin coincidir con manifest.json')
        return 1
    print(f'OK: {len(archivos)} archivos verificados contra manifest.json')
    return 0


if __name__ == '__main__':
    sys.exit(main())
