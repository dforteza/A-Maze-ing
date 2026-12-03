class MazeGenerator():
    def __init__(self, width, height, entry, exit, perfect):
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.grid : list[list[int]] = []
    
    def generate(self,seed):
        f = [15 for _ in range(0, self.width)]
        self.grid = [f for _ in range(0, self.height)]

    def solve(self):
        return ("EESS")

# maze = MazeGenerator(5,4,1,1,1)
# maze.generate(1)
# print(maze.grid)