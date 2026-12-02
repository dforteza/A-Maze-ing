"""Read and validate the maze configuration file."""

from pydantic import BaseModel, Field, ConfigDict, model_validator, ValidationError
from typing import Any
from errors import ConfigError

class Config(BaseModel):
    """Maze configuration loaded from a KEY=VALUE file.

    Every value is validated on creation and cannot be changed afterwards.
    """
    model_config = ConfigDict(frozen=True, extra="forbid")

    width : int = Field(gt=0)
    height : int = Field(gt=0)
    entry : tuple[int, int]
    exit : tuple[int, int]
    output_file : str = Field(min_length=1)
    perfect : bool
    seed : int | None = None

    @model_validator(mode="before")
    @classmethod
    def split_coords(cls, data : dict) -> dict:
        """Before creation: turn "x,y" strings into (x, y) tuples."""
        new_data : dict = {}
        for k, v in data.items():
            if k in ("entry", "exit") and isinstance(v, str):
                v = map(str.strip, v.split(","))
                v = tuple(v)
            new_data[k] = v
        return (new_data)

    @model_validator(mode="after")
    def check_rules(self) -> "Config":
        """After creation: check entry and exit are in bounds and differ."""
        for x, y in self.entry, self.exit:
            if x not in range(0, self.width):
                raise ValueError(f"x={x} is out of boundaries "
                                 f"(0 to {self.width - 1})")
            if y not in range(0, self.height):
                raise ValueError(f"y={y} is out of boundaries "
                                 f"(0 to {self.height - 1})")
        
        if self.entry == self.exit:
            raise ValueError("entry and exit can't have the same value")
        return (self)

    @classmethod
    def from_file(cls, path : str) -> "Config":
        """Build a Config from a KEY=VALUE file.

        Blank lines and lines starting with '#' are ignored.

        Args:
            path: Path to the configuration file.

        Raises:
            ConfigError: If a line is malformed or a key is repeated.
        """
        data : dict[str, Any] = {}

        try:
            with open(file=path, mode="r", encoding="utf-8") as f:
                for l_number, l in enumerate(f, start=1):
                    l = l.strip()
                    if l == "" or l.startswith("#"):
                        continue
                    if "=" not in l:
                        raise ConfigError(f"line {l_number}: expected "
                                        f"KEY=VALUE, got '{l}'")
                    k, v = l.split("=", maxsplit=1)
                    k = k.strip().lower()
                    if k == "":
                        raise ConfigError(f"line {l_number}: missing key")
                    if k in data:
                        raise ConfigError(f"line {l_number}: duplicate key "
                                        f"'{k.upper()}'")
                    data[k] = v.strip()
                return (cls(**data))
        except OSError as e:
            raise ConfigError(f'{e.filename} - {e.strerror}') from e
        except ValidationError as e:
            error : list = []
            for x in e.errors():
                if x["loc"]:
                    s = f"{x["loc"][0]}: {x["msg"]} (got '{x["input"]}')"
                    error.append(s)
                else:
                    error.append(x["msg"])
            raise ConfigError("\n  " + "\n  ".join(error)) from e