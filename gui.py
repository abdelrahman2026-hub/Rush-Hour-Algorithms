import threading
import tkinter as tk
from Algorithms import astar, bfs, dfs, genetic, greedy, ucs
from Base.grid import EXIT_ROW, SIZE, TARGET, VEHICLES, apply_move, copy_state, is_solved
from Base.randomizer import random_puzzle

ALGORITHMS = {
    "BFS": bfs.solve, "DFS": dfs.solve_dfs, "IDS": dfs.solve_ids,
    "UCS": ucs.solve, "Greedy": greedy.solve, "A*": astar.solve, "Genetic": genetic.solve,
}
PRESET_PUZZLE = {
    "X": [2, 1, 2, "H"], "A": [0, 0, 2, "H"], "B": [0, 3, 3, "V"], "C": [1, 5, 3, "V"],
    "D": [3, 0, 3, "H"], "E": [4, 2, 2, "V"], "F": [5, 3, 2, "H"], "G": [0, 2, 2, "V"],
}
BG, PANEL, BORDER, ACCENT = "#0f172a", "#1e293b", "#334155", "#3b82f6"
TEXT, MUTED, GREEN, RED, AMBER = "#f8fafc", "#94a3b8", "#22c55e", "#ef4444", "#f59e0b"
CELL, PAD = 68, 12

