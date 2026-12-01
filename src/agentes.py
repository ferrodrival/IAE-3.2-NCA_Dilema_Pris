"""Parte 2: agentes con una neurona como estrategia que evolucionan por imitación con mutación."""
import numpy as np
from .dilema import copiar_mejor_vecina, ganancia, sigmoide, suma_vecindario

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
FUERZA = None
GENERACIONES = None
TAM_2 = None


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('FUERZA', 'GENERACIONES', 'TAM_2'):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def decidir_confianza(genomas, confianza):
    """
    Cuánto confía cada celda en esta ronda.
    genomas[..., 0] = base, [..., 1] = peso_vecinas, [..., 2] = peso_propio.
    """
    vecinas = (suma_vecindario(confianza) - confianza) / 8      # cuánto confiaron sus 8 vecinas
    senal = genomas[..., 0] + genomas[..., 1] * vecinas + genomas[..., 2] * confianza
    return sigmoide(senal)


def tipo_de_estrategia(genomas):
    """Clasifica cada genoma por lo que hace cuando todas confían y cuando nadie confía."""
    si_confian = sigmoide(genomas[..., 0] + genomas[..., 1] + genomas[..., 2]) > 0.5
    si_nadie = sigmoide(genomas[..., 0]) > 0.5
    return np.select([si_confian & ~si_nadie, si_confian & si_nadie, ~si_confian & ~si_nadie],
                     [0, 1, 2], default=3)


def fuerza_de_mutacion(modo, ganancias):
    """Cuánto muta cada celda. Con 'estres', las que menos ganan mutan más."""
    if modo == "aleatoria":
        return FUERZA
    if modo == "estres":
        estres = (ganancias.max() - ganancias) / (ganancias.max() - ganancias.min() + 1e-9)
        return (FUERZA * (0.3 + 1.7 * estres))[..., None]


def una_generacion(genomas, confianza, b, rondas, modo, rng, mezclar=False):
    """Juega varias rondas acumulando ganancias, y luego cada celda imita y muta."""
    ganancias = np.zeros(confianza.shape)
    for _ in range(rondas):
        if mezclar:                                         # sin vecinas fijas
            orden = rng.permutation(confianza.size)
            genomas = genomas.reshape(-1, 3)[orden].reshape(genomas.shape)
            confianza = confianza.ravel()[orden].reshape(confianza.shape)
        confianza = decidir_confianza(genomas, confianza)
        ganancias += ganancia(confianza, b)

    genomas = copiar_mejor_vecina(genomas, ganancias)                                  # selección
    genomas = genomas + fuerza_de_mutacion(modo, ganancias) * rng.normal(0, 1, genomas.shape)  # mutación
    return genomas, confianza


def evolucionar(b, rondas, modo, semilla, mezclar=False, avisar=False):
    """
    Devuelve los genomas finales y, por generación: confianza media, peso_vecinas medio
    y la fracción de cada tipo de estrategia.
    """
    rng = np.random.default_rng(semilla)
    genomas = rng.normal(0, 1, (TAM_2, TAM_2, 3))         # estrategias iniciales al azar
    confianza = np.full((TAM_2, TAM_2), 0.5)
    registro = []

    if avisar:
        print(" gen   confianza   peso_vecinas   reciproca  cooperadora  traidora  oportunista")

    for gen in range(GENERACIONES):
        genomas, confianza = una_generacion(genomas, confianza, b, rondas, modo, rng, mezclar)
        tipos = tipo_de_estrategia(genomas)
        registro.append([confianza.mean(), genomas[..., 1].mean()] + [np.mean(tipos == k) for k in range(4)])
        if avisar and (gen % 20 == 0 or gen == GENERACIONES - 1):
            r = registro[-1]
            print("{:4d}     {:.2f}        {:+.2f}         {:5.1f}%     {:5.1f}%    {:5.1f}%     {:5.1f}%".format(
                gen, r[0], r[1], 100 * r[2], 100 * r[3], 100 * r[4], 100 * r[5]))

    return genomas, np.array(registro)
