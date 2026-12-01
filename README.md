# La confianza en el dilema del prisionero espacial

Del autómata clásico de Nowak y May a una NCA que protege la confianza, y por qué esa NCA aprendió un reloj (bitácora, 3.2).

## Resultados

Partes 1 a 3 (`exp1`): con vecinos fijos confía el 32 % de las celdas, como el 0.318 de Nowak y May; la reciprocidad aparece sola en la rejilla; la NCA con 2 canales ocultos supera a la mejor norma fija (7.15) en 2 de 3 semillas (7.69 y 7.65) y aprende un reloj en lugar de un detector. Experimento 3 (`exp2`): con percepción por mínimo, las tres arquitecturas llegan a un bienestar de 8.37 a 8.44, contra 6.89 a 8.23 con percepción por promedio, y la memoria oculta aporta casi nada.

Para verlos: `python ejecutar.py` (unos 4 minutos el exp1 y segundos el exp2; ver «Cómo correrlo»). Los notebooks de `exp/` también se pueden leer aquí en GitHub con sus salidas guardadas.

![Parte 1: el caleidoscopio de una sola traidora.](exp/exp1_del_automata_a_la_nca/figs/experimento1_1.png)

*Parte 1: el caleidoscopio de una sola traidora.*

![Parte 1: confianza contra la tentación b.](exp/exp1_del_automata_a_la_nca/figs/experimento3_1.png)

*Parte 1: confianza contra la tentación b.*

![Parte 2: la reciprocidad que aparece por imitación.](exp/exp1_del_automata_a_la_nca/figs/experimento4_1.png)

*Parte 2: la reciprocidad que aparece por imitación.*

![Parte 3: la rejilla con la mejor NCA, ronda a ronda.](exp/exp1_del_automata_a_la_nca/figs/experimento9_1.png)

*Parte 3: la rejilla con la mejor NCA, ronda a ronda.*

![Parte 3: bienestar ronda a ronda de las cuatro normas.](exp/exp1_del_automata_a_la_nca/figs/experimento10_1.png)

*Parte 3: bienestar ronda a ronda de las cuatro normas.*

![Experimento 3: bienestar de las seis arquitecturas.](exp/exp2_experimento3/figs/bienestar_arquitecturas.png)

*Experimento 3: bienestar de las seis arquitecturas.*

![Experimento 3: confianza por ronda en el entorno normal y en el congelado.](exp/exp2_experimento3/figs/reloj_congelado.png)

*Experimento 3: confianza por ronda en el entorno normal y en el congelado.*

Tablas: [`bienestar_mediana.csv`](exp/exp2_experimento3/tables/bienestar_mediana.csv), [`nca2_congelado.csv`](exp/exp2_experimento3/tables/nca2_congelado.csv).

## Estructura

- `src/`: el código del método (las funciones, sin cambios respecto al notebook original) y `DESIGN.md`.
- `exp/README.md`: el índice de experimentos. Cada `exp/expN_*/` tiene su `README.md` (objetivo, hipótesis,
  métodos, problemas, indicadores y bitácora de hallazgos), el notebook con sus salidas guardadas, `figs/` y `tables/`.
- `ejecutar.py`: corre los experimentos y muestra sus resultados (las cifras de la bitácora).
- `exp/runOne.py`: una corrida pequeña para ver el método paso a paso, aparte de los resultados.
- `test/test_humo.py`: pruebas rápidas de las funciones de `src/` (`python -m pytest test`).

## Cómo correrlo

```
pip install -r requirements.txt
python ejecutar.py
```

`ejecutar.py` corre de principio a fin el notebook de cada experimento, imprime sus cifras y vuelve a guardar las
figuras y las tablas; no necesita Jupyter. Para correr uno solo: `python ejecutar.py exp1` o `python ejecutar.py exp2`. El Experimento 3 lee las normas ya evolucionadas de `exp/exp2_experimento3/resultados_iteracion3/` en lugar de volver a evolucionarlas. Para abrir un notebook con las gráficas en pantalla:

```
pip install notebook
jupyter notebook exp/exp1_del_automata_a_la_nca/exp1_del_automata_a_la_nca.ipynb
```

## Licencia

El código se publica con licencia MIT (ver `LICENSE`).
