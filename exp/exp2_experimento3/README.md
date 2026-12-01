# exp2: ¿por qué la NCA aprendió un reloj? (Experimento 3)

**Objetivo.** ¿El reloj de la Parte 3 lo explica la tentación, la capacidad de la red, su percepción o el entorno?

**Hipótesis.** Hipótesis rivales (método ci-AGENTS): tentación, capacidad, percepción y estructura temporal del entorno.

**Métodos.** Seis arquitecturas (percepción por promedio o mínimo × tres grados de memoria), 90 generaciones; ablación de la memoria y entorno congelado. Las normas evolucionadas se leen de resultados_iteracion3/ (las corridas tardaron horas).

**Problemas.** Dos entornos (traidoras sincronizadas o al azar), b = 1.85, 5 semillas, 4 mapas de entrenamiento.

**Indicadores.** Bienestar (más alto es mejor); regla de decisión: diferencia de medianas mayor que 0.1 en 4 de 5 semillas.

## Bitácora de hallazgos

- 2026-10-20: a 30 generaciones las comparaciones engañaban; se subió a 90 generaciones y 4 mapas.
- 2026-10-23: la percepción por mínimo domina (8.37 a 8.44 contra 6.89 a 8.23); quitar la memoria cuesta 0.61 con promedio y 0.01 con mínimo; con la amenaza congelada el patrón persiste solo en 3 de 5 normas NCA-2.
