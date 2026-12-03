# Semilla 37

Se exploran las semillas en orden ascendente desde 1 hasta la primera coincidencia.
Ambas partidas empiezan en (7, 7). Las coordenadas se expresan como
(fila, columna), desde cero. La siembra se hace al abrir esa casilla.

El jugador aleatorio utiliza un generador separado inicializado con la misma semilla.
Después de la apertura fija elige uniformemente entre casillas tapadas sin bandera.
Se conserva la semilla si explota entre los clics 6 y 12, ambos inclusive. El
solucionador parte de un tablero idéntico y aplica A, B y C hasta agotar las reglas.
Se exige al menos una apertura deducida además del primer clic y un par certificado.

| Medición | Valor |
| --- | --- |
| Semillas examinadas | 1–37 |
| Clic de la mina | 8 |
| Deducciones | 135 |
| Par 50/50 | ((14, 15), (15, 15)) |
| Soluciones de la frontera | 2 |
| Casillas reveladas al detenerse | 215 |
| Minas localizadas | 39 |
