"""Busca do menor caminho entre entrada e saida com BFS."""
from mazegen.maze import Matrix, Cell
from collections import deque


def valid_directions(
        cord: tuple[int, int],
        map: Matrix
) -> list[str]:
    """Lista as direcoes por onde da para andar a partir da celula.

    Args:
        cord: Coordenada (x, y) da celula atual.
        map: Labirinto ja gerado.

    Returns:
        Direcoes cuja parede esta aberta e cujo vizinho esta dentro da
        grade e fora do 42.
    """

    x, y = cord
    height = map._height
    width = map._width
    neighbors = {
        "North": (x, y - 1),
        "East": (x + 1, y),
        "South": (x, y + 1),
        "West": (x - 1, y),
    }

    compass: dict[str, bool] = {}

    for direction, (nx, ny) in neighbors.items():
        inside = 0 <= nx < width and 0 <= ny < height
        if inside and map._cells[ny][nx].valid:
            # verifica se existe passagem pela direcao
            compass[direction] = not map._cells[y][x].has_wall(direction)
        else:
            compass[direction] = False

    available = [
        direction
        for direction, is_valid in compass.items()
        if is_valid
    ]
    return available


def find_paths(queue: deque[Cell],
               visited: set[Cell],
               map: Matrix, exit: tuple[int, int]
               ) -> dict[tuple[int, int], tuple[tuple[int, int], str]]:
    """Explora o labirinto em ondas a partir da fila inicial.

    Args:
        queue: Fila de celulas a explorar (comeca com a entrada).
        visited: Celulas ja colocadas na fila.
        map: Labirinto ja gerado.
        exit: Coordenada (x, y) da saida; a busca para ao chega-la.

    Returns:
        Dicionario {celula: (celula_anterior, direcao)} com o caminho
        usado para chegar em cada celula visitada.
    """

    came_from: dict[tuple[int, int], tuple[tuple[int, int], str]] = {}
    while queue:
        cell = queue.popleft()

        if cell._cord == exit:
            break

        availables = valid_directions(cell._cord, map)
        if availables:
            for available in availables:
                nx, ny = cell._neighbors[available]
                nextCell = map._cells[ny][nx]
                if nextCell in visited:
                    continue
                visited.add(nextCell)
                came_from[nextCell._cord] = (cell._cord, available)
                queue.append(nextCell)
    return came_from


def find_the_way(
        came_from: dict[tuple[int, int], tuple[tuple[int, int], str]],
        exit: tuple[int, int]
) -> list[tuple[int, int]]:
    """Reconstroi o caminho voltando da saida ate a entrada.

    Args:
        came_from: Resultado de find_paths.
        exit: Coordenada (x, y) da saida.

    Returns:
        Lista de coordenadas da entrada ate a saida (inclusive), ou lista
        vazia se a saida nao foi alcancada.
    """

    if exit not in came_from:
        return []

    path: list[tuple[int, int]] = []
    current = exit
    while current in came_from:
        path.append(current)
        cord, _ = came_from[current]
        current = cord

    path.append(current)
    path.reverse()
    return path


def bfs(
        entry: tuple[int, int],
        exit: tuple[int, int],
        map: Matrix
) -> list[tuple[int, int]]:
    """Calcula o menor caminho entre a entrada e a saida.

    Args:
        entry: Coordenada (x, y) da entrada.
        exit: Coordenada (x, y) da saida.
        map: Labirinto ja gerado.

    Returns:
        Lista de coordenadas da entrada ate a saida (inclusive), ou lista
        vazia se nao houver caminho.

    Raises:
        ValueError: Se a entrada ou a saida estiverem fora da grade.
    """
    x, y = entry
    ex, ey = exit
    if not (0 <= x < map._width and 0 <= y < map._height):
        raise ValueError("Invalid init cell")

    if not (0 <= ex < map._width and 0 <= ey < map._height):
        raise ValueError("Invalid exit cell")

    cell = map._cells[y][x]
    queue = deque([cell])
    visited = set([cell])
    came_from = find_paths(queue, visited, map, exit)
    the_way = find_the_way(came_from, exit)
    return the_way
