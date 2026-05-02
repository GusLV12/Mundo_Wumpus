# Proyecto: Agente logico en el mundo de Wumpus

Implementacion en Python de un agente basado en conocimiento para el mundo de Wumpus.
Incluye generador de mundos, base de conocimiento proposicional, resolucion, encadenamiento
hacia delante, agente autonomo y visualizacion con `tkinter`.

## Ejecutar simulacion

```powershell
python main.py --world worlds/simple.json
```

Generar un mundo aleatorio:

```powershell
python main.py --size 4 --seed 7
```

Abrir la visualizacion:

```powershell
python main.py --world worlds/wumpus_relevante.json --visual
```

## Leyenda de letras

En el tablero:

- `A`: agente.
- `W`: Wumpus.
- `P`: pozo.
- `O`: oro.
- `B`: brisa, indica que hay un pozo en una casilla adyacente.
- `H`: hedor, indica que hay un Wumpus en una casilla adyacente.
- `.`: casilla sin elemento ni percepcion visible.
- `?`: casilla sospechosa o desconocida para el agente.
- `V`: casilla ya visitada por el agente.
- `Safe`: casilla inferida como segura.

En la base de conocimiento:

- `P_i_j`: hay un pozo en la casilla `(i, j)`.
- `W_i_j`: hay un Wumpus en la casilla `(i, j)`.
- `B_i_j`: hay brisa en la casilla `(i, j)`.
- `H_i_j`: hay hedor en la casilla `(i, j)`.
- `G_i_j`: hay resplandor/oro observado en la casilla `(i, j)`.
- `Safe_i_j`: la casilla `(i, j)` es segura.
- `~`: negacion logica. Por ejemplo, `~P_1_2` significa que no hay pozo en `(1, 2)`.

## Ejecutar pruebas

```powershell
python -m unittest discover -s tests
```

## Estructura

- `wumpus/world.py`: generacion, percepciones y serializacion del mundo.
- `wumpus/kb.py`: base de conocimiento, reglas FNC y encadenamiento hacia delante.
- `wumpus/logic.py`: resolucion proposicional.
- `wumpus/agent.py`: politica de decision del agente.
- `wumpus/visualizer.py`: interfaz local con dos tableros.
- `worlds/`: mundos reproducibles para demostracion.
- `tests/`: pruebas unitarias.
- `reporte_tecnico.md`: reporte academico del diseno e implementacion.
