class MazeError(Exception):
    """Base error of the program; main captures only this one."""

class ConfigError(MazeError):
    def __init__(self, msg : str) -> None:
        super().__init__(f'Config error: {msg}')

class OutputError(MazeError):
    def __init__(self, msg : str) -> None:
        super().__init__(f'Output error: {msg}')

