# mazegen

Reusable maze generator. Builds a maze with a "42" pattern in the middle,
either **perfect** (exactly one path between any two cells) or **braided**
(loops and no dead-ends, usable as a Pac-Man-like board), and computes the
shortest path from the entry to the exit.

## Install

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

## Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(20, 15, entry=(0, 0), exit=(19, 14))
gen.generate()

print(gen.solution)        # "EESSE..." (N, E, S, W letters)
gen.save("maze.txt")       # hex grid + entry + exit + solution
```

## Custom parameters

```python
gen = MazeGenerator(
    width=30,              # number of columns (> 0)
    height=20,             # number of rows (> 0)
    entry=(0, 0),          # (x, y) of the entry
    exit=(29, 19),         # (x, y) of the exit
    perfect=False,         # False = braided board with loops
    seed=42,               # same seed -> same maze (None = random)
)
gen.generate()             # call again for a new maze
```

Invalid parameters raise `ValueError` (size <= 0, entry/exit outside the
maze, entry == exit, entry/exit inside the "42" pattern).

## Accessing the structure

`gen.grid[y][x]` is an `int` with one bit per **closed** wall:

| Bit | Value | Wall  |
|-----|-------|-------|
| 0   | 1     | North |
| 1   | 2     | East  |
| 2   | 4     | South |
| 3   | 8     | West  |

```python
cell = gen.grid[0][0]
has_north_wall = bool(cell & 1)
fully_closed = cell == 15      # cells of the "42" pattern
```

## Accessing the solution

```python
gen.solution         # str: shortest path as letters, e.g. "EESSW"
gen.solution_path    # list[tuple[int, int]]: cells from entry to exit
```

Accessing `grid`, `solution` or `solution_path` before `generate()` raises
`RuntimeError`.

## License

MIT, see `LICENSE.md`.