class RushHourGUI:
    def __init__(self, root):
        self.root = root
        root.title("Rush Hour — AI Solver"); root.configure(bg=BG); root.resizable(False, False)
        self.start, self.algo, self.playing, self.job, self.busy = copy_state(PRESET_PUZZLE), "A*", False, None, False
        self.states, self.solution, self.step = [copy_state(self.start)], [], 0
        self.results, self.result_order, self.algo_btns, self.ctrl_btns = {}, [], {}, []
        wrap = tk.Frame(root, bg=BG, padx=14, pady=12); wrap.pack()
        hdr = tk.Frame(wrap, bg=BG); hdr.pack(fill="x", pady=(0, 8))
        tk.Label(hdr, text="Rush Hour AI Solver", bg=BG, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(side="left")
        self.status = tk.Label(hdr, text="Ready", bg=PANEL, fg=GREEN, font=("Segoe UI", 9, "bold"), padx=10, pady=3); self.status.pack(side="right")
        body = tk.Frame(wrap, bg=BG); body.pack()
        left = tk.Frame(body, bg=PANEL, padx=10, pady=10, highlightbackground=BORDER, highlightthickness=1); left.pack(side="left", padx=(0, 12))
        self.canvas = tk.Canvas(left, width=SIZE * CELL + PAD * 2 + 42, height=SIZE * CELL + PAD * 2, bg=PANEL, highlightthickness=0); self.canvas.pack()
        pb = tk.Frame(left, bg=PANEL, pady=6); pb.pack(fill="x")
        self._btn(pb, "⏮", lambda: self._go(0), width=3).pack(side="left", padx=(0, 4))
        self._btn(pb, "◀", lambda: self._go(self.step - 1), width=3).pack(side="left", padx=(0, 4))
        self.play_btn = self._btn(pb, "▶ Play", self.toggle_play, bg=ACCENT, width=9); self.play_btn.pack(side="left", padx=(0, 4))
        self._btn(pb, "▶", lambda: self._go(self.step + 1), width=3).pack(side="left")
        self.info = tk.Label(left, text="Step 0 / 0  •  Start", bg=BG, fg=MUTED, font=("Segoe UI", 9, "bold"), pady=5); self.info.pack(fill="x")
        right = tk.Frame(body, bg=PANEL, padx=10, pady=10, highlightbackground=BORDER, highlightthickness=1); right.pack(side="left", fill="y")
        self._lbl(right, "PUZZLE")
        prow = tk.Frame(right, bg=PANEL); prow.pack(fill="x", pady=(0, 8))
        for txt, fn in (("Classic", lambda: self._load(PRESET_PUZZLE, "Classic loaded")), ("Random", lambda: self._load(random_puzzle(), "Random ready"))):
            b = self._btn(prow, txt, fn); b.pack(side="left", fill="x", expand=True, padx=2); self.ctrl_btns.append(b)
        self._lbl(right, "ALGORITHM")
        grid = tk.Frame(right, bg=PANEL); grid.pack(fill="x", pady=(0, 8))
        for c in range(4): grid.columnconfigure(c, weight=1, uniform="a")
        for i, name in enumerate(ALGORITHMS):
            b = self._btn(grid, name, lambda n=name: self._select_algo(n), bg=BG, fg=MUTED, pady=5)
            b.grid(row=i // 4, column=i % 4, sticky="ew", padx=2, pady=2); self.algo_btns[name] = b
        arow = tk.Frame(right, bg=PANEL); arow.pack(fill="x", pady=(0, 10))
        for txt, names, clr in (("Solve", lambda: [self.algo], ACCENT), ("Compare All", lambda: list(ALGORITHMS), "#0ea5e9")):
            b = self._btn(arow, txt, lambda ns=names: self._run(ns()), bg=clr)
            b.pack(side="left", fill="x", expand=True, padx=2); self.ctrl_btns.append(b)
        self._lbl(right, "RESULTS (click solved row)")
        tk.Label(right, text=f"{'Algo':<8}{'Moves':<7}{'Nodes/Gens':<13}{'Time'}", bg=BORDER, fg=TEXT, font=("DejaVu Sans Mono", 9, "bold"), anchor="w", padx=6, pady=3).pack(fill="x")
        self.listbox = tk.Listbox(right, width=35, height=9, bg=BG, fg=TEXT, selectbackground=ACCENT, bd=0, highlightthickness=0, font=("DejaVu Sans Mono", 9))
        self.listbox.pack(fill="both", expand=True); self.listbox.bind("<<ListboxSelect>>", self._on_select)
        self._select_algo("A*"); self._draw()

    def _lbl(self, p, t): tk.Label(p, text=t, bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 3))
    def _btn(self, p, t, cmd, bg=BORDER, fg=TEXT, pady=6, **kw):
        return tk.Button(p, text=t, command=cmd, bg=bg, fg=fg, activebackground=ACCENT, activeforeground="#fff", relief="flat", bd=0, cursor="hand2", font=("Segoe UI", 9, "bold"), padx=9, pady=pady, **kw)
    def _set_status(self, t, color=GREEN): self.status.configure(text=t, fg=color)
    def _select_algo(self, name):
        if self.busy: return
        self.algo = name
        for n, b in self.algo_btns.items(): b.configure(bg=ACCENT if n == name else BG, fg="#fff" if n == name else MUTED)
    def _set_busy(self, busy):
        self.busy, st = busy, "disabled" if busy else "normal"
        for b in (*self.ctrl_btns, *self.algo_btns.values()): b.configure(state=st)

    def _draw(self):
        c = self.canvas; c.delete("all")
        for r in range(SIZE):
            for col in range(SIZE):
                x, y = PAD + col * CELL, PAD + r * CELL
                c.create_rectangle(x + 2, y + 2, x + CELL - 2, y + CELL - 2, fill="#172554" if r == EXIT_ROW else BG, outline="#1d4ed8" if r == EXIT_ROW else BORDER)
        c.create_text(PAD + SIZE * CELL + 22, PAD + EXIT_ROW * CELL + CELL / 2, text="EXIT\n➜", fill=GREEN, font=("Segoe UI", 9, "bold"), justify="center")
        for sym, (r, col, ln, ori) in self.states[self.step].items():
            x1, y1 = PAD + col * CELL + 5, PAD + r * CELL + 5
            x2, y2 = x1 + (ln if ori == "H" else 1) * CELL - 10, y1 + (ln if ori == "V" else 1) * CELL - 10
            c.create_rectangle(x1 + 2, y1 + 3, x2 + 2, y2 + 3, fill="#020617", outline="")
            c.create_rectangle(x1, y1, x2, y2, fill=VEHICLES.get(sym, ("", "#64748b"))[1], outline="#fef08a" if sym == TARGET else "#fff", width=2 if sym == TARGET else 1)
            c.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=f"{sym} ➜" if sym == TARGET else sym, fill="#fff", font=("Segoe UI", 14, "bold"))
        mv = "Start" if self.step == 0 else " ".join(map(str, self.solution[self.step - 1]))
        self.info.configure(text=f"Step {self.step} / {len(self.solution)}  •  {mv}")
        if self.solution and is_solved(self.states[self.step]): self._set_status("Solved! 🎉", GREEN)

    def _load(self, state, msg):
        if self.busy: return
        self.stop_play(); self.start = copy_state(state)
        self.states, self.solution, self.step = [copy_state(self.start)], [], 0
        self.results.clear(); self.result_order.clear(); self.listbox.delete(0, "end")
        self._set_status(msg); self._draw()

    def _show_result(self, name, res):
        self.results[name] = res; self._refresh_list()
        if res["solution"] is None:
            self.states, self.solution, self.step = [copy_state(self.start)], [], 0
            self._set_status(f"{name}: No solution", RED)
        else:
            cur, self.solution, self.states = copy_state(self.start), res["solution"], [copy_state(self.start)]
            for m in self.solution: apply_move(cur, m); self.states.append(copy_state(cur))
            self.step = 0; self._set_status(f"{name}: Solved ({res['move_count']} moves)", GREEN)
        self._draw()

    def _refresh_list(self):
        self.listbox.delete(0, "end"); self.result_order = list(self.results)
        for n in self.result_order:
            r = self.results[n]
            mv = str(r["move_count"]) if r["solution"] is not None else "Fail"
            nd = str(r["expanded_nodes"]) if r.get("expanded_nodes") is not None else f"{r.get('generations')}g"
            self.listbox.insert("end", f"{n:<8}{mv:<7}{nd:<13}{r['time_seconds']*1000:.1f}ms")
    def _on_select(self, _e):
        sel = self.listbox.curselection()
        if not self.busy and sel and self.results[self.result_order[sel[0]]]["solution"] is not None:
            n = self.result_order[sel[0]]; self.stop_play(); self._select_algo(n); self._show_result(n, self.results[n])
    def _run(self, names):
        if self.busy: return
        self.stop_play(); self._set_busy(True)
        if len(names) > 1: self.results.clear(); self._refresh_list()
        self._set_status(f"Solving ({len(names)})...", AMBER); snap = copy_state(self.start)
        def worker():
            best = None
            for n in names:
                res = ALGORITHMS[n](copy_state(snap))
                self.root.after(0, lambda k=n, r=res: (self.results.__setitem__(k, r), self._refresh_list()))
                if res["solution"] is not None and (best is None or res["move_count"] < best[1]["move_count"]): best = (n, res)
            self.root.after(0, lambda: (self._set_busy(False), self._show_result(*best) if best else self._set_status(f"{names[0] if len(names)==1 else 'All'}: No solution", RED)))
        threading.Thread(target=worker, daemon=True).start()
    def _go(self, idx): self.stop_play(); self.step = max(0, min(len(self.states) - 1, idx)); self._draw()
    def toggle_play(self):
        if self.playing or not self.solution: return self.stop_play()
        self.step = 0 if self.step >= len(self.states) - 1 else self.step; self.playing = True; self.play_btn.configure(text="⏸ Pause"); self._tick()
    def stop_play(self):
        self.playing = False; self.play_btn.configure(text="▶ Play")
        if self.job: self.root.after_cancel(self.job); self.job = None
    def _tick(self):
        if self.playing and self.step < len(self.states) - 1: self.step += 1; self._draw(); self.job = self.root.after(350, self._tick)
        else: self.stop_play()
def run_gui(): root = tk.Tk(); RushHourGUI(root); root.mainloop()
if __name__ == "__main__": run_gui()
#Helllllllllllllllllllllllllp