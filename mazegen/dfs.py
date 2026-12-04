#!python3
"""Geracao do labirinto perfeito com DFS (recursive backtracker)."""
from mazegen.maze import Matrix
import random

# Logica DFS:
# 1. Escolha uma célula inicial e marque como visitada.
# 2. Observe os quatro vizinhos (Norte, Sul, Leste e Oeste).
# 3. Filtre os vizinhos que ainda não foram visitados.
# 4. Se houver vizinhos disponíveis:- Escolha um aleatoriamente.
#   - Quebre a parede entre a célula atual e a escolhida.
#   - Marque a nova célula como visitada.
#   - Avance para ela.
# 5. Se não houver vizinhos disponíveis:- Volte para a célula anterior.
#   - Continue procurando vizinhos não visitados.
# 6. Termine quando todas as células tiverem sido visitadas.


def valid_directions(
        cord: tuple[int, int],
        map: Matrix
) -> list[str]:
    """Lista as direcoes para vizinhos ainda nao visitados.

    Args:
        cord: Coordenada (x, y) da celula atual.
        map: Labirinto.

    Returns:
        Direcoes ("North", "East", "South", "West") cujo vizinho esta
        dentro da grade e ainda nao foi visitado. Celulas do 42 contam
        como visitadas, entao nunca aparecem.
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
        if 0 <= nx < width and 0 <= ny < height:
            compass[direction] = not map._cells[ny][nx].visited
        else:
            compass[direction] = False

    available = [
        direction
        for direction, is_valid in compass.items()
        if is_valid
    ]
    return available


def oposite_wall(direction: str) -> str:
    """Devolve a direcao oposta (ex.: "North" -> "South").

    Args:
        direction: "North", "East", "South" ou "West".

    Returns:
        A direcao oposta, usada para abrir a parede do lado do vizinho.
    """
    oposite = {
        "North": "South",
        "East": "West",
        "South": "North",
        "West": "East",
    }
    return oposite[direction]


def dfs(entry: tuple[int, int], map: Matrix) -> None:
    """Escava um labirinto perfeito a partir da entrada.

    Usa uma pilha: avanca para um vizinho nao visitado sorteado, abrindo a
    parede entre os dois, e volta (pop) quando nao ha mais vizinhos.
    Termina quando todas as celulas alcancaveis foram visitadas.

    Args:
        entry: Coordenada (x, y) da celula inicial.
        map: Labirinto ja construido (build), com todas as paredes fechadas.

    Raises:
        ValueError: Se a entrada estiver fora da grade.
    """
    x, y = entry

    if not (0 <= x < map._width and 0 <= y < map._height):
        raise ValueError("Invalid init cell")

    cell = map._cells[y][x]
    cell.visit()
    stack = [cell]

    while stack:
        cell = stack[-1]
        available = valid_directions(cell._cord, map)

        if available:

            direction = random.choice(available)
            x, y = cell._neighbors[direction]
            nextCell = map._cells[y][x]
            map.carve_path(cell, direction)
            cell._wall[direction] = False
            nextCell._wall[oposite_wall(direction)] = False
            nextCell.visit()
            stack.append(nextCell)

        else:
            stack.pop()
