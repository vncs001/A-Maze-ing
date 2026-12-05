import sys
from typing import Any, Callable
from mazegen.generator import MazeGenerator


def parse_int(value: str) -> int:
    """Converte o texto de um valor do config em inteiro.

    Args:
        value: Texto lido do config (ex.: "20").
    Returns:
        O valor convertido (ex.: 20).
    Raises:
        ValueError: Se o texto nao for um inteiro valido.
    """
    return int(value)


def parse_bool(value: str) -> bool:
    """Converte o texto de um valor do config em bool.

    Args:
        value: Texto lido do config (ex.: "true").
    Returns:
        O valor convertido (ex.: True).
    Raises:
        ValueError: Se o texto nao for um bool valido.
    """
    boolean = value.strip()
    if boolean.lower() == "true":
        return True
    elif boolean.lower() == "false":
        return False
    else:
        raise ValueError("expected True or False")


def parse_coord(value: str) -> tuple[int, int]:
    """Converte o texto de uma coordenada do config em tupla (x, y).

    Args:
        value: Texto lido do config (ex.: "2,3").
    Returns:
        A coordenada convertida (ex.: (2, 3)).
    Raises:
        ValueError: Se nao tiver exatamente 2 numeros inteiros.
    """
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError("expected x,y")
    return (parse_int(parts[0]), parse_int(parts[1]))


def parse_str(value: str) -> str:
    """Valida um texto do config que nao pode ficar vazio.

    Args:
        value: Texto lido do config (ex.: "maze.txt").
    Returns:
        O mesmo texto, sem espacos nas pontas (ex.: "maze.txt").
    Raises:
        ValueError: Se o texto estiver vazio ou so tiver espacos.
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
    """Le o arquivo de config e devolve os valores convertidos.

    Args:
        file: Caminho do arquivo de config.
    Returns:
        Dicionario com os valores do config (ex.: {"WIDTH": 20, ...}).
    Raises:
        ValueError: Se o arquivo tiver linha invalida, chave desconhecida,
            repetida, faltando, ou valor invalido.
        OSError: Se o arquivo nao puder ser aberto.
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
        config: dict[str, Any] = {"SEED": None, "WALL_SIZE": 42}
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
        print(gen.to_text())
        from display.l_graphic import ml_graphic
        config = {
                'height': config["HEIGHT"],
                'width': config["WIDTH"],
                'x_size': config["WALL_SIZE"],
                'y_size': config["WALL_SIZE"],
            }
        print(gen._path)
        ml = ml_graphic(config)
        ml.run_program(gen.solution, gen.solution_path)

    except (ValueError, OSError) as e:
        sys.stderr.write(f"\nError - {e}\n")
        sys.exit(1)

    except Exception as e:
        sys.stderr.write(f"\nUnexpected error - {e}\n")
        sys.exit(1)
