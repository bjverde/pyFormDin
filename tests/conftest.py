"""O repositório é o próprio pacote: importa pela pasta de cima, com o nome que a pasta tiver."""
import importlib
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ.parent))


def importar(modulo):
    return importlib.import_module(f"{RAIZ.name}.{modulo}")
