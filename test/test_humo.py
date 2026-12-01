"""Pruebas rápidas de src/dilema.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from src.dilema import ganancia


def test_la_traidora_gana_mas():
    """Una traidora rodeada de 8 que confían gana 8 · b = 14.8 con b = 1.85 (salida del notebook)."""
    c = np.ones((5, 5))
    c[2, 2] = 0
    g = ganancia(c, 1.85)
    assert abs(g[2, 2] - 14.8) < 1e-9 and g[2, 2] == g.max()
