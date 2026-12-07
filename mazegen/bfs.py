"""Shortest path search between entry and exit using BFS."""
from mazegen.maze import Matrix, Cell
from collections import deque


def valid_directions(
        cord: tuple[int, int],
        map: Matrix
) -> list[str]:
    """List the directions you can move to from the cell.

    Args:
        cord: (x, y) coordinate of the current cell.
        map: Already generated maze.

    Returns:
        Directions whose wall is open and whose neighbour is inside the
        grid and outside the 42 pattern.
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
    """Explore the maze in waves starting from the initial queue.

    Args:
        queue: Queue of cells to explore (starts with the entry).
        visited: Cells already added to the queue.
        map: Already generated maze.
        exit: (x, y) coordinate of the exit; the search stops when it
            reaches it.

    Returns:
        Dictionary {cell: (previous_cell, direction)} with the step used
        to reach each visited cell.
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
    """Rebuild the path by walking back from the exit to the entry.

    Args:
        came_from: Result of find_paths.
        exit: (x, y) coordinate of the exit.

    Returns:
        List of coordinates from entry to exit (inclusive), or an empty
        list if the exit was not reached.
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
    """Compute the shortest path between the entry and the exit.

    Args:
        entry: (x, y) coordinate of the entry.
        exit: (x, y) coordinate of the exit.
        map: Already generated maze.

    Returns:
        List of coordinates from entry to exit (inclusive), or an empty
        list if there is no path.

    Raises:
        ValueError: If the entry or the exit is outside the grid.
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
