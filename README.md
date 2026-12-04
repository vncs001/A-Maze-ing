# A-Maze-ing

# Material de apoio
- Teoria de grafos:
    https://www.youtube.com/watch?v=7wnAcDsckns

# DFS:
    -> monta a matriz com todas as paredes fechadas
    -> primeira celula escolhe uma parede da celula para quebrar e entrar no vizinho
    -> Continua ate entrar em uma celua sem vizinhos
    -> Quando chegar na sem vizinhos, volta uma celula pra tras e procura outra direcao

    PASSOS:
        -> montar uma matriz fechada
        -> classe celula deve guardar oq tem ao entorno, quais ja foram quebradas e se ja foi vizitada antes

    CELULA:
          N
        +---+       Deve ter as 4 direcoes e oq tem na outra direcao
      O |   | L     podendo ser: Outra celula ou nada. Caso tenha outra celula
        +---+       elas devem ter uma relacao, essa relacao e a parede, podendo
          S         estar quebrada ou inteira

    MATRIZ (6x6):
        
        +---+---+---+---+---+---+  x|__
 (0,0)->|   |   |   |   |   |   |    y 
        +---+---+---+---+---+---+
        |   |   |   |   |   |   |
        +---+---+---+---+---+---+
        |   |   |   |   |   |   |
        +---+---+---+---+---+---+
        |   |   |   |   |   |   |
        +---+---+---+---+---+---+
        |   |   |   |   |   |   |
        +---+---+---+---+---+---+
        |   |   |   |   |   |   |->(6,6)
        +---+---+---+---+---+---+



    def print_matrix(self):
        for y in range(self._height):
            for x in range(self._width):
                print(self._cells[y][x]._cord, end="")
                if x + 1 < self._width:
                    print(self._x_walls[y][x]._rep, end="")
            print("\n")
            for i in range(self._width):
                print(self._y_walls[i][x]._rep, end="")
            print("\n")

## Reusable module: `mazegen`

The maze generation lives in the `mazegen/` package and is shipped as a
single pip-installable file at the root of this repository:
`mazegen-1.0.0-py3-none-any.whl`.

### Build and install

```bash
python3 -m venv .venv && source .venv/bin/activate
make install        # flake8, mypy and build
make package        # builds the package and copies the .whl to the root
pip install mazegen-1.0.0-py3-none-any.whl
```

### Basic example

```python
from mazegen import MazeGenerator

gen = MazeGenerator(20, 15, entry=(0, 0), exit=(19, 14))
gen.generate()

print(gen.solution)        # "EESSE..." (N, E, S, W letters)
gen.save("maze.txt")       # hex grid + entry + exit + solution
```

### Custom parameters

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

### Accessing the structure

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

### Accessing the solution

```python
gen.solution         # str: shortest path as letters, e.g. "EESSW"
gen.solution_path    # list[tuple[int, int]]: cells from entry to exit
```

Accessing `grid`, `solution` or `solution_path` before `generate()` raises
`RuntimeError`.

## AI Usage

    AI was used as search tool, discuss implementation and to write some
    docstrings 