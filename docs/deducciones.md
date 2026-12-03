# Deducciones

Una deducción es la clasificación demostrada de una casilla tapada como
segura o como mina. Se cuenta una vez por casilla aunque varias reglas
produzcan la misma conclusión. El primer clic está fijado por el experimento.
Las aperturas que produce una cascada solo cuentan si la casilla ya tenía
una prueba individual en la ronda en curso.

Cada número visible genera una restricción sobre sus vecinas tapadas sin
bandera. La cantidad de minas de esa restricción se obtiene al restar las
banderas vecinas del número visible. El solucionador coloca banderas a partir
de sus propias pruebas, de modo que los pasos siguientes pueden tratarlas
como minas conocidas.

- Regla A. Si las minas pendientes igualan el número de casillas de la restricción, todas son minas.
- Regla B. Si quedan cero minas en la restricción, todas sus casillas son seguras.
- Regla C. Si las casillas de una restricción son un subconjunto propio de otra, se resta el número de minas y se aplica A o B a la diferencia.

En cada ronda se ordenan las deducciones por tipo, con las minas primero,
y por coordenada dentro de cada tipo. Se aplican las banderas y las
aperturas seguras, y se recalculan las restricciones al acabar la ronda.
Cuando una cascada abre una casilla ya deducida en esa ronda, se conserva
la deducción mientras la partida siga en curso y se omite el clic
redundante. Si se gana, se cuenta la deducción que produce la victoria y
se cierra la ronda en ese paso.

## Frontera y 50/50

La frontera contiene las casillas tapadas sin bandera que participan en
alguna restricción visible. Se enumeran las asignaciones compatibles con
esas restricciones y el total de minas restantes. Las casillas exteriores
pueden alojar las minas sobrantes, pero sus permutaciones no se cuentan
como asignaciones distintas de la frontera.

Se certifica un par si sus dos casillas aparecen en las mismas restricciones
y la enumeración completa muestra exactamente una mina entre ellas en cada
solución, con ambas posiciones posibles. Que las reglas A, B y C se agoten
describe el límite de esas reglas. El par certificado identifica dos
casillas que la información visible no permite distinguir.

Se examinan hasta 100 000 nodos y se guardan como máximo 10 000 asignaciones.
Para fronteras de más de 25 casillas, el recorrido explora las ramas en orden
seudoaleatorio reproducible y se limita a 20 000 nodos. Si se trunca la
búsqueda, `completo` vale falso, `atascado` vale verdadero y `n_soluciones`
registra solo las asignaciones encontradas. Como el truncamiento deja
pendiente el veredicto, se conserva el atasco y el par queda sin certificar.

Con cero minas restantes, la única asignación válida deja todas las
casillas tapadas sin bandera libres de minas. Si la frontera está vacía,
se cuenta la asignación vacía como única solución.
