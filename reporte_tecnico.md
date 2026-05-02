# Reporte tecnico: Agente logico en el mundo de Wumpus

## 1. Objetivo

El proyecto implementa un agente basado en conocimiento para explorar un mundo de Wumpus finito. El agente no conoce la configuracion real del tablero; solo recibe percepciones al entrar en una casilla y actualiza una base de conocimiento proposicional. A partir de esa KB decide si avanzar, tomar el oro, disparar o salir.

La prioridad del sistema es demostrar razonamiento logico: deduccion de casillas seguras, identificacion de peligros y toma de decisiones basada en inferencia.

## 2. Representacion del mundo

El mundo se modela como una grilla cuadrada de tamano configurable. Las coordenadas usan el formato clasico `(x, y)`, con `(1, 1)` en la esquina inferior izquierda. La casilla inicial siempre es `(1, 1)`.

Cada mundo contiene:

- agente;
- un Wumpus;
- cero o mas pozos;
- una pieza de oro;
- percepciones calculadas automaticamente.

Las percepciones son:

- `brisa`: existe un pozo en una casilla adyacente;
- `hedor`: existe un Wumpus vivo en una casilla adyacente;
- `resplandor`: el oro esta en la casilla actual;
- `golpe`: movimiento contra borde, reservado para extension;
- `grito`: Wumpus eliminado, reservado para extension visual.

Los mundos se pueden generar automaticamente o cargar desde JSON. Esto permite usar casos reproducibles para pruebas y demostraciones.

## 3. Base de conocimiento proposicional

La KB usa simbolos proposicionales parametrizados por coordenada:

- `P_i_j`: hay un pozo en `(i, j)`;
- `W_i_j`: hay un Wumpus en `(i, j)`;
- `B_i_j`: hay brisa en `(i, j)`;
- `H_i_j`: hay hedor en `(i, j)`;
- `Safe_i_j`: la casilla `(i, j)` es segura;
- `G_i_j`: hay resplandor/oro observado en `(i, j)`.

La KB separa tres grupos de informacion:

- reglas estaticas del dominio;
- hechos observados por percepcion;
- conclusiones inferidas.

Ejemplos de reglas en FNC:

- `B_i_j <=> P_a v P_b v ...`, donde las `P` corresponden a casillas adyacentes;
- `H_i_j <=> W_a v W_b v ...`;
- `Safe_i_j <=> ~P_i_j and ~W_i_j`;
- existe un Wumpus en alguna casilla distinta de la inicial;
- no puede haber dos Wumpus simultaneamente.

Cuando el agente visita una casilla se agregan hechos como:

- `~P_i_j` y `~W_i_j`, porque el agente esta vivo en esa casilla;
- `Safe_i_j`;
- `B_i_j` o `~B_i_j`;
- `H_i_j` o `~H_i_j`;
- `G_i_j` o `~G_i_j`.

## 4. Resolucion

El motor de resolucion trabaja con clausulas en forma normal conjuntiva. Para consultar si `KB |= q`, el sistema agrega `~q` a la KB y aplica resolucion por refutacion. Si se deriva la clausula vacia, entonces la consulta queda demostrada.

Consultas tipicas:

- `KB |= Safe_1_2`;
- `KB |= P_2_2`;
- `KB |= W_1_3`.

La resolucion se usa para responder preguntas puntuales de seguridad o peligro. Por ejemplo, si se observa que en `(1, 1)` no hay brisa ni hedor, las reglas de equivalencia permiten concluir que `(1, 2)` y `(2, 1)` no contienen ni pozo ni Wumpus. Por tanto, ambas son seguras.

## 5. Encadenamiento hacia delante

El encadenamiento hacia delante se usa como mecanismo incremental. Despues de cada percepcion, la KB propaga inferencias inmediatas:

- si una casilla visitada no tiene brisa ni hedor, todas sus adyacentes son seguras;
- si una casilla tiene brisa, sus adyacentes no descartadas se marcan como sospechosas de pozo;
- si una casilla tiene hedor, sus adyacentes no descartadas se marcan como sospechosas de Wumpus;
- si queda una sola candidata para explicar una brisa o hedor, se infiere el peligro correspondiente.

Este mecanismo evita consultar por resolucion todo el modelo en cada decision y produce trazas faciles de explicar.

## 6. Politica del agente

En cada paso el agente sigue esta prioridad:

1. Si percibe resplandor, toma el oro.
2. Si ya tiene el oro, vuelve a `(1, 1)` por casillas seguras y sale.
3. Si la KB infiere una ubicacion del Wumpus y la flecha esta disponible, dispara.
4. Si existe una casilla adyacente segura no visitada, avanza.
5. Si existe otra casilla segura no visitada alcanzable por camino seguro, se dirige a ella.
6. Si no hay avance seguro, retrocede a la salida.
7. Si esta en la salida y no hay accion segura, termina.

La politica es deliberadamente conservadora: no entra a casillas sospechosas. Esto favorece la demostracion de seguridad logica sobre la exploracion arriesgada.

## 7. Trazas de razonamiento esperadas

### Mundo simple

Archivo: `worlds/simple.json`.

El oro esta cerca de la salida. La primera percepcion en `(1, 1)` no contiene brisa ni hedor, por lo que la KB infiere:

- `Safe_1_2`;
- `Safe_2_1`;
- `~P_1_2`, `~W_1_2`;
- `~P_2_1`, `~W_2_1`.

El agente explora una casilla segura, encuentra el oro o llega a el por ruta segura, lo toma y regresa a la salida.

### Mundo sin accion segura

Archivo: `worlds/salida_sin_riesgo.json`.

La casilla inicial percibe brisa y hedor. Como ambas casillas adyacentes pueden explicar el peligro y no hay informacion suficiente para demostrar que alguna sea segura, el agente no se arriesga. La decision racional es salir sin oro.

## 8. Pruebas

Las pruebas unitarias cubren:

- el generador no coloca pozos ni Wumpus en `(1, 1)`;
- brisa y hedor aparecen exactamente en casillas adyacentes a peligros;
- serializacion JSON;
- resolucion proposicional basica;
- encadenamiento hacia delante para casillas seguras;
- inferencia de seguridad desde la KB;
- simulacion completa en mundo simple;
- salida conservadora cuando no existe accion segura.

Para ejecutarlas:

```powershell
python -m unittest discover -s tests
```

## 9. Limitaciones y extensiones

El sistema no usa probabilidades numericas. Las casillas de peligro probable son sospechosas logicas, no estimaciones bayesianas. Tampoco implementa planeacion optima global; usa una politica segura y explicable.

Posibles extensiones:

- costo de acciones y busqueda de rutas optimas;
- disparo direccional clasico del Wumpus;
- comparacion entre agente conservador y agente probabilistico;
- exportacion automatica de trazas a CSV o tabla para el reporte.
