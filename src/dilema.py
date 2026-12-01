"""Parte 1: el dilema del prisionero espacial de Nowak y May (1992): ganancias, rondas e imitación."""
import numpy as np


def mostrar(rejilla, ventana=31):
    """Imprime el centro de la rejilla: '.' confía, '#' traiciona."""
    c, m = rejilla.shape[0] // 2, ventana // 2
    for fila in rejilla[c - m:c + m + 1, c - m:c + m + 1]:
        print("".join("." if v > 0.5 else "#" for v in fila))


def sigmoide(x):
    """Respuesta suave entre 0 y 1."""
    return 1 / (1 + np.exp(-x))


def suma_vecindario(a):
    """
    Suma de cada celda y sus 8 vecinas.
    *FIJ* El borde es periódico (np.roll): la rejilla es un toro, como en el artículo.
    """
    total = 0
    for df in (-1, 0, 1):
        for dc in (-1, 0, 1):
            total = total + np.roll(np.roll(a, df, axis=0), dc, axis=1)
    return total


def ganancia(confianza, b):
    """
    Lo que gana cada celda jugando con su 3x3.
    Por cada celda que confía en ella: gana 1 si ella también confía, y b si la traiciona.
    Sirve igual para confianza 0/1 (Parte 1) que para confianza entre 0 y 1 (Parte 2).
    """
    confian = suma_vecindario(confianza)
    return confian * (confianza + b * (1 - confianza))


def copiar_mejor_vecina(cosa, ganancias):
    """
    Cada celda copia lo que tenga la que más ganó en su 3x3 (ella incluida).
    En la Parte 1 se copia una estrategia; en la Parte 2, un genoma entero.
    """
    mejor_ganancia, mejor = ganancias.copy(), cosa.copy()
    for df in (-1, 0, 1):
        for dc in (-1, 0, 1):
            g = np.roll(np.roll(ganancias, df, axis=0), dc, axis=1)
            c = np.roll(np.roll(cosa, df, axis=0), dc, axis=1)
            gana = g > mejor_ganancia
            mejor_ganancia = np.where(gana, g, mejor_ganancia)
            if cosa.ndim == 3:                  # un genoma tiene varios números por celda
                gana = gana[..., None]
            mejor = np.where(gana, c, mejor)
    return mejor


def ronda(estrategias, b):
    """Una ronda completa: todas juegan y luego todas imitan a la mejor de su 3x3."""
    return copiar_mejor_vecina(estrategias, ganancia(estrategias, b))


def jugar(estrategias, b, rondas, rng=None):
    """Repite rondas y devuelve qué fracción confía en cada una. Con rng, baraja antes de cada ronda."""
    historia = []
    for _ in range(rondas):
        if rng is not None:
            estrategias = rng.permutation(estrategias.ravel()).reshape(estrategias.shape)
        estrategias = ronda(estrategias, b)
        historia.append(estrategias.mean())
    return historia
