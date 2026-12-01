"""Experimento 3: veredictos con la regla de decisión acordada y gráficas."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .exp3_nca import simular

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
COLORES = None
ENTORNOS = None
MAPAS = None
MEJOR_FIJA = None
SEMILLAS_MINIMAS = None
SERIES = None
UMBRAL = None


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('COLORES', 'ENTORNOS', 'MAPAS', 'MEJOR_FIJA', 'SEMILLAS_MINIMAS', 'SERIES', 'UMBRAL'):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def veredicto(valores, umbral=None):
    """'supera' si la mediana > umbral y al menos SEMILLAS_MINIMAS semillas > umbral."""
    umbral = UMBRAL if umbral is None else umbral
    valores = np.asarray(valores, dtype=float)
    cuantas = int((valores > umbral).sum())
    si = np.nanmedian(valores) > umbral and cuantas >= SEMILLAS_MINIMAS
    return si, cuantas


def tabla(filas, por):
    """Imprime mediana y rango por grupo, con el veredicto de 'supera' y de 'detecta'."""
    df = pd.DataFrame(filas)
    print("{:40s} {:>18s} {:>8s} {:>16s} {:>8s} {:>8s}".format(
        " / ".join(por), "ventaja med [min,max]", "supera", "ID med", "detecta", "IR_conf"))
    for clave, grupo in df.groupby(por, sort=False):
        sup, n = veredicto(grupo["ventaja"])
        det = np.nanmedian(grupo["ID"]) > UMBRAL
        print("{:40s} {:+.2f} [{:+.2f},{:+.2f}] {:>5s} {}/{}  {:+.3f}          {:>4s}   {:+.2f}".format(
            " / ".join(str(c) for c in (clave if isinstance(clave, tuple) else (clave,))),
            grupo["ventaja"].median(), grupo["ventaja"].min(), grupo["ventaja"].max(),
            "SI" if sup else "no", n, len(grupo), np.nanmedian(grupo["ID"]), "SI" if det else "no",
            np.nanmedian(grupo["IR_conf"])))


def grafica_ventajas(filas, titulo, etiqueta_y="ventaja sobre la mejor fija"):
    """(a) Ventaja contra la mejor fija: un punto por semilla, barra = mediana, línea = umbral."""
    df = pd.DataFrame(filas)
    df["condicion"] = df["arquitectura"] + "\n" + df["entorno"] + "\nb=" + df["b"].astype(str)
    condiciones = list(dict.fromkeys(df["condicion"]))
    plt.figure(figsize=(max(6, 1.3 * len(condiciones)), 4.4))
    for i, cond in enumerate(condiciones):
        g = df[df["condicion"] == cond]
        color = COLORES.get(g["arquitectura"].iloc[0], "k")
        plt.bar(i, g["ventaja"].median(), color=color, alpha=0.35)
        plt.scatter(np.full(len(g), i), g["ventaja"], color=color, zorder=3, s=18)
    plt.axhline(UMBRAL, color="k", ls="--", lw=1, label="umbral {}".format(UMBRAL))
    plt.axhline(0, color="k", lw=0.5)
    plt.xticks(range(len(condiciones)), condiciones, fontsize=7, rotation=30, ha="right")   # F6: sin encimarse
    plt.ylabel(etiqueta_y)   # F6: el eje dice contra qué se compara
    plt.title(titulo)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.show()


def grafica_plano(filas, titulo):
    """(b) Cada norma evolucionada en el plano IR-ID: ¿reloj (IR alto) o detectora (ID > 0.1)?"""
    df = pd.DataFrame(filas)
    plt.figure(figsize=(6.5, 4.5))
    for (arq, entorno), g in df.groupby(["arquitectura", "entorno"]):
        plt.scatter(g["IR_conf"], g["ID"], color=COLORES.get(arq, "k"),
                    marker="o" if entorno == "sincronizado" else "^", s=30, label="{} / {}".format(arq, entorno))
    plt.axhline(UMBRAL, color="k", ls="--", lw=1)
    plt.xlabel("IR (correlación confianza-ronda)")
    plt.ylabel("ID (lejos - junto a traidora nueva)")
    plt.title(titulo)
    plt.legend(fontsize=7, loc="best")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


def grafica_rejillas(regla, entorno, b, rondas, titulo):
    """(d) La rejilla en varias rondas: azul = confianza, rojo = traidora (como el Exp. 9 de v3)."""
    fotos = simular(regla, MAPAS[entorno]["prueba"][0], b, guardar=True)["fotos"]
    colores = plt.cm.Blues.copy()
    colores.set_bad("tab:red")
    figura, ejes = plt.subplots(1, len(rondas), figsize=(2.6 * len(rondas), 2.9))
    for eje, t in zip(ejes, rondas):
        norma, estado = fotos[t]
        dibujo = eje.imshow(np.where(norma == 0, np.nan, estado[..., 0]), cmap=colores, vmin=0, vmax=1)
        eje.set_title("ronda {} ({:.0f}% traid.)".format(t, 100 * (norma == 0).mean()), fontsize=9)
        eje.axis("off")
    figura.colorbar(dibujo, ax=ejes, fraction=0.015, label="confianza")
    figura.suptitle(titulo, fontsize=10)
    plt.show()


def grafica_curvas(claves, entorno, b, titulo):
    """(e) Bienestar por ronda (mediana de las semillas) de varias arquitecturas y la mejor fija."""
    plt.figure(figsize=(7.5, 3.4))
    fija = MEJOR_FIJA[(entorno, b)]
    plt.plot(fija["serie"], color="k", ls="--", label="mejor fija (c = {})".format(fija["c"]))
    for nombre in claves:
        series = [s for (n, e, bb, _), s in SERIES.items() if n == nombre and e == entorno and bb == b]
        if series:
            plt.plot(np.median(series, axis=0), color=COLORES.get(nombre, "k"), label=nombre)
    for ronda in ENTORNOS[entorno]:
        plt.axvline(ronda, color="tab:red", lw=0.6, alpha=0.5)
    plt.xlabel("ronda (líneas rojas: aparecen traidoras)")
    plt.ylabel("bienestar de la ronda")
    plt.title(titulo)
    plt.legend(fontsize=8)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()


def veredicto_r2(con_memoria, sin_memoria):
    """
    F2: el veredicto mira el SIGNO de (con memoria - sin memoria), en medianas de bienestar.
      > +UMBRAL  -> la memoria aporta: debilita R2
      < -UMBRAL  -> sin memoria rinde MÁS: apoya R2 (la memoria estorba)
      en medio   -> empate: apoya R2 (la capacidad basta)
    """
    d = np.median(con_memoria) - np.median(sin_memoria)
    if d > UMBRAL:
        return d, "la memoria aporta {:+.2f}: debilita R2".format(d)
    if d < -UMBRAL:
        return d, "sin memoria rinde {:+.2f} MÁS: apoya R2 (la memoria estorba)".format(-d)
    return d, "empate ({:+.2f}): apoya R2 (la capacidad basta)".format(d)
