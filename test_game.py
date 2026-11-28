"""Проверка правил «Тетриса». Запуск: python -m unittest -v."""

import unittest

from game import COLUMNS, ROWS, SHAPES, Piece, TetrisGame


class TestTetrisGame(unittest.TestCase):
    """Каждый тест начинает с отдельной партии."""

    def setUp(self) -> None:
        self.game = TetrisGame()

    def test_seven_pieces(self) -> None:
        """В первой семёрке встречаются все семь фигур."""
        kinds = [self.game.piece.kind, self.game.next_kind]
        kinds.extend(self.game.draw_kind() for turn in range(5))
        self.assertEqual(set(kinds), set(SHAPES))

    def test_four_rotations(self) -> None:
        """Четыре поворота возвращают исходные клетки у каждой фигуры."""
        for kind in SHAPES:
            with self.subTest(kind=kind):
                self.game.piece = Piece(kind)
                original = self.game.piece.cells()
                for turn in range(4):
                    self.game.rotate()
                    self.assertEqual(len(set(self.game.piece.cells())), 4)
                self.assertEqual(self.game.piece.cells(), original)

    def test_rotation_at_wall(self) -> None:
        """Вертикальная палка у правой стены не может лечь поперёк."""
        self.game.piece = Piece("I")
        self.game.rotate()
        self.game.piece.x = COLUMNS - 1
        before = self.game.piece.cells()
        self.game.rotate()
        self.assertEqual(self.game.piece.cells(), before)

    def test_move_blocked(self) -> None:
        """Фигура не проходит сквозь стену или другую фигуру."""
        self.game.piece = Piece("O")
        self.game.piece.x = 0
        self.game.board[0][2] = "L"
        self.assertFalse(self.game.move(-1, 0))
        self.assertFalse(self.game.move(1, 0))
        self.assertEqual(self.game.piece.x, 0)

    def test_drop_on_stack(self) -> None:
        """Сброс ставит квадрат над препятствием и выдаёт следующую фигуру."""
        self.game.piece = Piece("O")
        self.game.board[ROWS - 1][4] = "T"
        expected = self.game.next_kind
        self.game.drop()
        self.assertEqual(self.game.board[-3][4:6], ["O", "O"])
        self.assertEqual(self.game.board[-2][4:6], ["O", "O"])
        self.assertEqual(self.game.board[-1][4:6], ["T", ""])
        self.assertEqual(self.game.piece.kind, expected)

    def test_line_points(self) -> None:
        """Проверяет очки за один, два, три и четыре ряда."""
        for count, points in enumerate((100, 300, 500, 800), start=1):
            with self.subTest(count=count):
                self.game.start()
                self.game.piece = Piece("I")
                self.game.rotate()
                self.game.piece.x = 0
                for row in self.game.board[-count:]:
                    row[1:] = ["J"] * (COLUMNS - 1)
                self.game.drop()
                self.assertEqual(self.game.lines, count)
                self.assertEqual(self.game.score, points)
                self.assertEqual(len(self.game.board), ROWS)
                self.assertEqual(sum(bool(cell) for row in self.game.board
                                     for cell in row), 4 - count)

    def test_row_order(self) -> None:
        """После удаления разделённых рядов остальные сохраняют порядок."""
        self.game.board[-1] = ["S"] * COLUMNS
        self.game.board[-2][0] = "J"
        self.game.board[-3] = ["S"] * COLUMNS
        self.game.board[-4][1] = "L"
        self.game.clear_lines()
        self.assertEqual(self.game.board[-1][0], "J")
        self.assertEqual(self.game.board[-2][1], "L")

    def test_next_level(self) -> None:
        """Проверяет начисление очков до и после смены уровня."""
        self.game.lines = 9
        self.game.board[-1] = ["T"] * COLUMNS
        self.game.clear_lines()
        self.assertEqual((self.game.score, self.game.level()), (100, 2))
        self.assertEqual(self.game.delay(), 640)
        self.game.board[-1] = ["T"] * COLUMNS
        self.game.clear_lines()
        self.assertEqual(self.game.score, 300)
        self.game.lines = 200
        self.assertEqual(self.game.delay(), 100)

    def test_pause(self) -> None:
        """На паузе все игровые действия сохраняют положение фигуры."""
        original = self.game.piece.cells()
        self.game.toggle_pause()
        self.game.drop()
        self.game.rotate()
        self.assertFalse(self.game.move(1, 0))
        self.assertFalse(self.game.step())
        self.assertEqual(self.game.piece.cells(), original)
        self.game.toggle_pause()
        self.game.step()
        self.assertEqual(self.game.piece.y, 1)

    def test_game_over_and_restart(self) -> None:
        """Если место старта занято, продолжить можно только новой партией."""
        self.game.board[0] = ["L"] * COLUMNS
        self.game.spawn_piece()
        self.game.toggle_pause()
        self.assertEqual(self.game.state, "over")
        self.game.start()
        self.assertEqual(self.game.state, "playing")
        self.assertEqual((self.game.score, self.game.lines), (0, 0))
        self.assertFalse(any(any(row) for row in self.game.board))


if __name__ == "__main__":
    unittest.main()
