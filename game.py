"""Правила игры «Тетрис»: фигуры, движение и удаление заполненных рядов."""

import random

COLUMNS = 10
ROWS = 20

# Фигура задаётся прямоугольником без пустых крайних строк и столбцов.
# Буква обозначает занятую клетку, точка - свободную.
SHAPES: dict[str, tuple[str, ...]] = {
    "I": ("IIII",),
    "O": ("OO", "OO"),
    "T": (".T.", "TTT"),
    "S": (".SS", "SS."),
    "Z": ("ZZ.", ".ZZ"),
    "J": ("J..", "JJJ"),
    "L": ("..L", "LLL"),
}

# Индекс - сколько рядов исчезло за один ход.
LINE_POINTS = (0, 100, 300, 500, 800)


class Piece:
    """Падающая фигура. x и y - левый верхний угол её прямоугольника."""

    def __init__(self, kind: str) -> None:
        self.kind = kind
        self.shape = SHAPES[kind]
        self.x = (COLUMNS - len(self.shape[0])) // 2
        self.y = 0

    def cells(self) -> list[tuple[int, int]]:
        """Возвращает координаты четырёх клеток фигуры на поле."""
        result = []
        for row, line in enumerate(self.shape):
            for column, char in enumerate(line):
                if char != ".":
                    result.append((self.x + column, self.y + row))
        return result

    def turned_shape(self) -> tuple[str, ...]:
        """Поворачивает рисунок на 90 градусов по часовой стрелке."""
        # После поворота первый столбец снизу вверх становится первой строкой.
        return tuple("".join(column) for column in zip(*reversed(self.shape)))


class TetrisGame:
    """Хранит поле, текущую фигуру, следующую фигуру и результат партии."""

    def __init__(self) -> None:
        self.start()

    def start(self) -> None:
        """Очищает поле и начинает новую партию."""
        # В каждой строке свой список, иначе запись меняла бы сразу все ряды.
        self.board = [[""] * COLUMNS for row in range(ROWS)]
        self.score = 0
        self.lines = 0
        self.state = "playing"
        self.bag: list[str] = []
        self.next_kind = self.draw_kind()
        self.spawn_piece()

    def draw_kind(self) -> str:
        """Выбирает фигуру из перемешанного набора семи разных фигур."""
        if not self.bag:
            self.bag = list(SHAPES)
            random.shuffle(self.bag)
        return self.bag.pop()

    def spawn_piece(self) -> None:
        """Переносит следующую фигуру на поле и проверяет место для неё."""
        self.piece = Piece(self.next_kind)
        self.next_kind = self.draw_kind()
        if not self.fits():
            self.state = "over"

    def fits(self) -> bool:
        """Проверяет границы поля и столкновения с неподвижными клетками."""
        for x, y in self.piece.cells():
            if not (0 <= x < COLUMNS and 0 <= y < ROWS):
                return False
            if self.board[y][x]:
                return False
        return True

    def move(self, dx: int, dy: int) -> bool:
        """Сдвигает фигуру. При столкновении возвращает её на место."""
        if self.state != "playing":
            return False
        self.piece.x += dx
        self.piece.y += dy
        if self.fits():
            return True
        self.piece.x -= dx
        self.piece.y -= dy
        return False

    def rotate(self) -> None:
        """Поворачивает фигуру, если для неё хватает места."""
        if self.state == "playing":
            old_shape = self.piece.shape
            self.piece.shape = self.piece.turned_shape()
            if not self.fits():
                self.piece.shape = old_shape

    def clear_lines(self) -> None:
        """Удаляет полные ряды и начисляет очки за один ход."""
        remaining = [row for row in self.board if not all(row)]
        count = ROWS - len(remaining)
        # Уровень для начисления очков берётся до удаления рядов.
        self.score += LINE_POINTS[count] * self.level()
        self.lines += count
        self.board = [[""] * COLUMNS for row in range(count)] + remaining

    def step(self) -> bool:
        """Опускает фигуру на клетку. Возвращает True, если она легла."""
        if self.state != "playing" or self.move(0, 1):
            return False
        for x, y in self.piece.cells():
            self.board[y][x] = self.piece.kind
        self.clear_lines()
        self.spawn_piece()
        return True

    def drop(self) -> None:
        """Сбрасывает фигуру до первого препятствия и закрепляет её."""
        while self.move(0, 1):
            pass
        self.step()

    def toggle_pause(self) -> None:
        """Ставит игру на паузу или продолжает её."""
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "playing"

    def level(self) -> int:
        """Возвращает уровень: каждые десять рядов он растёт на один."""
        return 1 + self.lines // 10

    def delay(self) -> int:
        """Возвращает интервал между падениями в миллисекундах."""
        return max(100, 700 - 60 * (self.level() - 1))
