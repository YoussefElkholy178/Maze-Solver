import tkinter as tk
from tkinter import ttk, messagebox
from time import perf_counter

from maze import Maze
from algorithms import solve


class MazeApp:
    CELL = 25
    ROWS = 21
    COLS = 31

    COLORS = {
        "empty": "#ffffff",
        "wall": "#263238",
        "start": "#2eaf62",
        "goal": "#e74c3c",
        "explored": "#8ecae6",
        "path": "#ffd166",
        "grid": "#d8dee4",
    }

    def __init__(self, root):
        self.root = root
        self.root.title("AI Maze Solver | Intelligent Search Agent")
        self.root.resizable(False, False)

        self.maze = Maze(self.ROWS, self.COLS)
        self.mode = tk.StringVar(value="wall")
        self.algorithm = tk.StringVar(value="A*")
        self.is_animating = False
        self.animation_job = None
        self.last_result = None

        self._build_ui()
        self.draw_maze()

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=12)
        outer.grid(row=0, column=0)

        title = ttk.Label(
            outer, text="AI MAZE SOLVER",
            font=("Segoe UI", 18, "bold")
        )
        title.grid(row=0, column=0, columnspan=2, pady=(0, 3))

        subtitle = ttk.Label(
            outer,
            text="Intelligent Agent • BFS • A* • IDA* • Hill Climbing",
            font=("Segoe UI", 9)
        )
        subtitle.grid(row=1, column=0, columnspan=2, pady=(0, 10))

        self.canvas = tk.Canvas(
            outer,
            width=self.COLS * self.CELL,
            height=self.ROWS * self.CELL,
            bg="white",
            highlightthickness=1,
            highlightbackground="#9aa4ad"
        )
        self.canvas.grid(row=2, column=0, rowspan=10, padx=(0, 14))
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)

        panel = ttk.Frame(outer, width=260)
        panel.grid(row=2, column=1, sticky="n")
        panel.grid_propagate(False)

        ttk.Label(panel, text="1) Maze controls", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))

        ttk.Label(panel, text="Editing mode:").pack(anchor="w")
        for value, label in [
            ("wall", "Draw / erase walls"),
            ("start", "Set start position"),
            ("goal", "Set goal position"),
        ]:
            ttk.Radiobutton(panel, text=label, variable=self.mode, value=value).pack(anchor="w")

        ttk.Button(panel, text="Generate Random Maze", command=self.generate_random).pack(fill="x", pady=(8, 4))
        ttk.Button(panel, text="Clear Maze", command=self.clear_maze).pack(fill="x", pady=3)

        ttk.Separator(panel).pack(fill="x", pady=10)

        ttk.Label(panel, text="2) Search algorithm", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        self.algorithm_box = ttk.Combobox(
            panel, textvariable=self.algorithm, state="readonly",
            values=["BFS", "A*", "IDA*", "Hill Climbing"]
        )
        self.algorithm_box.pack(fill="x")

        self.solve_button = ttk.Button(panel, text="Solve Maze", command=self.run_solver)
        self.solve_button.pack(fill="x", pady=(8, 4))
        self.compare_button = ttk.Button(panel, text="Compare All Algorithms", command=self.compare_all)
        self.compare_button.pack(fill="x", pady=4)
        self.reset_button = ttk.Button(panel, text="Reset visualization", command=self.reset_visualization)
        self.reset_button.pack(fill="x", pady=3)

        ttk.Separator(panel).pack(fill="x", pady=10)

        ttk.Label(panel, text="3) Performance results", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        self.status_var = tk.StringVar(value="Ready. Select an algorithm and solve.")
        ttk.Label(panel, textvariable=self.status_var, wraplength=245).pack(anchor="w", pady=(0, 8))

        self.path_var = tk.StringVar(value="Path cost: -")
        self.nodes_var = tk.StringVar(value="Expanded nodes: -")
        self.time_var = tk.StringVar(value="Execution time: -")
        self.steps_var = tk.StringVar(value="Path length: -")

        for var in [self.path_var, self.nodes_var, self.time_var, self.steps_var]:
            ttk.Label(panel, textvariable=var).pack(anchor="w", pady=2)

        ttk.Separator(panel).pack(fill="x", pady=10)
        ttk.Label(panel, text="Legend", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        legend = [
            ("Start", self.COLORS["start"]),
            ("Goal", self.COLORS["goal"]),
            ("Wall", self.COLORS["wall"]),
            ("Explored", self.COLORS["explored"]),
            ("Solution path", self.COLORS["path"]),
        ]
        for label, color in legend:
            row = ttk.Frame(panel)
            row.pack(anchor="w", pady=2)
            swatch = tk.Canvas(row, width=15, height=15, highlightthickness=0)
            swatch.create_rectangle(1, 1, 14, 14, fill=color, outline=color)
            swatch.pack(side="left", padx=(0, 6))
            ttk.Label(row, text=label).pack(side="left")

        hint = (
            "Manual editing: choose a mode, then click cells. "
            "In wall mode, drag to draw walls. Start and Goal cannot overlap."
        )
        ttk.Label(panel, text=hint, wraplength=245, foreground="#555").pack(anchor="w", pady=(12, 0))

    def draw_maze(self):
        self.canvas.delete("all")
        for r in range(self.ROWS):
            for c in range(self.COLS):
                pos = (r, c)
                color = self.COLORS["wall"] if pos in self.maze.walls else self.COLORS["empty"]
                if pos == self.maze.start:
                    color = self.COLORS["start"]
                elif pos == self.maze.goal:
                    color = self.COLORS["goal"]

                x1, y1 = c * self.CELL, r * self.CELL
                x2, y2 = x1 + self.CELL, y1 + self.CELL
                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color,
                    outline=self.COLORS["grid"], width=1,
                    tags=(f"cell_{r}_{c}",)
                )

    def on_canvas_click(self, event):
        if self.is_animating:
            return
        c = event.x // self.CELL
        r = event.y // self.CELL
        if not (0 <= r < self.ROWS and 0 <= c < self.COLS):
            return
        self.edit_cell((r, c))

    def on_canvas_drag(self, event):
        if self.is_animating or self.mode.get() != "wall":
            return
        c = event.x // self.CELL
        r = event.y // self.CELL
        if 0 <= r < self.ROWS and 0 <= c < self.COLS:
            self.edit_cell((r, c), dragging=True)

    def edit_cell(self, pos, dragging=False):
        mode = self.mode.get()
        if mode == "wall":
            if pos in (self.maze.start, self.maze.goal):
                return
            if dragging:
                self.maze.walls.add(pos)
            elif pos in self.maze.walls:
                self.maze.walls.remove(pos)
            else:
                self.maze.walls.add(pos)
        elif mode == "start":
            if pos == self.maze.goal or pos in self.maze.walls:
                return
            self.maze.start = pos
        elif mode == "goal":
            if pos == self.maze.start or pos in self.maze.walls:
                return
            self.maze.goal = pos

        self.reset_results_only()
        self.draw_maze()

    def generate_random(self):
        if self.is_animating:
            self.stop_animation()
        self.maze.generate_random(density=0.27)
        self.reset_results_only()
        self.draw_maze()
        self.status_var.set("Random maze generated. You can edit it manually.")

    def clear_maze(self):
        if self.is_animating:
            self.stop_animation()
        self.maze.clear()
        self.reset_results_only()
        self.draw_maze()
        self.status_var.set("Empty maze created. Draw walls or generate a random maze.")

    def reset_results_only(self):
        self.last_result = None
        self.path_var.set("Path cost: -")
        self.nodes_var.set("Expanded nodes: -")
        self.time_var.set("Execution time: -")
        self.steps_var.set("Path length: -")

    def reset_visualization(self):
        if self.is_animating:
            self.stop_animation()
        self.reset_results_only()
        self.draw_maze()
        self.status_var.set("Visualization reset.")

    def run_solver(self):
        if self.is_animating:
            return

        algorithm = self.algorithm.get()
        self.status_var.set(f"Running {algorithm}...")
        self.root.update_idletasks()

        start_time = perf_counter()
        result = solve(
            algorithm,
            self.maze.rows,
            self.maze.cols,
            self.maze.walls,
            self.maze.start,
            self.maze.goal
        )
        elapsed = (perf_counter() - start_time) * 1000
        result["execution_time_ms"] = elapsed
        self.last_result = result

        self.nodes_var.set(f"Expanded nodes: {result['expanded_nodes']}")
        self.time_var.set(f"Execution time: {elapsed:.3f} ms")

        if result["path"] is None:
            self.path_var.set("Path cost: No solution")
            self.steps_var.set("Path length: -")
            self.status_var.set(result.get("message", "No solution found."))
            self.draw_maze()
            return

        self.path_var.set(f"Path cost: {len(result['path']) - 1}")
        self.steps_var.set(f"Path length: {len(result['path'])} cells")
        self.status_var.set(f"{algorithm} found a solution. Showing search animation...")
        self.animate_result(result["explored"], result["path"])


    def compare_all(self):
        """Run all four algorithms on an identical snapshot of the current maze."""
        if self.is_animating:
            messagebox.showinfo("Please wait", "Wait until the current animation finishes.")
            return

        algorithms = ["BFS", "A*", "IDA*", "Hill Climbing"]
        # Use one immutable snapshot so every algorithm receives the same maze.
        rows, cols = self.maze.rows, self.maze.cols
        walls = set(self.maze.walls)
        start, goal = self.maze.start, self.maze.goal

        self.status_var.set("Comparing all four algorithms...")
        self.root.update_idletasks()

        results = {}
        for name in algorithms:
            t0 = perf_counter()
            result = solve(name, rows, cols, walls, start, goal)
            elapsed = (perf_counter() - t0) * 1000
            result["execution_time_ms"] = elapsed
            result["algorithm"] = name
            result["path_cost"] = len(result["path"]) - 1 if result["path"] else None
            results[name] = result

        self.comparison_results = results
        self.status_var.set("Comparison completed. Open the results window to inspect the results.")
        self.show_comparison_window()

    def show_comparison_window(self):
        results = self.comparison_results
        win = tk.Toplevel(self.root)
        win.title("AI Maze Solver | Algorithm Comparison")
        win.geometry("900x650")
        win.minsize(820, 580)

        container = ttk.Frame(win, padding=14)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container, text="ALGORITHM COMPARISON",
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w")
        ttk.Label(
            container,
            text="All algorithms were tested on the same maze, start cell, and goal cell.",
            foreground="#555"
        ).pack(anchor="w", pady=(2, 12))

        columns = ("algorithm", "status", "cost", "expanded", "time")
        table = ttk.Treeview(container, columns=columns, show="headings", height=5)
        headings = {
            "algorithm": ("Algorithm", 170),
            "status": ("Result", 120),
            "cost": ("Path Cost", 110),
            "expanded": ("Expanded Nodes", 150),
            "time": ("Execution Time (ms)", 170),
        }
        for col, (label, width) in headings.items():
            table.heading(col, text=label)
            table.column(col, width=width, anchor="center")
        table.pack(fill="x", pady=(0, 12))

        for name in ("BFS", "A*", "IDA*", "Hill Climbing"):
            result = results[name]
            success = result["path"] is not None
            table.insert(
                "", "end", iid=name,
                values=(
                    name,
                    "Solution found" if success else "No solution",
                    result["path_cost"] if success else "—",
                    result["expanded_nodes"],
                    f'{result["execution_time_ms"]:.4f}'
                )
            )

        # Draw two compact, directly comparable bar charts without extra packages.
        chart_frame = ttk.Frame(container)
        chart_frame.pack(fill="both", expand=True)
        expanded_canvas = tk.Canvas(
            chart_frame, height=220, bg="white",
            highlightthickness=1, highlightbackground="#d0d7de"
        )
        expanded_canvas.pack(fill="x", pady=(0, 8))
        time_canvas = tk.Canvas(
            chart_frame, height=220, bg="white",
            highlightthickness=1, highlightbackground="#d0d7de"
        )
        time_canvas.pack(fill="x")

        self.draw_comparison_chart(
            expanded_canvas, results, "Expanded Nodes",
            lambda r: float(r["expanded_nodes"])
        )
        self.draw_comparison_chart(
            time_canvas, results, "Execution Time (ms)",
            lambda r: float(r["execution_time_ms"])
        )

        bottom = ttk.Frame(container)
        bottom.pack(fill="x", pady=(10, 0))
        ttk.Label(
            bottom,
            text="Select an algorithm in the table, then display its path on the main maze.",
            foreground="#555"
        ).pack(side="left")

        def show_selected_path():
            selection = table.selection()
            if not selection:
                messagebox.showwarning("Select an algorithm", "Choose one row from the comparison table.")
                return
            name = selection[0]
            result = results[name]
            if result["path"] is None:
                messagebox.showinfo("No path", f"{name} did not find a solution on this maze.")
                return
            if self.is_animating:
                messagebox.showinfo("Please wait", "Wait until the current animation finishes.")
                return
            self.algorithm.set(name)
            self.last_result = result
            self.path_var.set(f'Path cost: {result["path_cost"]}')
            self.nodes_var.set(f'Expanded nodes: {result["expanded_nodes"]}')
            self.time_var.set(f'Execution time: {result["execution_time_ms"]:.4f} ms')
            self.steps_var.set(f'Path length: {len(result["path"])} cells')
            self.status_var.set(f"Showing {name} path from the comparison.")
            self.animate_result(result["explored"], result["path"])
            win.lift()

        ttk.Button(
            bottom, text="Show selected path on maze",
            command=show_selected_path
        ).pack(side="right")

        note = (
            "Note: Execution time is measured for the search only, not the animation. "
            "IDA* may count repeated expansions across iterations. Hill Climbing can get stuck."
        )
        ttk.Label(container, text=note, wraplength=850, foreground="#666").pack(anchor="w", pady=(8, 0))

    @staticmethod
    def draw_comparison_chart(canvas, results, title, value_getter):
        canvas.delete("all")
        width = max(canvas.winfo_width(), 780)
        height = int(canvas["height"])
        canvas.create_text(18, 14, anchor="nw", text=title, font=("Segoe UI", 11, "bold"))

        names = ["BFS", "A*", "IDA*", "Hill Climbing"]
        values = [value_getter(results[name]) for name in names]
        maximum = max(values) if values else 0
        if maximum <= 0:
            maximum = 1

        left, right = 150, width - 30
        bar_width = right - left
        row_y = [55, 95, 135, 175]
        for name, value, y in zip(names, values, row_y):
            canvas.create_text(18, y + 9, anchor="w", text=name, font=("Segoe UI", 9))
            canvas.create_rectangle(left, y, right, y + 20, fill="#edf1f5", outline="")
            actual_width = max(2, bar_width * value / maximum) if value > 0 else 0
            canvas.create_rectangle(left, y, left + actual_width, y + 20, fill="#3b82a0", outline="")
            label = f"{value:.4f}" if "Time" in title else f"{int(value)}"
            canvas.create_text(min(left + actual_width + 8, right - 2), y + 10,
                               anchor="w", text=label, font=("Segoe UI", 9))

    def animate_result(self, explored, path):
        self.is_animating = True
        self.solve_button.state(["disabled"])
        self.animation_data = [p for p in explored if p not in (self.maze.start, self.maze.goal)]
        self.animation_index = 0
        self.solution_path = [p for p in path if p not in (self.maze.start, self.maze.goal)]
        self.path_index = 0
        self.draw_maze()
        self._animate_explored()

    def _animate_explored(self):
        batch = 12
        end = min(self.animation_index + batch, len(self.animation_data))
        for i in range(self.animation_index, end):
            r, c = self.animation_data[i]
            self.paint_cell(r, c, self.COLORS["explored"])
        self.animation_index = end

        if self.animation_index < len(self.animation_data):
            self.animation_job = self.root.after(8, self._animate_explored)
        else:
            self._animate_path()

    def _animate_path(self):
        batch = 4
        end = min(self.path_index + batch, len(self.solution_path))
        for i in range(self.path_index, end):
            r, c = self.solution_path[i]
            self.paint_cell(r, c, self.COLORS["path"])
        self.path_index = end

        if self.path_index < len(self.solution_path):
            self.animation_job = self.root.after(20, self._animate_path)
        else:
            self.is_animating = False
            self.solve_button.state(["!disabled"])
            self.status_var.set("Done! The yellow cells show the solution path.")

    def paint_cell(self, r, c, color):
        x1, y1 = c * self.CELL, r * self.CELL
        x2, y2 = x1 + self.CELL, y1 + self.CELL
        self.canvas.create_rectangle(
            x1, y1, x2, y2, fill=color,
            outline=self.COLORS["grid"], width=1
        )

    def stop_animation(self):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None
        self.is_animating = False
        self.solve_button.state(["!disabled"])


if __name__ == "__main__":
    root = tk.Tk()
    app = MazeApp(root)
    root.mainloop()
