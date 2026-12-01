# A-Maze-ing — Estrategia

Equipo: **dforteza**, **bedo-car**

## Decisiones

- **Clave desconocida en el config → error.** El subject solo fija 6 claves obligatorias; cualquier otra que no conozcamos (p. ej. una errata como `WIDHT`) para el programa con un mensaje claro en vez de ignorarse en silencio.
- **Clave extra `SEED`.** El subject exige reproducibilidad: misma semilla, mismo laberinto. Ninguna clave obligatoria la da, así que la añadimos. Es opcional: si no está, se usa una semilla aleatoria.
- "42" de 7x5 celdas → mínimo 9x7; si no cabe, se omite y se avisa.
- **Generación: DFS (recursive backtracker) + braiding.**
  - DFS: avanza al azar abriendo muros y retrocede cuando se atasca; da un laberinto perfecto (sin bucles).
  - Con pila explícita, no con recursión: Python corta en ~1000 llamadas y un 50x50 tiene 2500 celdas.
  - Las celdas del "42" se marcan como visitadas antes de empezar: el DFS nunca entra.
  - Modo Pac-Man (`PERFECT=False`): sobre el laberinto perfecto, braiding = abrir los callejones sin salida para crear bucles, sin tocar borde ni "42" y sin crear zonas abiertas de 3x3.
- Visualización: MLX (wheel en `libs/`).
- Licencia: MIT.
- Regenerar → reescribir fichero de salida.
- Git: una rama por persona; merge a `main` al final de cada fase.

## Config

```
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

## Reparto

### bedo-car — generador

- `MazeGenerator`: DFS, "42", braiding, BFS.
- `pyproject.toml` + build del `.whl`.
- Doc del paquete.

### dforteza — programa

- `a_maze_ing.py` (main).
- `config_parser.py` + `config.txt`.
- `output_writer.py` (fichero hex).
- `display.py` (MLX + menú).
- Makefile, README, LICENSE.md, .gitignore.

## Estructura

```
A-Maze-ing/
├── a_maze_ing.py       # dforteza
├── config.txt          # dforteza
├── config_parser.py    # dforteza
├── output_writer.py    # dforteza
├── display.py          # dforteza
├── mazegen/            # bedo-car
│   ├── __init__.py
│   └── generator.py
├── pyproject.toml      # bedo-car
├── mazegen-1.0.0-py3-none-any.whl
├── libs/mlx-2.2-py3-none-any.whl
└── Makefile  README.md  LICENSE.md  .gitignore
```

## Contrato

```
gen = MazeGenerator(width, height, entry, exit, perfect)
gen.generate(seed)
gen.grid     → list[list[int]]   grid[y][x], bits N=1 E=2 S=4 W=8
gen.solve()  → str               "EESSW..."
```

## Arquitectura

```
main:
    comprobar 1 argumento
    config ← leer config.txt
    gen    ← MazeGenerator(config)
    construir(seed = config.seed)
    abrir ventana MLX + menú

construir(seed):
    gen.generate(seed)
    camino ← gen.solve()
    escribir fichero de salida
    dibujar

menú "regenerar" → construir(seed = nueva al azar)
```

| Módulo | Hace |
|---|---|
| `config_parser.py` | lee y valida el config; lanza error |
| `mazegen/generator.py` | genera `grid` y resuelve |
| `output_writer.py` | escribe el fichero hex |
| `display.py` | ventana MLX, menú, `construir` |
| `a_maze_ing.py` | une todo; único que muestra errores y sale |

Validación:
- `config_parser`: formato, límites, ENTRY ≠ EXIT.
- Generador: ENTRY/EXIT dentro del "42", tamaño insuficiente.

## Fases

| Fase | bedo-car | dforteza |
|---|---|---|
| 1 | cuadrícula + DFS perfecto + `solve()` | config + escritor + main sin pantalla (con `MazeGenerator` falso) |
| ↳ merge | main genera y escribe → `maze_analyzer.py` | |
| 2 | "42" + braiding | MLX: dibujo estático |
| 3 | `pyproject.toml` + `.whl` + doc | menú + Makefile + README |
| 4 | bonus: 0 callejones | repaso, lint, defensa |
