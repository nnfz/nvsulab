import subprocess
import sys
import tkinter as tk
from pathlib import Path

BASE = Path(__file__).resolve().parent
GAMES = [
    ("1. Тетерис", "tetris.py"),
    ("2. Физика шарика", "ball_physics.py"),
    ("3. Переправься через реку", "river_crossing.py"),
    ("4. Имитация дождя", "rain.py"),
    ("5. Игровой лабиринт", "maze.py"),
    ("6. Интеллект врага", "enemy_ai.py"),
]


def launch(filename):
    subprocess.Popen([sys.executable, str(BASE / filename)])


def main():
    root = tk.Tk()
    root.title("Мини-игры на Tkinter")
    root.resizable(False, False)
    tk.Label(root, text="Выберите программу", font=("Arial", 16, "bold")).pack(padx=40, pady=(18, 10))
    for title, filename in GAMES:
        tk.Button(root, text=title, width=30, pady=4, command=lambda f=filename: launch(f)).pack(pady=3)
    tk.Button(root, text="Выход", width=30, pady=4, command=root.destroy).pack(pady=(10, 18))
    root.mainloop()


if __name__ == "__main__":
    main()
