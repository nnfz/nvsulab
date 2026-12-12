import tkinter as tk
from tkinter import ttk
import random
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

CANVAS_W = 800
CANVAS_H = 500
COLORS = {
    "красный": "red",
    "зелёный": "green",
    "синий": "blue",
    "жёлтый": "gold",
    "оранжевый": "orange",
    "фиолетовый": "purple",
    "чёрный": "black",
    "случайный": None,
}
SHAPES = ["линия", "квадрат", "треугольник", "случайная"]


def random_color():
    return "#%02x%02x%02x" % (
        random.randint(0, 255),
        random.randint(0, 255),
        random.randint(0, 255),
    )


class StartWindow:
    def __init__(self, root):
        self.root = root
        root.title("Лабораторная работа: Tkinter и Matplotlib")
        root.geometry("420x220")
        root.resizable(False, False)
        ttk.Label(
            root,
            text="Графика в Python:\nTkinter Canvas и Matplotlib",
            font=("Arial", 15, "bold"),
            justify="center",
        ).pack(pady=25)
        frame = ttk.Frame(root)
        frame.pack(pady=10)
        ttk.Button(frame, text="Запуск", width=14, command=self.start).grid(
            row=0, column=0, padx=10
        )
        ttk.Button(frame, text="Выход", width=14, command=root.destroy).grid(
            row=0, column=1, padx=10
        )
        self.workspace = None

    def start(self):
        if self.workspace is not None and self.workspace.win.winfo_exists():
            self.workspace.win.lift()
            return
        self.workspace = Workspace(self.root)


