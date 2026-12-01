"""Corre de principio a fin el notebook de cada experimento y muestra sus resultados.

Uso, desde la raíz del repositorio:
    python ejecutar.py            # todos los experimentos
    python ejecutar.py exp1       # solo los que empiezan con exp1

Imprime las cifras que cita la bitácora y vuelve a escribir las figuras (exp/*/figs/) y las tablas
(exp/*/tables/). No hace falta Jupyter: las celdas se ejecutan con IPython, que viene con ipykernel
(requirements.txt). Para abrir el notebook con sus gráficas en pantalla, ver el README.
"""
import json
import os
import sys
import time
from pathlib import Path

os.environ["MPLBACKEND"] = "Agg"                    # las figuras se guardan en archivos, sin ventanas
import matplotlib                                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from IPython.core.interactiveshell import InteractiveShell   # noqa: E402

plt.show = lambda *args, **kwargs: None              # el notebook ya guarda cada figura en figs/

RAIZ = Path(__file__).resolve().parent


def ejecutar(nb):
    """Ejecuta las celdas de código del notebook en orden, desde su propia carpeta; se detiene en el primer error."""
    os.chdir(nb.parent)
    InteractiveShell.clear_instance()
    shell = InteractiveShell.instance()
    celdas = [c for c in json.loads(nb.read_text(encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
    for i, c in enumerate(celdas, 1):
        resultado = shell.run_cell("".join(c["source"]))
        plt.close("all")
        if not resultado.success:
            sys.exit(f"\nError en la celda de código {i} de {nb.relative_to(RAIZ)}")


filtro = sys.argv[1] if len(sys.argv) > 1 else ""
notebooks = sorted(p for p in (RAIZ / "exp").glob("*/*.ipynb") if p.parent.name.startswith(filtro))
if not notebooks:
    sys.exit(f"No hay notebooks en exp/ que empiecen con '{filtro}'")
for nb in notebooks:
    t0 = time.time()
    print(f"\n{'=' * 70}\n{nb.relative_to(RAIZ)}\n{'=' * 70}", flush=True)
    ejecutar(nb)
    print(f"\nListo en {time.time() - t0:.0f} s. Figuras en {nb.parent.relative_to(RAIZ) / 'figs'}, "
          f"tablas en {nb.parent.relative_to(RAIZ) / 'tables'}.")
