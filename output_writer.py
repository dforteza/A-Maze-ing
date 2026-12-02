"""Write the maze to the output file in hexadecimal format."""
from errors import OutputError

HEX_BASE = "0123456789ABCDEF"

def write_otp(grid : list[list[int]],
              entry : tuple[int, int],
              exit : tuple[int, int],
              path : str,
              output_file : str
              ) -> None:
    """Write the maze grid, entry, exit and path to a file.

    One hex digit per cell, one row per line; then an empty line and
    the entry "x,y", the exit "x,y" and the path. The file is
    overwritten.

    Args:
        grid: Maze cells as grid[y][x]; each value is a 4-bit wall mask.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        path: Shortest path from entry to exit, using N, E, S, W.
        output_file: Path of the file to write.

    Raises:
        OutputError: If the file cannot be opened or written.
    """
    try:
        with open(file=output_file, mode="w", encoding="utf-8") as f:
            # HEXADECIMAL MAZE
            for r in grid:
                s : str = "".join(map(lambda e : HEX_BASE[e], r)) + "\n"
                f.write(s)

            # ENTRY, EXIT, PATH
            f.write("\n")
            f.write(",".join(map(str, entry)) + "\n")
            f.write(",".join(map(str, exit)) + "\n")
            f.write(path + "\n")
    except OSError as e:
        raise OutputError(f'{e.filename} - {e.strerror}') from e