class Workspace:
    def __init__(self, master):
        self.win = tk.Toplevel(master)
        self.win.title("Рабочее окно")
        self.win.resizable(False, False)
        self.animating = False
        self.ball = None
        self.dx = 4
        self.dy = 3
        self.after_id = None
        self.build_controls()
        self.canvas = tk.Canvas(
            self.win, width=CANVAS_W, height=CANVAS_H, bg="white", highlightthickness=1,
            highlightbackground="gray",
        )
        self.canvas.pack(padx=8, pady=(0, 8))
        self.status = ttk.Label(
            self.win,
            text="ЛКМ — увеличить фигуру, ПКМ — уменьшить, колесо — масштаб, стрелки — двигать круг",
        )
        self.status.pack(pady=(0, 6))
        self.canvas.bind("<Button-1>", lambda e: self.resize_at(e, 1.15))
        self.canvas.bind("<Button-2>", lambda e: self.resize_at(e, 1 / 1.15))
        self.canvas.bind("<Button-3>", lambda e: self.resize_at(e, 1 / 1.15))
        self.canvas.bind("<MouseWheel>", self.on_wheel)
        self.canvas.bind("<Button-4>", lambda e: self.resize_at(e, 1.1))
        self.canvas.bind("<Button-5>", lambda e: self.resize_at(e, 1 / 1.1))
        self.canvas.bind("<Motion>", self.show_coords)
        self.win.bind("<Key>", self.on_key)
        self.win.bind("<Escape>", lambda e: self.win.destroy())
        self.win.protocol("WM_DELETE_WINDOW", self.close)
        self.canvas.focus_set()

    def build_controls(self):
        top = ttk.Frame(self.win)
        top.pack(fill="x", padx=8, pady=8)
        ttk.Button(top, text="Круг, линия, квадрат", command=self.draw_basic).grid(
            row=0, column=0, padx=3
        )
        self.anim_btn = ttk.Button(top, text="Старт анимации", command=self.toggle_animation)
        self.anim_btn.grid(row=0, column=1, padx=3)
        ttk.Button(top, text="Очистить", command=self.clear).grid(row=0, column=2, padx=3)
        ttk.Button(top, text="Графики функций", command=self.show_plots).grid(
            row=0, column=3, padx=3
        )
        ttk.Button(top, text="Закрыть", command=self.close).grid(row=0, column=4, padx=3)

        opts = ttk.LabelFrame(self.win, text="Случайные фигуры")
        opts.pack(fill="x", padx=8, pady=(0, 8))
        ttk.Label(opts, text="Фигура:").grid(row=0, column=0, padx=4, pady=4)
        self.shape_var = tk.StringVar(value=SHAPES[3])
        ttk.Combobox(
            opts, textvariable=self.shape_var, values=SHAPES, state="readonly", width=13
        ).grid(row=0, column=1, padx=4)
        ttk.Label(opts, text="Цвет:").grid(row=0, column=2, padx=4)
        self.color_var = tk.StringVar(value="случайный")
        ttk.Combobox(
            opts, textvariable=self.color_var, values=list(COLORS), state="readonly", width=13
        ).grid(row=0, column=3, padx=4)
        ttk.Label(opts, text="Размер:").grid(row=0, column=4, padx=4)
        self.size_var = tk.IntVar(value=60)
        ttk.Spinbox(opts, from_=10, to=250, increment=10, textvariable=self.size_var, width=6).grid(
            row=0, column=5, padx=4
        )
        ttk.Label(opts, text="Количество:").grid(row=0, column=6, padx=4)
        self.count_var = tk.IntVar(value=5)
        ttk.Spinbox(opts, from_=1, to=50, textvariable=self.count_var, width=5).grid(
            row=0, column=7, padx=4
        )
        ttk.Button(opts, text="Нарисовать", command=self.draw_random).grid(
            row=0, column=8, padx=8
        )

    def clear(self):
        self.stop_animation()
        self.canvas.delete("all")
        self.ball = None

    def draw_basic(self):
        self.canvas.create_oval(60, 60, 200, 200, fill="skyblue", outline="navy", width=3)
        self.canvas.create_line(260, 80, 480, 200, fill="red", width=4)
        self.canvas.create_rectangle(540, 70, 700, 200, fill="lightgreen", outline="darkgreen", width=3)
        self.canvas.create_text(130, 225, text="Круг")
        self.canvas.create_text(370, 225, text="Линия")
        self.canvas.create_text(620, 225, text="Квадрат")

    def toggle_animation(self):
        if self.animating:
            self.stop_animation()
        else:
            self.start_animation()

    def start_animation(self):
        if self.ball is None or not self.canvas.find_withtag("ball"):
            x = random.randint(60, CANVAS_W - 120)
            y = random.randint(60, CANVAS_H - 120)
            self.ball = self.canvas.create_oval(
                x, y, x + 50, y + 50, fill="tomato", outline="darkred", width=2, tags="ball"
            )
        self.animating = True
        self.anim_btn.config(text="Стоп анимации")
        self.step()

    def stop_animation(self):
        self.animating = False
        self.anim_btn.config(text="Старт анимации")
        if self.after_id is not None:
            self.win.after_cancel(self.after_id)
            self.after_id = None

    def step(self):
        if not self.animating:
            return
        if not self.canvas.find_withtag("ball"):
            self.stop_animation()
            return
        x1, y1, x2, y2 = self.canvas.bbox(self.ball)
        x1 += 1
        y1 += 1
        x2 -= 1
        y2 -= 1
        if x1 + self.dx < 0 or x2 + self.dx > CANVAS_W:
            self.dx = -self.dx
        if y1 + self.dy < 0 or y2 + self.dy > CANVAS_H:
            self.dy = -self.dy
        self.canvas.move(self.ball, self.dx, self.dy)
        self.after_id = self.win.after(16, self.step)

    def pick_color(self):
        value = COLORS[self.color_var.get()]
        return value if value else random_color()

    def read_size(self):
        try:
            size = int(self.size_var.get())
        except (tk.TclError, ValueError):
            size = 60
        return max(10, min(size, 250))

    def read_count(self):
        try:
            count = int(self.count_var.get())
        except (tk.TclError, ValueError):
            count = 1
        return max(1, min(count, 50))

    def draw_random(self):
        size = self.read_size()
        for _ in range(self.read_count()):
            kind = self.shape_var.get()
            if kind == "случайная":
                kind = random.choice(SHAPES[:3])
            color = self.pick_color()
            x = random.randint(10, CANVAS_W - size - 10)
            y = random.randint(10, CANVAS_H - size - 10)
            if kind == "линия":
                if random.random() < 0.5:
                    self.canvas.create_line(x, y, x + size, y + size, fill=color, width=4, tags="shape")
                else:
                    self.canvas.create_line(x, y + size, x + size, y, fill=color, width=4, tags="shape")
            elif kind == "квадрат":
                self.canvas.create_rectangle(
                    x, y, x + size, y + size, fill=color, outline="black", width=2, tags="shape"
                )
            else:
                self.canvas.create_polygon(
                    x + size / 2, y, x, y + size, x + size, y + size,
                    fill=color, outline="black", width=2, tags="shape",
                )

    def scale_item(self, item, factor):
        x1, y1, x2, y2 = self.canvas.bbox(item)
        width = x2 - x1
        height = y2 - y1
        new_size = max(width, height) * factor
        if new_size < 12 or new_size > 400:
            return
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        self.canvas.scale(item, cx, cy, factor, factor)

    def resize_at(self, event, factor):
        self.canvas.focus_set()
        items = self.canvas.find_overlapping(event.x - 1, event.y - 1, event.x + 1, event.y + 1)
        if items:
            self.scale_item(items[-1], factor)

    def on_wheel(self, event):
        factor = 1.1 if event.delta > 0 else 1 / 1.1
        self.resize_at(event, factor)

    def show_coords(self, event):
        self.status.config(text=f"Курсор: x = {event.x}, y = {event.y}")

    def on_key(self, event):
        if not self.canvas.find_withtag("ball"):
            return
        step = 12
        moves = {"Left": (-step, 0), "Right": (step, 0), "Up": (0, -step), "Down": (0, step)}
        if event.keysym in moves:
            dx, dy = moves[event.keysym]
            self.canvas.move(self.ball, dx, dy)
        elif event.keysym == "space":
            self.toggle_animation()

    def show_plots(self):
        win = tk.Toplevel(self.win)
        win.title("Графики математических функций")
        figure = Figure(figsize=(10, 7), dpi=100)
        x = np.linspace(-2 * np.pi, 2 * np.pi, 500)

        ax1 = figure.add_subplot(2, 2, 1)
        ax1.plot(x, np.sin(x), label="sin(x)", color="tab:blue")
        ax1.plot(x, np.cos(x), label="cos(x)", color="tab:red", linestyle="--")
        ax1.set_title("Тригонометрические функции")
        ax1.legend()
        ax1.grid(True)

        ax2 = figure.add_subplot(2, 2, 2)
        xp = np.linspace(-5, 5, 400)
        ax2.plot(xp, xp ** 2, label="x²", color="tab:green")
        ax2.plot(xp, xp ** 3 / 5, label="x³/5", color="tab:purple")
        ax2.set_title("Степенные функции")
        ax2.legend()
        ax2.grid(True)

        ax3 = figure.add_subplot(2, 2, 3)
        xe = np.linspace(0.05, 5, 400)
        ax3.plot(xe, np.exp(xe / 2), label="exp(x/2)", color="tab:orange")
        ax3.plot(xe, np.log(xe), label="ln(x)", color="tab:brown")
        ax3.set_title("Экспонента и логарифм")
        ax3.legend()
        ax3.grid(True)

        ax4 = figure.add_subplot(2, 2, 4)
        xd = np.linspace(-10, 10, 800)
        ax4.plot(xd, np.sinc(xd / np.pi), label="sin(x)/x", color="tab:cyan")
        ax4.plot(xd, np.exp(-xd ** 2 / 10), label="гауссиана", color="tab:gray")
        ax4.set_title("Затухающие функции")
        ax4.legend()
        ax4.grid(True)

        figure.tight_layout()
        canvas = FigureCanvasTkAgg(figure, master=win)
        canvas.draw()
        NavigationToolbar2Tk(canvas, win)
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def close(self):
        self.stop_animation()
        self.win.destroy()


def main():
    root = tk.Tk()
    StartWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()


#qustions
#
# 1 Tkinter — стандартная библиотека Python для создания графического интерфейса
# 2 Основные методы Canvas:
#   create_line рисует линию
#   create_rectangle рисует прямоугольник или квадрат
#   create_oval рисует овал или круг
#   create_polygon рисует многоугольник, например треугольник
#   create_arc рисует дугу или сектор
#   create_text выводит текст
#   create_image выводит изображение
#   move, coords, scale, delete, itemconfig перемещают, меняют, масштабируют, удаляют и перекрашивают объекты
# 3обытия клавиатуры и мыши обрабатываются через bind(событие, функция)
# 4 Matplotlib — библиотека для построения графиков и диаграмм
# 5 Координатная система Tkinter. Начало координат (0, 0) находится в левом верхнем углу холста. Ось X направлена вправо, ось Y направлена вниз
