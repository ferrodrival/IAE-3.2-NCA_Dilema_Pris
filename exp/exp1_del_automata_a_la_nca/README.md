# exp1: del autómata clásico a una NCA

**Objetivo.** ¿Cómo surge y se sostiene la confianza entre agentes que solo ven a sus vecinos? Se responde en tres partes: el autómata clásico, agentes que evolucionan su estrategia y una NCA de verdad como norma compartida.

**Hipótesis.** Con vecinos fijos la confianza sobrevive como en Nowak y May (1992); la reciprocidad aparece sola con vecinos fijos, rondas repetidas y tentación moderada; una NCA con memoria protege mejor la confianza que una norma fija.

**Métodos.** Parte 1: rejilla 99 × 99, b = 1.85, vecinos fijos contra población mezclada, barrido de 11 valores de b y una sola traidora. Parte 2: rejilla 50 × 50, b = 1.4, 5 rondas por generación, imitación con mutación, quitando una condición a la vez. Parte 3: NCA con 1 canal de confianza y 2 ocultos (21 parámetros), algoritmo genético, 2 mapas de entrenamiento y 5 de prueba.

**Problemas.** Partes 1 y 2: 3 y 5 semillas; Parte 3: 3 semillas, con un 10 % de traidoras que se contagian.

**Indicadores.** Fracción de celdas que confían, peso hacia las vecinas y bienestar (ganancia media); en todos, más alto es mejor. Una diferencia cuenta como mejora solo si supera 0.1 de bienestar.

## Bitácora de hallazgos

- 2026-10-05: Parte 1: con vecinos fijos confía el 32.2 % (Nowak y May, 0.318); mezclada, la confianza desaparece en 10 rondas.
- 2026-10-05: Parte 2: el peso hacia las vecinas pasa de −0.32 a +1.60 y las recíprocas llegan al 78 % (4 de 5 semillas).
- 2026-10-06: las Partes 1 y 2 no eran NCA; se construyó la Parte 3 como una NCA de verdad.
- 2026-10-06: confiar el 96 % duplica el bienestar (3.58 → 7.15); con 2 canales ocultos la NCA llega a 7.69 y 7.65 en 2 de 3 semillas. Aprendió un reloj: peor en la ronda 1 (2.07), mejor desde la ronda 4 (6.70 contra 5.02).
