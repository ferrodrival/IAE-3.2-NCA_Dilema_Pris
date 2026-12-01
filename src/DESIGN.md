# Diseño

- Parte 2: evolución por imitación dentro de la rejilla (con un genoma compartido lo óptimo sería cooperar siempre).
- Una NCA tiene estado de varios canales, una red como regla, la misma red en todas las celdas y pesos aprendidos: por eso solo la Parte 3 es una NCA.
- El Experimento 3 tiene sus propios módulos (`exp3_*`): sus funciones se llaman igual que las de las Partes 1 a 3, pero cambian la percepción y el registro.

- Las funciones se copiaron del notebook original sin cambiar una línea; por eso los resultados son los mismos.
- Las variables globales que leían en el notebook ahora son parámetros del módulo: empiezan en `None` y el notebook
  los fija con `configurar(...)` justo después de definirlos. Si falta uno, la función falla en voz alta.
- Se agrupan por tema en pocos módulos, no una función por archivo: son funciones cortas que se leen juntas.
