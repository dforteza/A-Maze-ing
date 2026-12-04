from mlx import Mlx  # type: ignore[import-untyped]
from enum import Enum
from fake_generator import MazeGenerator
from typing import Final

CLOSE_EVENT : Final = 33
WHITE : Final = 0xFFFFFFFF
GREEN : Final= 0xFF00FF00
RED : Final = 0xFFFF0000
BLUE : Final = 0xFF0000FF
CELL : Final= 20
BYTES_PER_PIXEL : Final = 4


class Wall(Enum):
    N = 1
    E = 2
    S = 4
    W = 8


class Display():
    def __init__(self, gen: MazeGenerator, entry : tuple[int, int], exit : tuple[int, int]):
        self.gen = gen
        self.entry = entry
        self.exit= exit
        # +1: the last E/S walls are drawn at x = width, y = height
        self.height = gen.height * CELL + 1
        self.width = gen.width * CELL + 1
        self.m = Mlx()

        # 1. conexión y 2. ventana
        self.mlx_ptr = self.m.mlx_init()
        self.win_ptr = self.m.mlx_new_window(self.mlx_ptr, self.width + 500,
                                             self.height + 500, "A-Maze-ing")

        # 3. hook cerrar
        self.m.mlx_hook(self.win_ptr, CLOSE_EVENT, 0, self.close, None)

        # 4. lienzo
        self.img = self.m.mlx_new_image(self.mlx_ptr, self.width + 500, self.height + 500)
        # 5. acceso
        self.data, bpp, self.size_line, fmt = self.m.mlx_get_data_addr(
            self.img)

    def close(self, param):
        self.m.mlx_loop_exit(self.mlx_ptr)

    def draw_hline(self,
                   x_start: int,
                   x_end: int,
                   y: int,
                   color: int):
        for x in range(x_start, x_end):
            offset = y * self.size_line + x * BYTES_PER_PIXEL
            self.data[offset:offset + BYTES_PER_PIXEL] = color.to_bytes(
                BYTES_PER_PIXEL, "little")

    def draw_vline(self,
                   y_start: int,
                   y_end: int,
                   x: int,
                   color: int):
        for y in range(y_start, y_end):
            offset = y * self.size_line + x * BYTES_PER_PIXEL
            self.data[offset:offset + BYTES_PER_PIXEL] = color.to_bytes(
                BYTES_PER_PIXEL, "little")

    def draw_cell(self,
                  x: int,
                  y: int,
                  val: int,
                  color: int):
        px = x * CELL
        py = y * CELL
        if val & Wall.N.value:
            self.draw_hline(px, px + CELL, py, color)
        if val & Wall.S.value:
            self.draw_hline(px, px + CELL, py + CELL, color)
        if val & Wall.W.value:
            self.draw_vline(py, py + CELL, px, color)
        if val & Wall.E.value:
            self.draw_vline(py, py + CELL, px + CELL, color)

    def draw_maze(self, color: int):
        grid = self.gen.grid
        for y in range(len(grid)):
            for x in range(len(grid[y])):
                self.draw_cell(x, y, grid[y][x], color)

    def fill_cell(self,
                  x: int,
                  y: int,
                  color: int):
        px = x * CELL
        py = y * CELL
        for r in range(py, py + CELL):
            self.draw_hline(px, px + CELL, r, color)

    def draw_path(self, color: int):
        x, y = self.entry
        self.fill_cell(x, y, color)
        for l in self.gen.solve():
            match l:
                case "N":
                    y -= 1
                case "S":
                    y += 1
                case "E":
                    x += 1
                case "W":
                    x -= 1
            self.fill_cell(x, y, color)

    def run(self):
        # 6. pintar (primero el camino: los muros quedan encima)
        self.draw_path(GREEN)
        self.fill_cell(self.entry[0], self.entry[1], RED)
        self.fill_cell(self.exit[0], self.exit[1], BLUE)
        self.draw_maze(WHITE)
        # 7. mostrar
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win_ptr,
                                       self.img, 0, 0)
        # 8. bucle
        self.m.mlx_loop(self.mlx_ptr)


if __name__ == "__main__":
    gen = MazeGenerator(width=10, height=5, entry=(0, 0), exit=(9, 4),
                        perfect=True)
    gen.generate(42)
    Display(gen, gen.entry, gen.exit).run()
