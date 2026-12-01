"""Experimento 3: algoritmo genético y archivo de normas evolucionadas (se reutilizan las guardadas)."""
import numpy as np
import os, time
import pandas as pd
from .exp3_nca import evaluar, simular, tam_genoma
from .exp3_analisis import veredicto

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
ARQ = None
CARPETA = None
CURVAS = None
FILAS = None
GENERACIONES = None
MAPAS = None
MEJOR_FIJA = None
POBLACION = None
REUSAR = None
SERIES = None
TENTACION_BASE = None


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('ARQ', 'CARPETA', 'CURVAS', 'FILAS', 'GENERACIONES', 'MAPAS', 'MEJOR_FIJA', 'POBLACION', 'REUSAR', 'SERIES', 'TENTACION_BASE'):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def evolucionar(arq, entorno, b, semilla, mapas_entrenar=None, generaciones=None):
    """El mismo AG del Módulo 6, pero con generaciones variables y guardando la curva de aptitud."""
    generaciones = generaciones or GENERACIONES
    mapas_entrenar = mapas_entrenar or MAPAS[entorno]["entrenar"]
    rng = np.random.default_rng(semilla)
    n = tam_genoma(arq)
    aptitud_de = lambda g: np.mean([simular(("nca", g, arq), m, b)["bienestar"] for m in mapas_entrenar])
    poblacion = rng.normal(0, 1, (POBLACION, n))
    curva = []
    for gen in range(generaciones):
        aptitud = np.array([aptitud_de(g) for g in poblacion])
        orden = np.argsort(-aptitud)
        poblacion, aptitud = poblacion[orden], aptitud[orden]
        curva.append(aptitud[0])
        fuerza = 0.5 * 0.1 ** (gen / max(generaciones - 1, 1))   # mutación por tiempo, escalada a las generaciones
        hijos = []
        while len(hijos) < POBLACION - 4:
            i = rng.integers(0, POBLACION, 3); madre = poblacion[i[np.argmax(aptitud[i])]]
            j = rng.integers(0, POBLACION, 3); padre = poblacion[j[np.argmax(aptitud[j])]]
            hijos.append(np.where(rng.random(n) < 0.5, madre, padre) + fuerza * rng.normal(0, 1, n))
        poblacion = np.vstack([poblacion[:4], hijos])
    aptitud = np.array([aptitud_de(g) for g in poblacion])
    curva.append(aptitud.max())
    return poblacion[np.argmax(aptitud)], np.array(curva)


def obtener_norma(nombre, entorno, b, semilla, etiqueta="", generaciones=None):
    """Carga o corre la evolución; guarda el genoma y su curva de aptitud."""
    generaciones = generaciones or GENERACIONES
    base_nombre = os.path.join(CARPETA, "genomas", "{}_{}_b{}_s{}_g{}{}".format(nombre, entorno, b, semilla, generaciones, etiqueta))
    if REUSAR and os.path.exists(base_nombre + ".npy"):
        if os.path.exists(base_nombre + "_curva.npy"):
            CURVAS[(nombre, entorno, b, semilla, generaciones)] = np.load(base_nombre + "_curva.npy")
        return np.load(base_nombre + ".npy")
    g, curva = evolucionar(ARQ[nombre], entorno, b, semilla, generaciones=generaciones)
    np.save(base_nombre + ".npy", g)
    np.save(base_nombre + "_curva.npy", curva)
    CURVAS[(nombre, entorno, b, semilla, generaciones)] = curva
    return g


def registrar(parte, nombre_fila, arq_nombre, entorno, b, semilla, genoma):
    """
    Evalúa una norma en los mapas de prueba, calcula su ventaja y la guarda en el CSV.
    nombre_fila es la etiqueta en tablas y gráficas; arq_nombre, la regla con que se simula
    (pueden diferir: en 3b-i el genoma de NCA-2 se simula SIN memoria).
    """
    r = evaluar(("nca", genoma, ARQ[arq_nombre]), entorno, b)
    fija = MEJOR_FIJA[(entorno, b)]
    fila = {"parte": parte, "arquitectura": nombre_fila, "entorno": entorno, "b": b, "semilla": semilla,
            "bienestar": r["bienestar"], "c_fija": fija["c"], "bienestar_fija": fija["bienestar"],
            "ventaja": r["bienestar"] - fija["bienestar"], "fraccion_norma": r["fraccion_norma"],
            "gini": r["gini"], "IR_ocultos": r["IR_ocultos"], "IR_conf": r["IR_conf"], "ID": r["ID"]}
    FILAS.append(fila)
    SERIES[(nombre_fila, entorno, b, semilla)] = r["serie"]
    pd.DataFrame([fila]).to_csv(os.path.join(CARPETA, "experimento3.csv"), mode="a", index=False,
                                header=not os.path.exists(os.path.join(CARPETA, "experimento3.csv")))
    return fila


def contra_base(df, entorno, base="NCA-0"):
    """
    Tabla de cada arquitectura contra la línea base (NCA-0), con el tamaño del efecto (F1, F3).
    ventaja_base de una semilla = su bienestar - mediana del bienestar de NCA-0 (DECISIÓN D10).
    """
    d = df[df["entorno"] == entorno]
    ref = d[d["arquitectura"] == base]["bienestar"].median()
    print("Entorno {}: línea base {} = {:.2f} (mediana).  Mejor fija (referencia) = {:.2f}".format(
        entorno, base, ref, MEJOR_FIJA[(entorno, TENTACION_BASE)]["bienestar"]))
    print("  {:28s} {:>10s} {:>22s} {:>9s} {:>8s} {:>8s}".format(
        "arquitectura", "bienestar", "efecto vs NCA-0 [rango]", "supera", "ID", "IR_conf"))
    filas = []
    for arq, g in d.groupby("arquitectura", sort=False):
        v = g["bienestar"] - ref
        sup, n = veredicto(v)
        filas.append({"entorno": entorno, "arquitectura": arq, "efecto": v.median()})
        print("  {:28s} {:10.2f} {:+9.2f} [{:+.2f},{:+.2f}] {:>5s} {}/{} {:+8.3f} {:+8.2f}".format(
            arq, g["bienestar"].median(), v.median(), v.min(), v.max(), "SI" if sup else "no", n, len(g),
            np.nanmedian(g["ID"]), np.nanmedian(g["IR_conf"])))
    return filas
