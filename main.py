"""Игра «Тетрис» с графическим интерфейсом. Запуск: python main.py."""

import tkinter as tk
from tkinter import messagebox, ttk

from game import TetrisGame
from view import GameView

RULES = (
    "Заполняйте горизонтальные ряды, чтобы освободить место на поле.\n"
    "Если новая фигура не помещается наверху, партия окончена.\n\n"
    "← →   Сдвинуть фигуру\n↑   Повернуть по часовой стрелке\n"
    "↓   Опустить на клетку\nПробел   Сбросить до упора\n"
    "Esc   Пауза или продолжение\nF2   Новая игра\n\n"
    "За 1, 2, 3 или 4 ряда сразу начисляется 100, 300, 500 или 800\n"
    "очков, умноженных на уровень. Каждые 10 рядов скорость растёт\n"
    "до предела в 100 мс на один шаг."
)


class TetrisApp:
    """Связывает меню, клавиатуру и таймер окна с правилами игры."""

    def __init__(self, root: tk.Tk, game: TetrisGame) -> None:
        self.root = root
        self.game = game
        self.timer: str | None = None
        root.title("Тетрис")
        # Оставляем место для рамки окна, панели задач и меню.
        self.max_width = max(1, root.winfo_screenwidth() - 48)
        self.max_height = max(1, root.winfo_screenheight() - 100)
        self.min_width = min(360, self.max_width)
        self.min_height = min(340, self.max_height)
        root.minsize(self.min_width, self.min_height)
        self.fit_screen()
        self.view = GameView(root, game)
        self.view.pack(fill="both", expand=True)
        self.create_menu()
        root.bind("<KeyPress>", self.on_key)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.schedule()

    def create_menu(self) -> None:
        """Создаёт меню игры, размера окна и справки."""
        bar = tk.Menu(self.root)
        game_menu = tk.Menu(bar, tearoff=False)
        game_menu.add_command(label="Новая игра", accelerator="F2",
                              command=self.new_game)
        game_menu.add_command(label="Пауза / Продолжить", accelerator="Esc",
                              command=self.pause)
        game_menu.add_separator()
        game_menu.add_command(label="Выход", command=self.close)
        bar.add_cascade(label="Игра", menu=game_menu)
        window_menu = tk.Menu(bar, tearoff=False)
        window_menu.add_command(label="По размеру экрана",
                                command=self.fit_screen)
        window_menu.add_command(label="Задать размер…", command=self.ask_size)
        bar.add_cascade(label="Окно", menu=window_menu)
        help_menu = tk.Menu(bar, tearoff=False)
        help_menu.add_command(label="Правила", accelerator="F1",
                              command=self.show_rules)
        bar.add_cascade(label="Справка", menu=help_menu)
        self.root.config(menu=bar)

    def fit_screen(self) -> None:
        """Выбирает начальный размер с учётом ширины и высоты экрана."""
        height = min(self.max_height, 760)
        width = min(self.max_width, max(self.min_width, height * 18 // 22))
        self.root.geometry(f"{width}x{height}")

    def schedule(self) -> None:
        """Оставляет один таймер в игре и снимает его во время паузы."""
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        if self.game.state == "playing":
            self.timer = self.root.after(self.game.delay(), self.tick)

    def tick(self) -> None:
        """Выполняет шаг автоматического падения."""
        self.timer = None
        self.game.step()
        self.view.draw()
        self.schedule()

    def new_game(self) -> None:
        """Очищает поле и запускает таймер для новой партии."""
        self.game.start()
        self.view.draw()
        self.schedule()

    def pause(self) -> None:
        """Переключает паузу из меню или с клавиатуры."""
        self.game.toggle_pause()
        self.view.draw()
        self.schedule()

    def on_key(self, event: tk.Event) -> None:
        """Выполняет действие по нажатой клавише."""
        key = event.keysym
        if key == "F1":
            self.show_rules()
        elif key == "F2":
            self.new_game()
        elif key == "Escape":
            self.pause()
        elif self.game.state == "playing":
            if key == "Left":
                self.game.move(-1, 0)
            elif key == "Right":
                self.game.move(1, 0)
            elif key == "Up":
                self.game.rotate()
            elif key == "Down":
                if self.game.step():
                    self.schedule()
            elif key == "space":
                self.game.drop()
                self.schedule()
            else:
                return
            self.view.draw()

    def show_rules(self) -> None:
        """Показывает правила и останавливает падение на время чтения."""
        resume = self.game.state == "playing"
        if resume:
            self.pause()
        try:
            messagebox.showinfo("Правила", RULES, parent=self.root)
        finally:
            if resume:
                self.pause()

    def ask_size(self) -> None:
        """Открывает окно с полями ввода ширины и высоты."""
        resume = self.game.state == "playing"
        if resume:
            self.pause()
        dialog = tk.Toplevel(self.root)
        dialog.title("Размер окна")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.columnconfigure(1, weight=1)
        width = tk.StringVar(dialog, value=str(self.root.winfo_width()))
        height = tk.StringVar(dialog, value=str(self.root.winfo_height()))
        error = tk.StringVar(dialog)
        for row, (name, value) in enumerate([("Ширина", width),
                                             ("Высота", height)]):
            ttk.Label(dialog, text=name).grid(row=row, column=0, padx=10)
            entry = ttk.Entry(dialog, textvariable=value, width=14)
            entry.grid(row=row, column=1, padx=10, pady=4, sticky="ew")
            if row == 0:
                entry.focus_set()
                entry.selection_range(0, "end")
        limits = (f"Ширина {self.min_width}–{self.max_width}, "
                  f"высота {self.min_height}–{self.max_height} пикс.")
        ttk.Label(dialog, text=limits).grid(row=2, columnspan=2, padx=10)
        ttk.Label(dialog, textvariable=error, foreground="#a23331").grid(
            row=3, columnspan=2, padx=10)

        def apply_size() -> None:
            """Проверяет оба значения до изменения размеров окна."""
            try:
                w = int(width.get())
                h = int(height.get())
            except ValueError:
                error.set("Введите два целых числа.")
                return
            if not (self.min_width <= w <= self.max_width and
                    self.min_height <= h <= self.max_height):
                error.set("Размер вне указанного диапазона.")
                return
            self.root.geometry(f"{w}x{h}")
            dialog.destroy()

        ttk.Button(dialog, text="Применить", command=apply_size).grid(
            row=4, column=0, padx=10, pady=8)
        ttk.Button(dialog, text="Отмена", command=dialog.destroy).grid(
            row=4, column=1, padx=10, pady=8)
        dialog.bind("<Return>", lambda event: apply_size())
        dialog.bind("<Escape>", lambda event: dialog.destroy())
        dialog.grab_set()
        self.root.wait_window(dialog)
        if resume:
            self.pause()

    def close(self) -> None:
        """Отменяет запланированный ход и закрывает приложение."""
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        self.root.destroy()


def main() -> None:
    """Создаёт окно и запускает главный цикл обработки событий."""
    try:
        root = tk.Tk()
    except tk.TclError as error:
        raise SystemExit(f"Не удалось открыть графическое окно: {error}")
    TetrisApp(root, TetrisGame())
    root.mainloop()


if __name__ == "__main__":
    main()
