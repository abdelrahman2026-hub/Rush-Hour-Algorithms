import tkinter as tk
from Algorithms import astar, bfs, dfs, greedy, ucs, genetic
from Base.grid import EXIT_ROW, SIZE, TARGET, VEHICLES, apply_move, copy_state
from Base.randomizer import random_puzzle

ALGORITHMS = {
    "BFS": bfs.solve,
    "DFS": dfs.solve_dfs,
    "IDS": dfs.solve_ids,
    "UCS": ucs.solve,
    "Greedy": greedy.solve,
    "A*": astar.solve,
    "Genetic": genetic.solve,
}

PRESET = {
    "X": [2, 1, 2, "H"], "A": [0, 0, 2, "H"], "B": [0, 3, 3, "V"], "C": [1, 5, 3, "V"],
    "D": [3, 0, 3, "H"], "E": [4, 2, 2, "V"], "F": [5, 3, 2, "H"], "G": [0, 2, 2, "V"],
}

start = copy_state(PRESET)
states = [copy_state(start)]
step = 0
CELL = 65


def nodes_text(res):
    if res.get("expanded_nodes") is not None:
        return str(res["expanded_nodes"])
    if res.get("generations") is not None:
        return f"{res['generations']} gens ({res.get('fitness_evaluations')})"
    return "-"


def draw():
    canvas.delete("all")
    for r in range(SIZE):
        for c in range(SIZE):
            canvas.create_rectangle(c*CELL, r*CELL, (c+1)*CELL, (r+1)*CELL,
                                    fill="#172554" if r == EXIT_ROW else "#1e293b", outline="#334155")
    for sym, (r, c, length, orient) in states[step].items():
        _, color = VEHICLES.get(sym, (sym, "#64748b"))
        x2 = (c + (length if orient == "H" else 1)) * CELL - 4
        y2 = (r + (length if orient == "V" else 1)) * CELL - 4
        canvas.create_rectangle(c*CELL+4, r*CELL+4, x2, y2, fill=color,
                                outline="yellow" if sym == TARGET else "white")
        canvas.create_text((c*CELL+4+x2)/2, (r*CELL+4+y2)/2, text=sym, fill="white", font=("Arial", 12, "bold"))
    step_lbl.config(text=f"Step {step} / {len(states)-1}")


def move_step(delta):
    global step
    step = max(0, min(len(states) - 1, step + delta))
    draw()


def load(puzzle):
    global start, states, step
    start, states, step = copy_state(puzzle), [copy_state(puzzle)], 0
    out.delete("1.0", "end")
    draw()


def run_algo(name):
    global states, step
    res = ALGORITHMS[name](copy_state(start))
    ok = res["solution"] is not None
    line = f"{name}: {'Solved' if ok else 'Failed'} | moves={res['move_count'] if ok else '-'} | nodes={nodes_text(res)} | {res['time_seconds']*1000:.2f} ms\n"
    out.insert("end", line)
    if ok:
        cur = copy_state(start)
        states = [copy_state(cur)]
        for m in res["solution"]:
            apply_move(cur, m)
            states.append(copy_state(cur))
        step = 0
        draw()


def compare_all():
    out.delete("1.0", "end")
    for name in ALGORITHMS:
        run_algo(name)


root = tk.Tk()
root.title("Rush Hour")

canvas = tk.Canvas(root, width=SIZE*CELL, height=SIZE*CELL, bg="#1e293b")
canvas.pack(side="left", padx=8, pady=8)

panel = tk.Frame(root)
panel.pack(side="left", fill="y", padx=8, pady=8)

tk.Button(panel, text="Classic", command=lambda: load(PRESET)).pack(fill="x")
tk.Button(panel, text="Random", command=lambda: load(random_puzzle())).pack(fill="x")

algo_var = tk.StringVar(value="A*")
tk.OptionMenu(panel, algo_var, *ALGORITHMS).pack(fill="x", pady=4)
tk.Button(panel, text="Solve", command=lambda: run_algo(algo_var.get())).pack(fill="x")
tk.Button(panel, text="Compare All", command=compare_all).pack(fill="x")

nav = tk.Frame(panel)
nav.pack(pady=6)
tk.Button(nav, text="< Prev", command=lambda: move_step(-1)).pack(side="left")
tk.Button(nav, text="Next >", command=lambda: move_step(1)).pack(side="left")

step_lbl = tk.Label(panel, text="Step 0 / 0")
step_lbl.pack()

out = tk.Text(panel, width=48, height=12)
out.pack(pady=6)

draw()
root.mainloop()
#11111111111111111111111111111111111