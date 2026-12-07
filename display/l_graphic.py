"""Graphical display of the maze using MiniLibX (MLX)."""
from mlx import Mlx
from typing import Any, Literal
from mazegen import MazeGenerator
from mazegen.generator import EAST, NORTH, SOUTH, WEST

MENU_IMAGE = "display/images/MENU.png"
INSTRUCTIONS_IMAGE = "display/images/INSTRUCTIONS.png"


class ml_graphic():
    """MLX window that draws the maze and handles key presses.

    Attributes:
        gen: Generator containing the current maze.
        started: False while the start menu is on the screen.
        show_path: True if the path is visible.
        wall_colors: Wall colors; toggle with the C key.
        wall_index: Index of the current color in wall_colors.
    """
    def __init__(self, param: dict[str, int]) -> None:
        """Saves the maze size and the initial state of the screen.

        Args:
            param: Dictionary containing 'width' and 'height' (in cells) and
                'x_size' and 'y_size' (size of each cell in pixels).
        """
        self.height = param['height']
        self.width = param['width']
        self.rect_w = param['x_size']
        self.rect_h = param['y_size']
        self.address: Any
        self.size_line = 0
        self.x = 0
        self.y = 0
        self.endian: Literal["little", "big"] = "little"
        self.wall_colors: list[str] = ['blue', 'cyan', 'magenta',
                                       'purple', 'white', 'orange']
        self.wall_index: int = 0
        self.started: bool = False
        self.show_path: bool = True

    def colors(self, color: str) -> int:
        """
        Converts a color name to the ARGB value used by MLX.

        Args:
            color: Color name (e.g., “blue”).

        Returns:
            The color as the integer 0xAARRGGBB (alpha 0xFF = opaque).
        """
        self.l_colors = {
           'red':     0xFFFF0000,
           'green':   0xFF00FF00,
           'blue':    0xFF0000FF,
           'yellow':  0xFFFFFF00,
           'cyan':    0xFF00FFFF,
           'magenta': 0xFFFF00FF,
           'orange':  0xFFFF8000,
           'purple':  0xFF8000FF,
           'pink':    0xFFFF69B4,
           'black':   0xFF000000,
           'white':   0xFFFFFFFF
        }
        return self.l_colors[color]

    def draw_west(self, color: str) -> None:
        """Draws the west wall of the cell at (self.x, self.y)."""
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(bpp, byteorder=self.endian)
        offset = self.x * bpp
        for y in range(self.y, self.y + self.rect_h):
            start = (y * self.size_line) + offset
            self.address[start: start + bpp] = color_bytes

    def draw_east(self, color: str) -> None:
        """Draws the east wall of the cell at (self.x, self.y)."""
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(
            bpp,
            byteorder=self.endian
                )
        offset = (self.x + self.rect_w - 1) * bpp
        for y in range(self.y, self.y + self.rect_h):
            start = (y * self.size_line) + offset
            self.address[start: start + bpp] = color_bytes

    def draw_north(self,  color: str) -> None:
        """Draws the north wall of the cell at (self.x, self.y)."""
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(
            bpp,
            byteorder=self.endian
        )
        offset = self.y * self.size_line
        for x in range(self.x, self.x + self.rect_w + 1):
            start = offset + (x * bpp)
            self.address[start: start + bpp] = color_bytes

    def draw_south(self,  color: str) -> None:
        """Draws the south wall of the cell at (self.x, self.y)."""
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(
            bpp,
            byteorder=self.endian
         )
        offset = (self.y + self.rect_h - 1) * self.size_line
        for x in range(self.x, self.x + self.rect_w):
            start = offset + (x * bpp)
            self.address[start: start + bpp] = color_bytes

    def draw_rect(self, color: str) -> None:
        """Draws a square (1/4 of the cell) at the corner of (self.x, self.y).

        Used to mark the path, the entrance, and the exit.
        """
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(bpp, byteorder=self.endian)
        size_w = self.rect_w // 2
        size_h = self.rect_h // 2
        start_x = self.x + (self.rect_w - size_w) // 2
        start_y = self.y + (self.rect_h - size_h) // 2
        for row in range(start_y, start_y + size_h):
            for col in range(start_x, start_x + size_w):
                offset = (row * self.size_line) + (col * bpp)
                self.address[offset: offset + bpp] = color_bytes

    def draw_cell(self, cord: tuple[int, int], color: str) -> None:
        """
        Paints the highlight square of a cell (input, output).

        Args:
            cord: (x, y) coordinate of the cell, in cells.
            color: Name of the color.
        """
        x, y = cord
        self.x = x * self.rect_w
        self.y = y * self.rect_h
        self.draw_rect(color)
        self.x = 0
        self.y = 0

    def draw_path(self, color: str) -> None:
        """Mark all cells of the shortest path on the image.

        Args:
            color: Name of the path's color.
        """
        path = self.gen.solution_path
        for x, y in path:
            self.x = x * self.rect_w
            self.y = y * self.rect_h
            self.draw_rect(color)
        self.x = 0
        self.y = 0

    def draw_maze(self, color: str) -> None:
        """Draws the closed walls of all cells in the gen.grid.

        Args:
            color: The name of the color for the walls.
        """
        for y, row in enumerate(self.gen.grid):
            for x, cell in enumerate(row):
                self.x = x * self.rect_w
                self.y = y * self.rect_h
                if cell & NORTH:
                    self.draw_north(color)
                if cell & EAST:
                    self.draw_east(color)
                if cell & SOUTH:
                    self.draw_south(color)
                if cell & WEST:
                    self.draw_west(color)
        self.x = 0
        self.y = 0

    def draw_pattern(self, color: str) -> None:
        """
        Fills the cells of pattern 42 entirely.

        The cells of pattern 42 are the only ones with all 4 walls closed.

        Args:
            color: The name of the color for the pattern.
        """
        closed = NORTH | EAST | SOUTH | WEST
        for y, row in enumerate(self.gen.grid):
            for x, cell in enumerate(row):
                if cell == closed:
                    self.x = x * self.rect_w
                    self.y = y * self.rect_h
                    self.draw_block(color)
        self.x = 0
        self.y = 0

    def draw_block(self, color: str) -> None:
        """
        Paints the entire cell in (self.x, self.y).
        Args:
        color: Color name.
        """
        bpp = self.bpp // 8
        color_bytes = self.colors(color).to_bytes(bpp, byteorder=self.endian)
        for row in range(self.y, self.y + self.rect_h):
            for col in range(self.x, self.x + self.rect_w):
                offset = (row * self.size_line) + (col * bpp)
                self.address[offset: offset + bpp] = color_bytes

    def render(self) -> None:
        """
        Redraws everything from scratch and displays it in the window.

        Clears the image with opaque black, draws the walls,
        pattern 42, the path
        (if visible), the entrance and exit, and places the instruction panel
        on the left and the maze on the right.
        """
        black = self.colors('black').to_bytes(4, byteorder=self.endian)
        self.address[:] = black * (len(self.address) // 4)
        self.draw_maze(self.wall_colors[self.wall_index])
        next_index = (self.wall_index + 1) % len(self.wall_colors)
        self.draw_pattern(self.wall_colors[next_index])
        if self.show_path:
            self.draw_path('red')
        self.draw_cell(self.gen.entry, 'yellow')
        self.draw_cell(self.gen.exit, 'green')
        self.m.mlx_clear_window(self.mlx_ptr, self.window)
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.window,
                                       self.panel, 0, 0)
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.window,
                                       self.image, self.panel_w, 0)

    def on_key(self, keycode: int, param: Any) -> None:
        """
        Handles key presses: ESC to exit, SPACE to start,
          and P, R, and C while in the maze.

        Args:
            keycode: X11 key code (ESC=65307, SPACE=32, P=112,
                R=114, C=99).
            param: Extra value passed by MLX (not used).
        """
        if keycode == 65307:
            self.m.mlx_loop_exit(self.mlx_ptr)
        if keycode == 32 and not self.started:
            self.started = True
            self.render()
        if keycode == 112 and self.started:
            self.show_path = not self.show_path
            self.render()
        if keycode == 114 and self.started:
            self.gen.seed = None
            self.gen.generate()
            self.render()
        if keycode == 99 and self.started:
            self.wall_index = (self.wall_index + 1) % len(self.wall_colors)
            self.render()

    def on_close(self, param: Any) -> None:
        """
        Ends the loop when the window is closed via the 'X' button.

        Args:
            param: Extra value passed by MLX (not used).
        """
        self.m.mlx_loop_exit(self.mlx_ptr)

    def scale_image(self, src_addr: Any, src_line: int, src_w: int,
                    src_h: int, scale: float) -> tuple[Any, int, int]:
        """
        Creates a resized copy of an image (nearest neighbor).

        Args:
            src_addr: Bytes of the original image.
            src_line: Bytes per row of the original image.
            src_w: Width of the original image.
            src_h: Height of the original image.
            scale: Scaling factor (e.g., 0.5 = half).

        Returns:
            The new image, its width, and its height.
        """
        new_w = int(src_w * scale)
        new_h = int(src_h * scale)
        img = self.m.mlx_new_image(self.mlx_ptr, new_w, new_h)
        dst_addr, _, dst_line, _ = self.m.mlx_get_data_addr(img)
        for y in range(new_h):
            sy = int(y / scale)
            for x in range(new_w):
                sx = int(x / scale)
                src = sy * src_line + sx * 4
                dst = y * dst_line + x * 4
                dst_addr[dst:dst + 4] = src_addr[src:src + 4]
        return img, new_w, new_h

    def run_program(self, gen: MazeGenerator) -> None:
        """
        Opens the window, displays the main menu, and enters the MLX loop.

        Args:
            gen: A generator that already contains a generated maze.

        Raises:
            OSError: If one of the images (menu or panel) cannot be found.
        """
        self.gen = gen
        self.m = Mlx()
        self.mlx_ptr = self.m.mlx_init()
        maze_w = self.width * self.rect_w
        maze_h = self.height * self.rect_h
        panel_src, panel_w, panel_h = self.m.mlx_png_file_to_image(
            self.mlx_ptr, INSTRUCTIONS_IMAGE)
        if not panel_src:
            raise OSError(f"image not found: {INSTRUCTIONS_IMAGE}")
        p_addr, _, p_line, _ = self.m.mlx_get_data_addr(panel_src)
        self.panel, self.panel_w, _ = self.scale_image(
            p_addr, p_line, panel_w, panel_h, maze_h / panel_h)
        self.win_w = self.panel_w + maze_w
        self.window = self.m.mlx_new_window(
                self.mlx_ptr,
                self.win_w,
                self.height * self.rect_h, "Amazing"
                )
        self.image = self.m.mlx_new_image(
            self.mlx_ptr, self.width * self.rect_w, self.height * self.rect_h)
        addr, bpp, size_line, endian = self.m.mlx_get_data_addr(self.image)
        self.address = memoryview(addr).cast('B')
        self.bpp = bpp
        self.size_line = size_line
        if (endian == 1):
            self.endian = "big"
        else:
            self.endian = "little"
        self.menu_src, self.menu_w, self.menu_h = self.m.mlx_png_file_to_image(
            self.mlx_ptr, MENU_IMAGE)
        if not self.menu_src:
            raise OSError(f"menu image not found: {MENU_IMAGE}")
        src_addr, _, self.menu_line, _ = self.m.mlx_get_data_addr(
            self.menu_src)
        self.menu_addr = src_addr
        scale = min(self.win_w / self.menu_w, maze_h / self.menu_h)
        self.menu, self.menu_new_w, self.menu_new_h = self.scale_image(
            self.menu_addr, self.menu_line, self.menu_w, self.menu_h, scale)
        x = (self.win_w - self.menu_new_w) // 2
        y = (maze_h - self.menu_new_h) // 2
        self.m.mlx_put_image_to_window(self.mlx_ptr, self.window,
                                       self.menu, x, y)
        self.m.mlx_key_hook(self.window, self.on_key, None)
        self.m.mlx_hook(self.window, 33, 0, self.on_close, None)
        self.m.mlx_loop(self.mlx_ptr)
        self.m.mlx_destroy_window(self.mlx_ptr, self.window)
