"""Игровое поле и панель результата в окне Tkinter."""

import tkinter as tk

from game import COLUMNS, ROWS, SHAPES, TetrisGame

BACKGROUND = "#f3f1e8"
FIELD = "#183535"
GRID = "#294746"
INK = "#193936"
MUTED = "#506963"
COLORS = {
    "I": "#74cddb", "O": "#efcd73", "T": "#b69cde", "S": "#68c4a8",
    "Z": "#e78382", "J": "#85ace4", "L": "#efa06f",
}


class GameView(tk.Canvas):
    """Рисует клетки и результат в одном масштабе."""

    def __init__(self, parent: tk.Tk, game: TetrisGame) -> None:
        super().__init__(parent, bg=BACKGROUND, highlightthickness=0)
        self.game = game
        self.bind("<Configure>", self.draw)

    def block(self, x: int, y: int, size: int, kind: str) -> None:
        """Рисует одну клетку тетромино, оставляя зазор между клетками."""
        self.create_rectangle(x + 1, y + 1, x + size - 1, y + size - 1,
                              fill=COLORS[kind], outline="")

    def draw(self, event: tk.Event | None = None) -> None:
        """Перерисовывает поле после хода или изменения размера окна."""
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        # Десять клеток занимает поле, восемь - панель и отступы.
        size = max(1, min(width // 18, height // (ROWS + 2)))
        left = (width - 18 * size) // 2 + size // 2
        top = (height - ROWS * size) // 2
        right = left + COLUMNS * size
        bottom = top + ROWS * size
        self.create_rectangle(left, top, right, bottom, fill=FIELD, outline="")
        for column in range(1, COLUMNS):
            x = left + column * size
            self.create_line(x, top, x, bottom, fill=GRID)
        for row in range(1, ROWS):
            y = top + row * size
            self.create_line(left, y, right, y, fill=GRID)

        for row, line in enumerate(self.game.board):
            for column, kind in enumerate(line):
                if kind:
                    self.block(left + column * size, top + row * size,
                               size, kind)
        if self.game.state != "over":
            for x, y in self.game.piece.cells():
                self.block(left + x * size, top + y * size,
                           size, self.game.piece.kind)
        self.draw_panel(right + size, top, size)
        if self.game.state != "playing":
            self.draw_status(left, right, (top + bottom) // 2, size)

    def label(self, x: float, y: float, text: str, pixels: float,
              color: str = INK, weight: str = "normal") -> None:
        """Выводит подпись. Отрицательный размер шрифта задаётся в пикселях."""
        self.create_text(x, y, text=text, anchor="nw", fill=color,
                         font=("Helvetica", -max(8, int(pixels)), weight))

    def draw_panel(self, x: int, y: int, size: int) -> None:
        """Показывает результат и рисунок следующей фигуры."""
        self.label(x, y, "Тетрис", 1.55 * size, weight="bold")
        self.label(x, y + 3 * size, "СЧЁТ", 0.60 * size, MUTED, "bold")
        self.label(x, y + 3.8 * size, str(self.game.score),
                   1.55 * size, weight="bold")
        self.label(x, y + 6.4 * size, f"Линии   {self.game.lines}", 0.8 * size)
        self.label(x, y + 7.8 * size, f"Уровень   {self.game.level()}",
                   0.8 * size)
        self.create_line(x, y + 10 * size, x + 6 * size, y + 10 * size,
                         fill="#b3c2b8")
        self.label(x, y + 11 * size, "ДАЛЬШЕ", 0.60 * size, MUTED, "bold")
        kind = self.game.next_kind
        for row, line in enumerate(SHAPES[kind]):
            for column, char in enumerate(line):
                if char != ".":
                    self.block(x + column * size, y + (13 + row) * size,
                               size, kind)
        self.label(x, y + 17 * size, "Esc   Пауза", 0.7 * size, MUTED)
        self.label(x, y + 18.3 * size, "F1     Правила", 0.7 * size, MUTED)

    def draw_status(self, left: int, right: int, y: int, size: int) -> None:
        """Выводит над полем сообщение о паузе или конце игры."""
        if self.game.state == "paused":
            title = "Пауза"
            hint = "Esc · Продолжить"
        else:
            title = "Игра окончена"
            hint = "F2 · Новая игра"
        self.create_rectangle(left, y - 2 * size, right, y + 2 * size,
                              fill="#244442", outline="")
        self.label(left + size / 2, y - 1.4 * size, title, 1.15 * size,
                   "white", "bold")
        self.label(left + size / 2, y + 0.45 * size, hint, 0.72 * size,
                   "#e5efe7")
