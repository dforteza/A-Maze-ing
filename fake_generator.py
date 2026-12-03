class MazeGenerator():
    def __init__(self, width, height, entry, exit, perfect):
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.grid : list[list[int]] = []
    
    def generate(self,seed):
        # Serpentine: every row is an E-W corridor, joined to the next
        # row at the right end (even rows) or the left end (odd rows).
        self.grid = [[15 for _ in range(0, self.width)]
                     for _ in range(0, self.height)]
        for y in range(0, self.height):
            for x in range(0, self.width - 1):
                self.grid[y][x] -= 2        # open E
                self.grid[y][x + 1] -= 8    # open W
            if y < self.height - 1:
                x = self.width - 1 if y % 2 == 0 else 0
                self.grid[y][x] -= 4        # open S
                self.grid[y + 1][x] -= 1    # open N

    def solve(self):
        # Follows the serpentine from (0, 0): even rows go E, odd rows
        # go W, one S between rows. Ignores entry/exit (stub only).
        rows = []
        for y in range(0, self.height):
            rows.append(("E" if y % 2 == 0 else "W") * (self.width - 1))
        return "S".join(rows)

# maze = MazeGenerator(5,4,1,1,1)
# maze.generate(1)
# print(maze.grid)