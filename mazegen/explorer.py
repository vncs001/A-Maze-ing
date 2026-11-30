# Classe explorer serve como representacao de alguem percorrendo as celulas
class Explorer():
    def __init__(self, first_cell: tuple[int, int]) -> None:
        self._location: tuple[int, int] = first_cell
        self._traces: list[tuple[int, int]]
        self._steps: int
        self._compass: dict[str, tuple[int, int]] = {
            "North": (0, -1),
            "East": (1, 0),
            "South": (0, 1),
            "West": (-1, 0),
        }

    def move(self, direction: str) -> None:
        dx, dy = self._compass[direction]
        x, y = self._location
        self._location = (x + dx, y + dy)
