import tkinter as tk
from tkinter import ttk, messagebox, simpledialog


class BezierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Krzywe Béziera")
        self.root.geometry("1000x650")

        self.points = []
        self.selected_point = None
        self.point_radius = 6

        self.setup_ui()


    # UI
    def setup_ui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(main_frame, bg="white", relief=tk.SUNKEN, bd=2)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        control_frame = ttk.Frame(main_frame, width=320)
        control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)
        control_frame.pack_propagate(False)

        ttk.Label(control_frame, text="Sterowanie", font=("Arial", 12, "bold")).pack(pady=5)

        ttk.Button(control_frame, text="Dodaj punkt ręcznie", command=self.add_point_dialog).pack(fill=tk.X, pady=5)
        ttk.Button(control_frame, text="Reset", command=self.reset).pack(fill=tk.X, pady=5)

        self.points_frame = ttk.LabelFrame(control_frame, text="Punkty kontrolne")
        self.points_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.canvas.bind("<Button-1>", self.add_or_select_point)
        self.canvas.bind("<B1-Motion>", self.drag_point)
        self.canvas.bind("<ButtonRelease-1>", self.release_point)



    #MOUSE
    def add_or_select_point(self, event):
        for i, (x, y) in enumerate(self.points):
            if (event.x - x) ** 2 + (event.y - y) ** 2 <= self.point_radius ** 2:
                self.selected_point = i
                return

        self.points.append([event.x, event.y])
        self.update_point_entries()
        self.redraw()


    def drag_point(self, event):
        if self.selected_point is not None:
            self.points[self.selected_point] = [event.x, event.y]
            self.update_point_entries()
            self.redraw()


    def release_point(self, event):
        self.selected_point = None


    # DRAW
    def redraw(self):
        self.canvas.delete("all")

        for i, (x, y) in enumerate(self.points):
            self.canvas.create_oval(
                x - self.point_radius, y - self.point_radius,
                x + self.point_radius, y + self.point_radius,
                fill="red"
            )
            if i > 0:
                px, py = self.points[i - 1]
                self.canvas.create_line(px, py, x, y, dash=(2, 2))

        if len(self.points) >= 2:
            self.draw_bezier()


    def draw_bezier(self):
        curve = []
        steps = 300
        n = len(self.points) - 1

        for step in range(steps + 1):
            t = step / steps
            x = 0
            y = 0
            for i, (px, py) in enumerate(self.points):
                b = self.bernstein(n, i, t)
                x += b * px
                y += b * py
            curve.append((x, y))

        for i in range(len(curve) - 1):
            self.canvas.create_line(
                curve[i][0], curve[i][1],
                curve[i + 1][0], curve[i + 1][1],
                fill="blue", width=2
            )

    # ALGORITHMS
    def bernstein(self, n, i, t):
        return self.binomial(n, i) * (t ** i) * ((1 - t) ** (n - i))

    def binomial(self, n, k):
        return self.factorial(n) // (self.factorial(k) * self.factorial(n - k))

    def factorial(self, n):
        result = 1
        for i in range(1, n + 1):
            result *= i
        return result

    #POINT UI
    def update_point_entries(self):
        for widget in self.points_frame.winfo_children():
            widget.destroy()

        for i, (x, y) in enumerate(self.points):
            frame = ttk.Frame(self.points_frame)
            frame.pack(fill=tk.X, pady=2)

            ttk.Label(frame, text=f"P{i}").pack(side=tk.LEFT, padx=5)

            x_var = tk.StringVar(value=str(int(x)))
            y_var = tk.StringVar(value=str(int(y)))

            x_entry = ttk.Entry(frame, textvariable=x_var, width=7)
            y_entry = ttk.Entry(frame, textvariable=y_var, width=7)

            x_entry.pack(side=tk.LEFT)
            y_entry.pack(side=tk.LEFT, padx=5)

            def make_callback(index, xv, yv):
                def callback(*_):
                    try:
                        self.points[index][0] = float(xv.get())
                        self.points[index][1] = float(yv.get())
                        self.redraw()
                    except ValueError:
                        pass
                return callback

            cb = make_callback(i, x_var, y_var)
            x_var.trace_add("write", cb)
            y_var.trace_add("write", cb)


    # MANUAL ADD
    def add_point_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Dodaj punkt")
        dialog.geometry("250x150")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Współrzędna X:").pack(pady=(10, 0))
        x_var = tk.StringVar()
        x_entry = ttk.Entry(dialog, textvariable=x_var)
        x_entry.pack()

        ttk.Label(dialog, text="Współrzędna Y:").pack(pady=(10, 0))
        y_var = tk.StringVar()
        y_entry = ttk.Entry(dialog, textvariable=y_var)
        y_entry.pack()

        x_entry.focus()

        def on_ok():
            try:
                x = float(x_var.get())
                y = float(y_var.get())
                self.points.append([x, y])
                self.update_point_entries()
                self.redraw()
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Błąd", "Podaj poprawne wartości liczbowe")

        def on_cancel():
            dialog.destroy()

        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="OK", command=on_ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Anuluj", command=on_cancel).pack(side=tk.LEFT, padx=5)


    # UTILS
    def reset(self):
        self.points.clear()
        self.selected_point = None
        self.update_point_entries()
        self.canvas.delete("all")


if __name__ == "__main__":
    root = tk.Tk()
    app = BezierApp(root)
    root.mainloop()
