import sys
import argparse
from config_parser import Config
from errors import MazeError

def parse() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a maze from a configuration file"
    )
    parser.add_argument("config_file",
                        help="Configuration file with maze rules")
    args = parser.parse_args()
    return (args)
   

def a_maze_ing() -> None:
    try:
        args = parse()
        config = Config.from_file(path=args.config_file)

        # seed = config.get("SEED")
        # gen = MazeGenerator()
        # gen.generate(seed)
        # path = gen.solve()
        # write_otp(path)
    except MazeError as e:
        print(e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    a_maze_ing()
