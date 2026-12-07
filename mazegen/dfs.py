"""Perfect maze generation with DFS (recursive backtracker)."""
from mazegen.maze import Matrix
import random

# DFS logic:
# 1. Pick a starting cell and mark it as visited.
# 2. Look at its four neighbours (North, South, East and West).
# 3. Keep only the neighbours that have not been visited yet.
# 4. If there are available neighbours:
#   - Pick one at random.
#   - Break the wall between the current cell and the chosen one.
#   - Mark the new cell as visited.
#   - Move to it.
# 5. If there are no available neighbours:
#   - Go back to the previous cell.
#   - Keep looking for unvisited neighbours.
# 6. Stop when every cell has been visited.


def valid_directions(
        cord: tuple[int, int],
        map: Matrix
) -> list[str]:
    """List the directions to neighbours not visited yet.

    Args:
        cord: (x, y) coordinate of the current cell.
        map: Maze.

    Returns:
        Directions ("North", "East", "South", "West") whose neighbour is
        inside the grid and not visited yet. Cells of the 42 pattern
        count as visited, so they never appear.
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
    """Return the opposite direction (e.g. "North" -> "South").

    Args:
        direction: "North", "East", "South" or "West".

    Returns:
        The opposite direction, used to open the wall on the
        neighbour's side.
    """
    oposite = {
        "North": "South",
        "East": "West",
        "South": "North",
        "West": "East",
    }
    return oposite[direction]


def dfs(entry: tuple[int, int], map: Matrix) -> None:
    """Carve a perfect maze starting from the entry.

    Uses a stack: moves to a random unvisited neighbour, opening the
    wall between the two, and goes back (pop) when there are no
    neighbours left. Stops when every reachable cell has been visited.

    Args:
        entry: (x, y) coordinate of the starting cell.
        map: Already built maze (build), with every wall closed.

    Raises:
        ValueError: If the entry is outside the grid.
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
