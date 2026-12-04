import sys
import argparse
from config_parser import Config
from errors import MazeError
from fake_generator import MazeGenerator
from output_writer import write_otp
from display import Display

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
        seed = config.seed
        
        gen = MazeGenerator(width=config.width,
                            height=config.height,
                            entry=config.entry,
                            exit=config.exit,
                            perfect=config.perfect)
        gen.generate(seed)
        path = gen.solve()
        write_otp(grid=gen.grid,
                  entry=config.entry,
                  exit=config.exit,
                  output_file=config.output_file,
                  path=path)
        Display(gen, config.entry, config.exit, config.output_file).run()
    except MazeError as e:
        print(e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    a_maze_ing()
