from mlx import Mlx  # type: ignore[import-untyped]
from enum import Enum
from fake_generator import MazeGenerator

CLOSE_EVENT = 33
WHITE = 0xFFFFFFFF
CELL = 20
BYTES_PER_PIXEL = 4


class Wall(Enum):
    N = 1
    E = 2
    S = 4
    W = 8


def close(param):
    m.mlx_loop_exit(mlx_ptr)


def draw_hline(data: memoryview,
               size_line: int,
               x_start: int,
               x_end: int,
               y: int,
               color: int):
    for x in range(x_start, x_end):
        offset = y * size_line + x * BYTES_PER_PIXEL
        data[offset:offset + BYTES_PER_PIXEL] = color.to_bytes(
            BYTES_PER_PIXEL, "little")


def draw_vline(data: memoryview,
               size_line: int,
               y_start: int,
               y_end: int,
               x, color: int):
    for y in range(y_start, y_end):
        offset = y * size_line + x * BYTES_PER_PIXEL
        data[offset:offset + BYTES_PER_PIXEL] = color.to_bytes(
            BYTES_PER_PIXEL, "little")


def draw_cell(data: memoryview,
              size_line: int,
              x: int,
              y: int,
              val: int,
              color: int):
    px = x * CELL
    py = y * CELL
    if val & Wall.N.value:
        draw_hline(data, size_line, px, px + CELL, py, color)
    if val & Wall.S.value:
        draw_hline(data, size_line, px, px + CELL, py + CELL, color)
    if val & Wall.W.value:
        draw_vline(data, size_line, py, py + CELL, px, color)
    if val & Wall.E.value:
        draw_vline(data, size_line, py, py + CELL, px + CELL, color)


def draw_maze(data: memoryview,
              size_line : int,
              grid : list[list[int]],
              color : int):
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            draw_cell(data, size_line, x, y, grid[y][x], color)


def fill_cell(data : memoryview,
              size_line : int,
              x : int,
              y : int,
              color : int):
    px = x * CELL
    py = y * CELL
    for r in range(py, py + CELL):
        draw_hline(data, size_line, px, px + CELL, r, color)

def draw_path(data : memoryview,
              size_line : int,
              entry : tuple[int, int],
              path : str,
              color : int):
    x, y = entry
    fill_cell(data, size_line, x, y, color)
    for l in path:
        match l:
            case "N":
                y -= 1
            case "S":
                y += 1
            case "E":
                x += 1
            case "W":
                x -= 1
        fill_cell(data, size_line, x, y, color)

class Display():
    def __init__(self, gen):
        self.gen = gen
        self.data = data


m = Mlx()

# 1. conexión
mlx_ptr = m.mlx_init()
# 2. ventana
win_ptr = m.mlx_new_window(mlx_ptr, 800, 400, "A-Maze-ing")
# 3. hook cerrar
m.mlx_hook(win_ptr, CLOSE_EVENT, 0, close, None)

# 4. lienzo
img = m.mlx_new_image(mlx_ptr, 800, 400)
# 5. acceso
data, bpp, size_line, fmt = m.mlx_get_data_addr(img)

# 6. pintar
gen = MazeGenerator(width=10, height=5, entry=(0, 0), exit=(9, 4), perfect=True)
gen.generate(42)
draw_path(data, size_line,  gen.entry, gen.solve(), 0xFF00FF00)
draw_maze(data, size_line, gen.grid, WHITE)
fill_cell(data, size_line, 0, 0, 0xFF00FF00)

# 7. mostrar
m.mlx_put_image_to_window(mlx_ptr, win_ptr, img, 0, 0)
# 8. bucle
m.mlx_loop(mlx_ptr)

