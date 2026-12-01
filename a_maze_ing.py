#!python3
import sys
from typing import Any, Callable
from mazegen.maze import Matrix
from mazegen.dfs import dfs
from mazegen.bfs import bfs

# ALGORITMOS PARA PROCURAR
# 1. BFS Procurar
# 2. Hunting and kill
# 3. Prims


# Validar se o config.txt esta com tudo em ordem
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
        if len(sys.argv) != 2 or not sys.argv[1].endswith(".txt"):
            raise ValueError("Invalid input, usage: "
                             "python3 a_maze_ing.py config.txt")

        config = parser(sys.argv[1])  # DEBUG: "config.txt"
        if not config:
            raise ValueError("Invalid config file")

        matrix = Matrix(config["WIDTH"], config["HEIGHT"])
        matrix.build()

        if config["PERFECT"]:
            dfs(config["ENTRY"], matrix)
            way: list[tuple[int, int]] = bfs(
                config["ENTRY"], config["EXIT"], matrix
            )
        matrix.print_matrix()

    except ValueError as e:
        print(f"Error - {e}")

    except FileNotFoundError:
        print(f"Error - File '{sys.argv[1]}' does not exist")
        sys.exit(1)

    except SyntaxError as e:
        print(f" SyntaxError - {e}")
