"""Braiding: transforma um labirinto perfeito num tabuleiro com loops."""
import random
from mazegen.dfs import oposite_wall
from mazegen.maze import Cell, Matrix


def count_openings(cell: Cell) -> int:
    """Conta quantas paredes da celula estao abertas.

    Args:
        cell: Celula a ser verificada.

    Returns:
        Numero de paredes abertas (0 a 4). Paredes da borda nunca
        sao abertas, entao nunca entram na conta.
    """
    values = cell._wall.values()
    total: int = 0
    for i in values:
        if not i:
            total += 1
    return total


def find_dead_ends(map: Matrix) -> list[Cell]:
    """Lista os becos sem saida do labirinto.

    Args:
        map: Labirinto ja gerado.

    Returns:
        Celulas validas (fora do 42) com exatamente uma abertura.
    """
    dead_ends: list[Cell] = []
    for row in map._cells:
        for cell in row:
            if cell.valid and count_openings(cell) == 1:
                dead_ends.append(cell)
    return dead_ends


def can_open(cell: Cell, direction: str, map: Matrix) -> bool:
    """Diz se a parede pode ser aberta para criar um novo caminho.

    Args:
        cell: Celula de origem.
        direction: "North", "East", "South" ou "West".
        map: Labirinto.

    Returns:
        True se a celula e o vizinho sao validos (fora do 42), a parede
        esta fechada e o vizinho existe dentro da grade.
    """
    if not cell.valid:
        return False
    if not cell._wall[direction]:
        return False
    nx, ny = cell._neighbors[direction]
    if not (0 <= nx < map._width and 0 <= ny < map._height):
        return False
    return map._cells[ny][nx].valid


def open_wall(cell: Cell, direction: str, map: Matrix) -> None:
    """Abre a parede entre a celula e o vizinho, dos dois lados.

    Args:
        cell: Celula de origem.
        direction: "North", "East", "South" ou "West".
        map: Labirinto.
    """
    nx, ny = cell._neighbors[direction]
    next_cell = map._cells[ny][nx]
    map.carve_path(cell, direction)
    cell._wall[direction] = False
    next_cell._wall[oposite_wall(direction)] = False


def is_open_3x3(x0: int, y0: int, map: Matrix) -> bool:
    """Diz se o bloco 3x3 com canto superior esquerdo em (x0, y0) esta aberto.

    Um bloco esta aberto quando as 12 paredes internas estao abertas.
    Quem chama garante que o bloco cabe inteiro na grade.

    Args:
        x0: Coluna do canto superior esquerdo do bloco.
        y0: Linha do canto superior esquerdo do bloco.
        map: Labirinto.

    Returns:
        True se nenhuma parede interna do bloco estiver fechada.
    """
    for dy in range(3):
        for dx in range(3):
            cell = map._cells[y0 + dy][x0 + dx]
            if not cell.valid:
                return False
            if dx < 2 and cell._wall["East"]:
                return False
            if dy < 2 and cell._wall["South"]:
                return False
    return True


def creates_3x3(cell: Cell, direction: str, map: Matrix) -> bool:
    """Diz se abrir essa parede formaria uma area aberta 3x3.

    Abre a parede temporariamente, verifica os blocos 3x3 que contem a
    celula e devolve a parede ao estado original antes de responder.

    Args:
        cell: Celula de origem.
        direction: "North", "East", "South" ou "West".
        map: Labirinto.

    Returns:
        True se algum bloco 3x3 ficaria totalmente aberto.
    """
    x, y = cell._cord
    nx, ny = cell._neighbors[direction]
    next_cell = map._cells[ny][nx]
    back = oposite_wall(direction)

    old_here = cell._wall[direction]
    old_there = next_cell._wall[back]
    cell._wall[direction] = False
    next_cell._wall[back] = False

    found = False
    for y0 in range(y - 2, y + 1):
        for x0 in range(x - 2, x + 1):
            inside = (0 <= x0 and x0 + 2 < map._width
                      and 0 <= y0 and y0 + 2 < map._height)
            if inside and is_open_3x3(x0, y0, map):
                found = True

    cell._wall[direction] = old_here
    next_cell._wall[back] = old_there
    return found


def braid(map: Matrix) -> None:
    """Remove os becos sem saida abrindo paredes, criando loops.

    Args:
        map: Labirinto perfeito ja gerado (pelo dfs).
    """
    dead_ends = find_dead_ends(map)
    random.shuffle(dead_ends)
    for cell in dead_ends:
        if count_openings(cell) != 1:
            continue
        options: list[str] = []
        for direction in ("North", "East", "South", "West"):
            if (can_open(cell, direction, map)
                    and not creates_3x3(cell, direction, map)):
                options.append(direction)
        if not options:
            continue
        direction = random.choice(options)
        open_wall(cell, direction, map)
