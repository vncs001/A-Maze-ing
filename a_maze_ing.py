import sys
from typing import Any, Callable
from mazegen.generator import MazeGenerator


def parser(file: str) -> dict[str, Any]:
    config: list[list[str]] = []
    out_config: dict[str, Any] = {
        "WIDTH": 0,
        "HEIGHT": 0,
        "ENTRY": 0,
        "EXIT": 0,
        "OUTPUT_FILE": 0,
        "PERFECT": 0
    }
    converters: dict[str, Callable[[str], Any]] = {
        "WIDTH": int,
        "HEIGHT": int,
        "ENTRY": lambda value: tuple(map(int, value.split(","))),
        "EXIT": lambda value: tuple(map(int, value.split(","))),
        "OUTPUT_FILE": str,
        "PERFECT": lambda value: value.lower() == "true"
    }
    with open(file, "r") as fl:
        for line in fl:
            if line[0] == '#':
                pass
            config.append(line.split("="))

    for key in out_config:
        valid: bool = False

        for key_conf, val_conf in config:
            if key == key_conf:
                valid = True
                out_config[key] = converters[key](val_conf.strip())

        if not valid:
            raise ValueError(f"No key {key} in config file")

    return out_config


if __name__ == "__main__":
    print("-_-_- Starting -_-_-\n")
    try:
        # DEBUG, comente esse if
        if len(sys.argv) != 2:
            raise ValueError("Invalid input, usage: "
                             "python3 a_maze_ing.py config.txt")

        config = parser(sys.argv[1])  # DEBUG: "config.txt"

        gen = MazeGenerator(config["WIDTH"], config["HEIGHT"],
                            config["ENTRY"], config["EXIT"],
                            perfect=config["PERFECT"], 
                            seed=config["SEED"])
        gen.generate()
        gen.save(config["OUTPUT_FILE"])
        print(gen.to_text())

    except (ValueError, OSError) as e:
        sys.stderr.write(f"Error - {e}")
        sys.exit(1)

    except Exception as e:
        sys.stderr.write(f"Unexpected error - {e}")
        sys.exit(1)
