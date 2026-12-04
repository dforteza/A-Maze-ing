from mlx import Mlx  # type: ignore[import-untyped]
import random
from enum import Enum
from fake_generator import MazeGenerator
from output_writer import write_otp
from typing import Final

CLOSE_EVENT : Final = 33
KEY_PRESS : Final = 2
KEY_PRESS_MASK : Final = 1 << 0
CELL : Final= 20
BYTES_PER_PIXEL : Final = 4


class Wall(Enum):
    N = 1
    E = 2
    S = 4
    W = 8


class Color(Enum):
    WHITE = 0xFFFFFFFF
    YELLOW = 0xFFFFFF00
    CYAN = 0xFF00FFFF
    MAGENTA = 0xFFFF00FF
    GREEN = 0xFF00FF00
    RED = 0xFFFF0000
    BLUE = 0xFF0000FF
    BLACK = 0xFF000000


# colores que recorre la tecla C (sin los de camino/entrada/salida)
WALL_COLORS: Final = (Color.WHITE, Color.YELLOW, Color.CYAN, Color.MAGENTA)


class Key(Enum):
    R = 114
    P = 112
    C = 99
    ESC = 65307


class Display():
    def __init__(self, gen: MazeGenerator, entry : tuple[int, int], exit : tuple[int, int],
                 output_file: str):
        self.gen = gen
        self.entry = entry
        self.exit= exit
        self.output_file = output_file
        # estado del menú
        self.show_path = True
        self.color_index = 0
        self.wall_color = WALL_COLORS[self.color_index]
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
        # 3b. hook teclado
        self.m.mlx_hook(self.win_ptr, KEY_PRESS, KEY_PRESS_MASK,
                        self.on_key, None)

        # 4. lienzo
        self.img = self.m.mlx_new_image(self.mlx_ptr, self.width + 500, self.height + 500)
        # 5. acceso
        self.data, bpp, self.size_line, fmt = self.m.mlx_get_data_addr(
            self.img)

    def close(self, param):
        self.m.mlx_loop_exit(self.mlx_ptr)

    def on_key(self, keycode, _param):
        match keycode:
            case Key.R.value:
                seed = random.randint(0, 2**32 - 1)
                print(seed)
                self.gen.generate(seed)
                write_otp(grid=self.gen.grid,
                          entry=self.entry,
                          exit=self.exit,
                          output_file=self.output_file,
                          path=self.gen.solve())
            case Key.P.value:
                self.show_path = not self.show_path
            case Key.C.value:
                self.color_index = (self.color_index + 1) % len(WALL_COLORS)
                self.wall_color = WALL_COLORS[self.color_index]
            case Key.ESC.value:
                self.close(None)
                return
        self.redraw()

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


    def clear(self):
        pixel = Color.BLACK.value.to_bytes(BYTES_PER_PIXEL, "little")
        n = len(self.data) // BYTES_PER_PIXEL
        self.data[:] = pixel * n

    def redraw(self):
        # 6. pintar (primero el camino: los muros quedan encima)
        self.clear()
        if self.show_path:
            self.draw_path(Color.GREEN.value)
        self.fill_cell(self.entry[0], self.entry[1], Color.RED.value)
        self.fill_cell(self.exit[0], self.exit[1], Color.BLUE.value)
        self.draw_maze(self.wall_color.value)
        # 7. mostrar
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.win_ptr,
                                       self.img, 0, 0)
        self.draw_menu()

    def draw_menu(self):
        # texto en la ventana (no en la imagen): va después de put_image
        self.m.mlx_string_put(self.mlx_ptr, self.win_ptr, 10,
                              self.height + 10, Color.WHITE.value,
                              "R: regen   P: path   C: color   ESC: quit")

    def run(self):
        self.redraw()
        # 8. bucle
        self.m.mlx_loop(self.mlx_ptr)


if __name__ == "__main__":
    gen = MazeGenerator(width=10, height=5, entry=(0, 0), exit=(9, 4),
                        perfect=True)
    gen.generate(42)
    Display(gen, gen.entry, gen.exit, "maze.txt").run()
