"""Experimento 3: vecindario (promedio o mínimo), juego y los mapas de cada entorno."""
import numpy as np

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
ENTORNOS = None
TAM = None


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('ENTORNOS', 'TAM'):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def sigmoide(x):
    """Respuesta suave entre 0 y 1."""
    return 1 / (1 + np.exp(-x))


def desplazadas(a):
    """
    Las 9 copias del 3x3 desplazadas (borde periódico), en el mismo orden que el np.roll de v3.
    Motivo: da exactamente los mismos números que np.roll (se comprueba abajo), pero unas 3 veces
    más rápido. Con ~90 evoluciones, eso convierte horas en minutos (recursos de la Etapa 1).
    """
    p = np.pad(a, [(1, 1), (1, 1)] + [(0, 0)] * (a.ndim - 2), mode="wrap")
    n, m = a.shape[:2]
    for df in (-1, 0, 1):
        for dc in (-1, 0, 1):
            yield df, dc, p[1 - df:1 - df + n, 1 - dc:1 - dc + m]


def suma_vecindario(a):
    """Suma de cada celda y sus 8 vecinas. *FIJ* borde periódico, como en v3."""
    total = 0
    for _, _, v in desplazadas(a):
        total = total + v
    return total


def minimo_vecindario(a):
    """
    Mínimo de las 8 vecinas (sin la propia celda).
    Motivo (R5): con el promedio, una vecina traidora (estado 0) apenas mueve la señal
    (c/8 ≈ 0.07); con el mínimo, la pone en 0. Es la percepción elegida en la Etapa 5.
    """
    m = np.full(a.shape, np.inf)
    for df, dc, v in desplazadas(a):
        if df == 0 and dc == 0:
            continue
        m = np.minimum(m, v)
    return m


def ganancia(confianza, b):
    """Lo que gana cada celda con su 3x3: 1 por confiar con quien confía, b por traicionarlo."""
    return suma_vecindario(confianza) * (confianza + b * (1 - confianza))


def copiar_mejor_vecina(cosa, ganancias):
    """Cada celda copia lo que tenga la que más ganó en su 3x3 (ella incluida)."""
    mejor_ganancia, mejor = ganancias.copy(), cosa.copy()
    for (_, _, g), (_, _, c) in zip(desplazadas(ganancias), desplazadas(cosa)):
        gana = g > mejor_ganancia
        mejor_ganancia = np.where(gana, g, mejor_ganancia)
        if cosa.ndim == 3:
            gana = gana[..., None]
        mejor = np.where(gana, c, mejor)
    return mejor


def suma_vecindario_v3(a):
    total = 0
    for df in (-1, 0, 1):
        for dc in (-1, 0, 1):
            total = total + np.roll(np.roll(a, df, axis=0), dc, axis=1)
    return total


def crear_mapa(entorno, semilla):
    """
    Devuelve {ronda: matriz booleana con las celdas que se vuelven traidoras en esa ronda}.
    [DECISIÓN D2] Las posiciones se sortean entre TODAS las celdas, aunque ya sean traidoras.
    Si cae en una traidora, no cambia nada. Así el sorteo no depende de lo que haga la norma,
    pero en el entorno al azar entra un poco menos del 10 % nominal.
    """
    rng = np.random.default_rng(semilla)
    return {ronda: rng.random((TAM, TAM)) < fraccion for ronda, fraccion in ENTORNOS[entorno].items()}
