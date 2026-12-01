"""Experimento 3: las seis arquitecturas de NCA, la simulación con métricas y el registro por ronda."""
import numpy as np
from .exp3_juego import copiar_mejor_vecina, ganancia, minimo_vecindario, sigmoide, suma_vecindario

# Parámetros que fija el notebook con configurar(...). Los que valen None empiezan así a propósito:
# si alguno falta, la función que lo usa falla en vez de correr con un valor inventado. Los que
# tienen valor aparecen en un valor por defecto de una función y llevan el del notebook.
MAPAS = None
RONDAS = None
TAM = None


def configurar(**parametros):
    """Fija los parámetros del módulo (los mismos nombres que en el notebook)."""
    for nombre, valor in parametros.items():
        if nombre not in ('MAPAS', 'RONDAS', 'TAM'):
            raise KeyError("parámetro desconocido: " + nombre)
        globals()[nombre] = valor


def tam_genoma(arq):
    """Cuántos números tiene el genoma: W y U (y V si percibe el mínimo), más un sesgo por canal."""
    c = 1 + arq["ocultos"]
    matrices = 3 if arq["variante"].startswith("minimo") else 2
    return matrices * c * c + c


def leer_genoma(genoma, arq):
    """Parte el genoma en W, U, V (o None) y el sesgo b."""
    c = 1 + arq["ocultos"]
    n = c * c
    W = genoma[:n].reshape(c, c)
    U = genoma[n:2 * n].reshape(c, c)
    if arq["variante"].startswith("minimo"):
        return W, U, genoma[2 * n:3 * n].reshape(c, c), genoma[3 * n:]
    return W, U, None, genoma[2 * n:]


def entrada_red(estado, W, U, V, b, variante):
    """Lo que entra a la sigmoide: propio estado, promedio de vecinas y, si aplica, su mínimo."""
    canales = estado.shape[-1]
    promedio = np.stack([(suma_vecindario(estado[..., k]) - estado[..., k]) / 8
                         for k in range(canales)], axis=-1)
    x = estado @ W + promedio @ U + b
    if V is not None:
        minimo = np.stack([minimo_vecindario(estado[..., k]) for k in range(canales)], axis=-1)
        if variante == "minimo_confianza":
            minimo[..., 1:] = 0          # sensibilidad de 3c: solo se percibe el mínimo de la confianza
        x = x + minimo @ V
    return x


def paso(estado, norma, W, U, V, b, variante):
    """
    Un paso de la NCA: TODAS las celdas de la norma aplican la MISMA red.

    [DECISIÓN D1] Variante "sin_memoria" (R2). Si solo se borraran los ocultos al inicio de
    cada ronda, no influirían en nada y la NCA quedaría igual a NCA-0, sin capacidad extra. Para
    probar "capacidad sin memoria" los ocultos funcionan como una capa oculta que se recalcula
    desde cero en cada ronda:
      (1) se borran;
      (2) se calculan a partir de lo que la celda ve ahora;
      (3) se usan para decidir la confianza de esta ronda.
    Nada pasa de una ronda a la siguiente salvo la confianza. Usa los mismos 21 parámetros.
    """
    if variante == "minimo_reactiva":
        # ITERACIÓN 4 (F8): sin persistencia propia. Ni término W del propio estado ni mezcla 0.5
        # con el valor anterior: la confianza se recalcula desde cero con lo que se ve en las vecinas.
        return sigmoide(entrada_red(estado, np.zeros_like(W), U, V, b, variante)) * norma[..., None]
    if variante in ("sin_memoria", "minimo_sin_memoria"):   # 3b: la ablación también existe con el mínimo
        estado = estado.copy()
        estado[..., 1:] = 0                                              # (1) olvidar
        ocultos = sigmoide(entrada_red(estado, W, U, V, b, variante))[..., 1:]
        estado[..., 1:] = ocultos * norma[..., None]                     # (2) capa oculta fresca
        confianza = 0.5 * estado[..., 0] + 0.5 * sigmoide(entrada_red(estado, W, U, V, b, variante))[..., 0]
        estado[..., 0] = confianza                                       # (3) decidir con ella
        return estado * norma[..., None]
    nuevo = 0.5 * estado + 0.5 * sigmoide(entrada_red(estado, W, U, V, b, variante))
    return nuevo * norma[..., None]          # las traidoras no siguen la norma: todo su estado a 0


