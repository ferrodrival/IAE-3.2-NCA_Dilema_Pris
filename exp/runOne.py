"""runOne: el caleidoscopio de la Parte 1 (una traidora, 20 rondas) para observar la dinámica. No reporta resultados."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from src.dilema import ronda, mostrar

c = np.ones((21, 21))
c[10, 10] = 0
for t in range(20):
    c = ronda(c, 1.85)
mostrar(c)
print("confían:", c.mean())
