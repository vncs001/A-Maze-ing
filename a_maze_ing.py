import sys
from typing import Any, Callable
from mazegen.generator import MazeGenerator


def parse_int(value: str) -> int:
    """Convert the text of a config value to an integer.

    Args:
        value: Text read from the config (e.g. "20").
    Returns:
        The converted value (e.g. 20).
    Raises:
        ValueError: If the text is not a valid integer.
    """
    return int(value)


def parse_bool(value: str) -> bool:
    """Convert the text of a config value to a bool.

    Args:
        value: Text read from the config (e.g. "true").
    Returns:
        The converted value (e.g. True).
    Raises:
        ValueError: If the text is not a valid bool.
    """
    boolean = value.strip()
    if boolean.lower() == "true":
        return True
    elif boolean.lower() == "false":
        return False
    else:
        raise ValueError("expected True or False")


def parse_coord(value: str) -> tuple[int, int]:
    """Convert the text of a config coordinate to an (x, y) tuple.

    Args:
        value: Text read from the config (e.g. "2,3").
    Returns:
        The converted coordinate (e.g. (2, 3)).
    Raises:
        ValueError: If it does not have exactly 2 integers.
    """
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError("expected x,y")
    return (parse_int(parts[0]), parse_int(parts[1]))


def parse_str(value: str) -> str:
    """Validate a config text value that cannot be empty.

    Args:
        value: Text read from the config (e.g. "maze.txt").
    Returns:
        The same text, with no leading or trailing spaces
        (e.g. "maze.txt").
    Raises:
        ValueError: If the text is empty or only has spaces.
    """
    text = value.strip()
    if not text:
        raise ValueError("expected a non-empty value")
    return text


CONVERTERS: dict[str, Callable[[str], Any]] = {
    "WIDTH": parse_int,
    "HEIGHT": parse_int,
    "ENTRY": parse_coord,
    "EXIT": parse_coord,
    "OUTPUT_FILE": parse_str,
    "PERFECT": parse_bool,
    "SEED": parse_int,
    "WALL_SIZE": parse_int
}
REQUIRED: list[str] = [
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT"
]


def parser(file: str) -> dict[str, Any]:
    """Read the config file and return the converted values.

    Args:
        file: Path to the config file.
    Returns:
        Dictionary with the config values (e.g. {"WIDTH": 20, ...}).
    Raises:
        ValueError: If the file has an invalid line, an unknown,
            duplicate or missing key, or an invalid value.
        OSError: If the file cannot be opened.
    """
    raw: dict[str, str] = {}
    with open(file, "r") as fl:
        for num, line in enumerate(fl, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(f"line {num}: expected KEY=VALUE")
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if key not in CONVERTERS:
                raise ValueError(f"line {num}: unknown key '{key}'")
            if key in raw:
                raise ValueError(f"line {num}: duplicate key '{key}'")
            raw[key] = value
    for key in REQUIRED:
        if key not in raw:
            raise ValueError(f"missing key '{key}'")
        config: dict[str, Any] = {"SEED": None, "WALL_SIZE": 23}
    for key, value in raw.items():
        try:
            config[key] = CONVERTERS[key](value)
        except ValueError as e:
            raise ValueError(f"invalid value for {key}: '{value}' ({e})")
    return config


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
        from display.l_graphic import ml_graphic
        display_config = {
                'height': config["HEIGHT"],
                'width': config["WIDTH"],
                'x_size': config["WALL_SIZE"],
                'y_size': config["WALL_SIZE"],
            }
        ml = ml_graphic(display_config)
        ml.run_program(gen)

    except (ValueError, OSError) as e:
        sys.stderr.write(f"\nError - {e}\n")
        sys.exit(1)

    except Exception as e:
        sys.stderr.write(f"\nUnexpected error - {e}\n")
        sys.exit(1)