def correlacion(serie):
    """Correlación de Pearson entre una serie y el número de ronda (0 si la serie es constante)."""
    serie = np.asarray(serie, dtype=float)
    if serie.std() < 1e-12:
        return 0.0
    return float(np.corrcoef(np.arange(len(serie)), serie)[0, 1])


def gini(x):
    """Desigualdad de las ganancias (0 = todas iguales). Fórmula con valores ordenados."""
    x = np.sort(np.asarray(x, dtype=float))
    if len(x) == 0 or x.sum() <= 0:
        return 0.0
    i = np.arange(1, len(x) + 1)
    return float(2 * (i * x).sum() / (len(x) * x.sum()) - (len(x) + 1) / len(x))


def simular(regla, mapa, b, medir=False, guardar=False):
    """
    Juega RONDAS rondas. `regla` es ("nca", genoma, arq) o ("fija", c).
    Orden de cada ronda (igual que v3):
      aparecen traidoras -> la norma decide -> todas cobran -> se imita a la mejor vecina.
    [DECISIÓN D9] El bienestar de la ronda se mide después de cobrar y antes de imitar.
    """
    N = TAM * TAM
    canales = 1 + (regla[2]["ocultos"] if regla[0] == "nca" else 0)
    if regla[0] == "nca":
        W, U, V, bias = leer_genoma(regla[1], regla[2])
        variante = regla[2]["variante"]
    norma = np.ones((TAM, TAM))
    estado = np.zeros((TAM, TAM, canales))
    estado[..., 0] = 1.0                        # la norma empieza confiando, como en v3
    nuevas = np.zeros((TAM, TAM), dtype=bool)   # traidoras recién convertidas (para el ID)
    serie, fraccion, conf_media, ocultos_medios, fotos = [], [], [], [], []
    id_suma = id_peso = 0.0
    ginis = []

    for t in range(RONDAS):
        if t in mapa:                                         # 1. aparecen traidoras
            nuevas = nuevas | ((norma == 1) & mapa[t])
            norma = np.where(mapa[t], 0.0, norma)
        if regla[0] == "nca":                                 # 2. la norma decide
            estado = paso(estado, norma, W, U, V, bias, variante)
        else:
            estado[..., 0] = regla[1] * norma
        confianza = estado[..., 0]
        g = ganancia(confianza, b)                            # 3. todas cobran
        en_norma = norma == 1
        serie.append((g * norma).sum() / N)
        fraccion.append(norma.mean())

        if medir:
            conf_media.append(confianza[en_norma].mean() if en_norma.any() else 0.0)
            if canales > 1:
                ocultos_medios.append(estado[..., 1:][en_norma].mean() if en_norma.any() else 0.0)
            ginis.append(gini(g[en_norma]))
            traidora = ~en_norma
            if nuevas.any():                                  # ID: junto a traidoras NUEVAS contra lejos de TODAS
                junto = en_norma & (suma_vecindario(nuevas.astype(float)) > 0)
                lejos = en_norma & (suma_vecindario(traidora.astype(float)) == 0)
                if junto.any() and lejos.any():
                    id_suma += (confianza[lejos].mean() - confianza[junto].mean()) * junto.sum()
                    id_peso += junto.sum()
        if guardar:
            fotos.append((norma.copy(), estado.copy()))

        antes = norma.copy()                                  # 4. imitar (bando y estado juntos)
        todo = copiar_mejor_vecina(np.concatenate([norma[..., None], estado], axis=-1), g)
        norma, estado = todo[..., 0], todo[..., 1:]
        nuevas = (antes == 1) & (norma == 0)                  # convertidas en esta ronda

    r = {"bienestar": float(np.mean(serie)), "serie": np.array(serie),
         "fraccion_norma": float(np.mean(fraccion))}
    if medir:
        r["ID"] = id_suma / id_peso if id_peso > 0 else np.nan
        r["IR_conf"] = correlacion(conf_media)
        r["IR_ocultos"] = correlacion(ocultos_medios) if canales > 1 else np.nan
        r["gini"] = float(np.mean(ginis))
    if guardar:
        r["fotos"] = fotos
    return r


