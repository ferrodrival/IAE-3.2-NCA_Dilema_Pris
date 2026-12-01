"""Parte 3: la confianza como norma compartida, una NCA con canales ocultos, y su algoritmo genético."""
import numpy as np
from .dilema import copiar_mejor_vecina, ganancia, sigmoide, suma_vecindario

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
GENERACIONES_3 = None
MAPAS_ENTRENAR = None
POBLACION_3 = None
RONDAS_3 = None
TENTACION_3 = None


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('GENERACIONES_3', 'MAPAS_ENTRENAR', 'POBLACION_3', 'RONDAS_3', 'TENTACION_3'):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def leer_norma(genoma, canales):
    """Parte el genoma en la red: W (canales x canales), U (canales x canales) y b (canales)."""
    n = canales * canales
    return genoma[:n].reshape(canales, canales), genoma[n:2 * n].reshape(canales, canales), genoma[2 * n:]


def paso_norma(estado, norma, W, U, b):
    """
    Un paso de la NCA: TODAS las celdas de la norma aplican la MISMA red.
    Cada celda mira sus propios canales y el promedio de los de sus 8 vecinas.
    *FIJ* el 0.5 hace que los canales cambien de forma gradual, como en el notebook GRN.
    """
    vecinas = np.stack([suma_vecindario(estado[..., k]) for k in range(estado.shape[-1])], axis=-1)
    vecinas = (vecinas - estado) / 8
    nuevo = 0.5 * estado + 0.5 * sigmoide(estado @ W + vecinas @ U + b)
    return nuevo * norma[..., None]           # las traidoras no siguen la norma: todo a 0


def simular_norma(genoma, ocultos, traidoras, guardar=False):
    """
    Juega RONDAS_3 rondas. En cada una: la norma decide, todas cobran, y cada celda copia el
    bando (y el estado) de la vecina que más ganó. Devuelve, por ronda: bienestar medio,
    fracción que sigue la norma y confianza media.
    """
    canales = 1 + ocultos
    W, U, b = leer_norma(genoma, canales)
    norma = (~traidoras).astype(float)                    # 1 = sigue la norma, 0 = traidora
    estado = np.zeros(norma.shape + (canales,))
    estado[..., 0] = norma                                # la norma empieza confiando
    registro, fotos = [], []

    for _ in range(RONDAS_3):
        estado = paso_norma(estado, norma, W, U, b)
        ganancias = ganancia(estado[..., 0], TENTACION_3)
        registro.append([ganancias.mean(), norma.mean(), estado[..., 0].mean()])
        if guardar:
            fotos.append((norma.copy(), estado.copy()))
        todo = np.concatenate([norma[..., None], estado], axis=-1)    # bando y estado viajan juntos
        todo = copiar_mejor_vecina(todo, ganancias)
        norma, estado = todo[..., 0], todo[..., 1:]

    return np.array(registro), fotos


def resumen(genoma, ocultos, mapas):
    """Bienestar, fracción en la norma y confianza: media de las últimas 10 rondas y de los mapas."""
    return np.mean([simular_norma(genoma, ocultos, m)[0][-10:].mean(axis=0) for m in mapas], axis=0)


def simular_fija(c, traidoras):
    """Como simular_norma, pero la norma confía siempre c, sin ninguna red."""
    norma = (~traidoras).astype(float)
    registro = []
    for _ in range(RONDAS_3):
        ganancias = ganancia(c * norma, TENTACION_3)
        registro.append([ganancias.mean(), norma.mean(), (c * norma).mean()])
        norma = copiar_mejor_vecina(norma, ganancias)
    return np.array(registro)


def evolucionar_norma(ocultos, semilla):
    """Devuelve la mejor norma encontrada. Su aptitud es el bienestar de la sociedad."""
    rng = np.random.default_rng(semilla)
    n = 2 * (1 + ocultos) ** 2 + (1 + ocultos)
    poblacion = rng.normal(0, 1, (POBLACION_3, n))
    aptitud_de = lambda g: np.mean([simular_norma(g, ocultos, m)[0][-10:, 0].mean() for m in MAPAS_ENTRENAR])

    for gen in range(GENERACIONES_3):
        aptitud = np.array([aptitud_de(g) for g in poblacion])
        orden = np.argsort(-aptitud)
        poblacion, aptitud = poblacion[orden], aptitud[orden]

        fuerza = 0.5 * 0.1 ** (gen / (GENERACIONES_3 - 1))         # mutación por tiempo
        hijos = []
        while len(hijos) < POBLACION_3 - 4:                        # las 4 mejores pasan intactas
            i = rng.integers(0, POBLACION_3, 3); madre = poblacion[i[np.argmax(aptitud[i])]]
            j = rng.integers(0, POBLACION_3, 3); padre = poblacion[j[np.argmax(aptitud[j])]]
            hijo = np.where(rng.random(n) < 0.5, madre, padre) + fuerza * rng.normal(0, 1, n)
            hijos.append(hijo)
        poblacion = np.vstack([poblacion[:4], hijos])

    aptitud = np.array([aptitud_de(g) for g in poblacion])
    return poblacion[np.argmax(aptitud)]


def texto_norma(norma, confianza):
    """Devuelve la rejilla como líneas de texto: '#' traidora, dígito = confianza."""
    lineas = []
    for fila_norma, fila_conf in zip(norma, confianza):
        lineas.append("".join("#" if n == 0 else str(min(int(c * 10), 9))
                              for n, c in zip(fila_norma, fila_conf)))
    return lineas