def evaluar(regla, entorno, b, mapas="prueba"):
    """Promedia las métricas en los mapas de prueba (que la evolución nunca vio)."""
    rs = [simular(regla, m, b, medir=True) for m in MAPAS[entorno][mapas]]
    out = {}
    for k in ["bienestar", "fraccion_norma", "ID", "IR_conf", "IR_ocultos", "gini"]:
        valores = np.array([r[k] for r in rs], dtype=float)
        out[k] = float(valores[~np.isnan(valores)].mean()) if (~np.isnan(valores)).any() else np.nan
    out["serie"] = np.mean([r["serie"] for r in rs], axis=0)
    return out


def simular_registro(regla, mapa, b, congelar=False):
    """Como simular(), pero devuelve series por ronda: confianza media (norma), traidoras y exposición."""
    W, U, V, bias = leer_genoma(regla[1], regla[2])
    variante = regla[2]["variante"]
    canales = 1 + regla[2]["ocultos"]
    norma = np.ones((TAM, TAM))
    estado = np.zeros((TAM, TAM, canales))
    estado[..., 0] = 1.0
    conf, traid, expo = [], [], []
    for t in range(RONDAS):
        if t in mapa and (t == 0 or not congelar):             # congelado: solo las traidoras de la ronda 0
            norma = np.where(mapa[t], 0.0, norma)
        estado = paso(estado, norma, W, U, V, bias, variante)
        en_norma = norma == 1
        traidora = ~en_norma
        conf.append(estado[..., 0][en_norma].mean() if en_norma.any() else np.nan)
        traid.append(traidora.mean())
        expo.append((en_norma & (suma_vecindario(traidora.astype(float)) > 0)).sum() / max(en_norma.sum(), 1))
        if not congelar:                                        # congelado: sin imitación
            g = ganancia(estado[..., 0], b)
            todo = copiar_mejor_vecina(np.concatenate([norma[..., None], estado], axis=-1), g)
            norma, estado = todo[..., 0], todo[..., 1:]
    return np.array(conf), np.array(traid), np.array(expo)


def ir_parcial(conf, controles):
    """Correlación parcial confianza-ronda controlando 'controles'. Devuelve (r_parcial, R2 de la ronda sobre los controles)."""
    t = np.arange(len(conf), dtype=float)
    X = np.column_stack([np.ones(len(conf))] + list(controles))
    res_t = t - X @ np.linalg.lstsq(X, t, rcond=None)[0]
    res_c = conf - X @ np.linalg.lstsq(X, conf, rcond=None)[0]
    r2 = 1 - (res_t ** 2).sum() / ((t - t.mean()) ** 2).sum()
    if res_t.std() < 1e-9 or res_c.std() < 1e-9:
        return np.nan, r2
    return float(np.corrcoef(res_t, res_c)[0, 1]), float(r2)


def t90(conf):
    """Primera ronda en que la confianza recorre el 90 % del camino entre la ronda 1 y la 29 (DECISIÓN D21)."""
    inicio, fin = conf[1], conf[-1]
    if abs(fin - inicio) < 0.01:
        return 0
    avance = (conf - inicio) / (fin - inicio)
    return int(np.argmax(avance >= 0.9))
