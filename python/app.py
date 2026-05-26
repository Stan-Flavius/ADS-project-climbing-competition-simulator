import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simulation import CompetitionSimulator
import visualizer as viz

BG      = "#0d1117"
PANEL   = "#161b22"
ACCENT  = "#238636"
ACCENT2 = "#1f6feb"
RED_ACC = "#da3633"
TEXT    = "#c9d1d9"
SUBTEXT = "#8b949e"
GOLD    = "#fbbf24"
BORDER  = "#30363d"
FONT_H  = ("Segoe UI", 11, "bold")
FONT_B  = ("Segoe UI", 10)
FONT_S  = ("Segoe UI", 9)

NUM_PROBLEMS = 4


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Rock Climbing Competition Simulator")
        self.configure(bg=BG)
        self.geometry("1400x860")
        self.minsize(1100, 700)

        self.sim = CompetitionSimulator(num_problems=NUM_PROBLEMS)

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._refresh_all()

    def _build_ui(self):
        self._build_header()

        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        left = tk.Frame(content, bg=BG, width=340)
        left.pack(side="left", fill="y", padx=(0, 8))
        left.pack_propagate(False)

        self._build_register_panel(left)
        self._build_queue_panel(left)
        self._build_score_panel(left)
        self._build_merge_panel(left)
        self._build_leaderboard(left)

        right = tk.Frame(content, bg=PANEL, bd=0, relief="flat")
        right.pack(side="left", fill="both", expand=True)
        self._build_viz_area(right)

        self._build_log()

    def _build_header(self):
        header = tk.Frame(self, bg=PANEL, pady=12)
        header.pack(fill="x", padx=10, pady=(10, 8))

        tk.Label(header, text="Rock Climbing Competition Simulator",
                 font=("Segoe UI", 17, "bold"), bg=PANEL, fg=GOLD).pack(side="left", padx=20)

        tk.Label(header, text="BST  |  Red-Black Tree  |  Binomial Heap",
                 font=("Segoe UI", 10), bg=PANEL, fg=SUBTEXT).pack(side="left", padx=10)

        self._leader_var = tk.StringVar(value="Leader: -")
        tk.Label(header, textvariable=self._leader_var,
                 font=("Segoe UI", 11, "bold"), bg=PANEL, fg="#3fb950").pack(side="right", padx=20)

    def _build_register_panel(self, parent):
        frame = self._card(parent, "Register Climber  (BST Insert)")

        self._reg_name = self._labeled_entry(frame, "Name")
        self._reg_cat  = self._labeled_combo(frame, "Category",
                                              ["Elite", "U20", "Junior", "Masters", "Open"])
        self._reg_team = self._labeled_entry(frame, "Team")

        self._button(frame, "Register", self._do_register, ACCENT).pack(fill="x", pady=(6, 0))

    def _build_queue_panel(self, parent):
        frame = self._card(parent, "Queue for Problem  (Heap Insert)")

        self._q_cid  = self._labeled_entry(frame, "Competitor ID")
        self._q_prob = self._labeled_combo(frame, "Problem",
                                            [f"Problem {i+1}" for i in range(NUM_PROBLEMS)])

        row = tk.Frame(frame, bg=PANEL)
        row.pack(fill="x", pady=(4, 0))
        self._button(row, "Queue", self._do_queue, ACCENT2).pack(side="left", fill="x", expand=True, padx=(0, 4))
        self._button(row, "Next", self._do_next, "#9333ea").pack(side="left", fill="x", expand=True)

    def _build_score_panel(self, parent):
        frame = self._card(parent, "Record Score  (RBT Update)")

        self._score_cid = self._labeled_entry(frame, "Competitor ID")

        row = tk.Frame(frame, bg=PANEL)
        row.pack(fill="x", pady=(4, 0))
        self._button(row, "TOP +25",    self._do_top,     ACCENT).pack(side="left", fill="x", expand=True, padx=(0, 3))
        self._button(row, "ZONE +10",   self._do_zone,    ACCENT2).pack(side="left", fill="x", expand=True, padx=(0, 3))
        self._button(row, "Attempt -1", self._do_attempt, RED_ACC).pack(side="left", fill="x", expand=True)

    def _build_merge_panel(self, parent):
        frame = self._card(parent, "Merge Queues  (Heap Union)")

        self._merge_a = self._labeled_combo(frame, "Queue A",
                                             [f"Problem {i+1}" for i in range(NUM_PROBLEMS)])
        self._merge_b = self._labeled_combo(frame, "Queue B",
                                             [f"Problem {i+1}" for i in range(NUM_PROBLEMS)])
        self._merge_b.set("Problem 2")

        self._button(frame, "Merge B into A", self._do_merge, GOLD).pack(fill="x", pady=(6, 0))

    def _build_leaderboard(self, parent):
        outer = tk.Frame(parent, bg=BORDER, bd=1)
        outer.pack(fill="both", expand=True, pady=5)
        inner = tk.Frame(outer, bg=PANEL, padx=12, pady=8)
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        tk.Label(inner, text="Live Leaderboard  (RBT Inorder)",
                 font=FONT_H, bg=PANEL, fg=GOLD).pack(anchor="w", pady=(0, 6))

        cols = ("rank", "name", "score", "cat")
        self._lb_tree = ttk.Treeview(inner, columns=cols, show="headings")
        self._lb_tree.heading("rank",  text="#")
        self._lb_tree.heading("name",  text="Athlete")
        self._lb_tree.heading("score", text="Score")
        self._lb_tree.heading("cat",   text="Category")
        self._lb_tree.column("rank",  width=30, anchor="center")
        self._lb_tree.column("name",  width=110)
        self._lb_tree.column("score", width=60, anchor="center")
        self._lb_tree.column("cat",   width=80)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=PANEL, foreground=TEXT,
                        fieldbackground=PANEL, rowheight=22, font=FONT_S)
        style.configure("Treeview.Heading", background=BG, foreground=GOLD, font=FONT_S)
        style.map("Treeview", background=[("selected", "#1f6feb")])

        sb = ttk.Scrollbar(inner, orient="vertical", command=self._lb_tree.yview)
        self._lb_tree.configure(yscrollcommand=sb.set)
        self._lb_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _build_viz_area(self, parent):
        notebook = ttk.Notebook(parent)
        notebook.pack(fill="both", expand=True, padx=8, pady=8)

        style = ttk.Style()
        style.configure("TNotebook", background=BG)
        style.configure("TNotebook.Tab", background=PANEL, foreground=TEXT,
                        font=FONT_B, padding=[10, 4])
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT2)],
                  foreground=[("selected", "white")])

        bst_frame = tk.Frame(notebook, bg=BG)
        notebook.add(bst_frame, text="BST Registry")
        self._bst_canvas_frame = bst_frame

        rbt_frame = tk.Frame(notebook, bg=BG)
        notebook.add(rbt_frame, text="RBT Leaderboard")
        self._rbt_canvas_frame = rbt_frame

        self._heap_canvas_frames = {}
        for i in range(NUM_PROBLEMS):
            hf = tk.Frame(notebook, bg=BG)
            notebook.add(hf, text=f"Heap P{i+1}")
            self._heap_canvas_frames[i] = hf

        self._notebook = notebook
        self._canvases = {}

    def _build_log(self):
        log_frame = tk.Frame(self, bg=PANEL, height=110)
        log_frame.pack(fill="x", padx=10, pady=(0, 10))
        log_frame.pack_propagate(False)

        tk.Label(log_frame, text="Event Log", font=FONT_H,
                 bg=PANEL, fg=GOLD).pack(anchor="w", padx=10, pady=(4, 0))

        self._log_text = tk.Text(log_frame, bg=PANEL, fg=TEXT,
                                 font=("Consolas", 9), state="disabled",
                                 wrap="word", height=4, bd=0, insertbackground=TEXT)
        sb = ttk.Scrollbar(log_frame, orient="vertical", command=self._log_text.yview)
        self._log_text.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._log_text.pack(fill="both", expand=True, padx=10, pady=(0, 6))

    def _do_register(self):
        name = self._reg_name.get().strip()
        cat  = self._reg_cat.get().strip()
        team = self._reg_team.get().strip()
        if not name:
            messagebox.showwarning("Input Error", "Please enter a competitor name.")
            return
        if not team:
            team = "Independent"
        cid = self.sim.add_competitor(name, cat or "Open", team)
        self._reg_name.delete(0, "end")
        self._reg_team.delete(0, "end")
        self._refresh_all()

    def _do_queue(self):
        try:
            cid = int(self._q_cid.get())
        except ValueError:
            messagebox.showwarning("Input Error", "Enter a valid Competitor ID.")
            return
        prob_id = int(self._q_prob.get().split()[-1]) - 1
        self.sim.queue_for_problem(cid, prob_id)
        self._refresh_all()

    def _do_next(self):
        prob_id = int(self._q_prob.get().split()[-1]) - 1
        comp = self.sim.next_climber(prob_id)
        if comp:
            messagebox.showinfo("Next Climber",
                                f"Now climbing Problem {prob_id + 1}:\n\n"
                                f"#{comp.cid}  {comp.name}\n"
                                f"Category: {comp.category}  |  Team: {comp.team}\n"
                                f"Current Score: {comp.score} pts")
        else:
            messagebox.showinfo("Queue Empty", f"No climbers queued for Problem {prob_id + 1}.")
        self._refresh_all()

    def _do_top(self):
        cid = self._get_score_cid()
        if cid is None:
            return
        self.sim.record_top(cid)
        self._refresh_all()

    def _do_zone(self):
        cid = self._get_score_cid()
        if cid is None:
            return
        self.sim.record_zone(cid)
        self._refresh_all()

    def _do_attempt(self):
        cid = self._get_score_cid()
        if cid is None:
            return
        self.sim.record_attempt(cid)
        self._refresh_all()

    def _get_score_cid(self):
        try:
            return int(self._score_cid.get())
        except ValueError:
            messagebox.showwarning("Input Error", "Enter a valid Competitor ID.")
            return None

    def _do_merge(self):
        a_id = int(self._merge_a.get().split()[-1]) - 1
        b_id = int(self._merge_b.get().split()[-1]) - 1
        if a_id == b_id:
            messagebox.showwarning("Merge Error", "Queue A and B must be different.")
            return
        self.sim.merge_queues(a_id, b_id)
        self._notebook.select(3 + a_id)
        self._refresh_all()

    def _refresh_all(self):
        self._update_leaderboard()
        self._update_leader_label()
        self._update_log()
        self._redraw_bst()
        self._redraw_rbt()
        for i in range(NUM_PROBLEMS):
            self._redraw_heap(i)

    def _competitor_names(self) -> dict:
        return {c.cid: c.name for c in self.sim._competitors.values()}

    def _update_leaderboard(self):
        for row in self._lb_tree.get_children():
            self._lb_tree.delete(row)
        for entry in self.sim.get_leaderboard():
            tag = "gold" if entry["rank"] == 1 else "normal"
            self._lb_tree.insert("", "end",
                values=(f"#{entry['rank']}", entry["name"],
                        f"{entry['score']}pts", entry["category"]),
                tags=(tag,))
        self._lb_tree.tag_configure("gold",   foreground=GOLD)
        self._lb_tree.tag_configure("normal", foreground=TEXT)

    def _update_leader_label(self):
        leader = self.sim.get_leader()
        if leader:
            self._leader_var.set(f"Leader: {leader.name}  ({leader.score} pts)")
        else:
            self._leader_var.set("Leader: -")

    def _update_log(self):
        self._log_text.configure(state="normal")
        self._log_text.delete("1.0", "end")
        self._log_text.insert("end", "\n".join(self.sim.get_log()))
        self._log_text.see("1.0")
        self._log_text.configure(state="disabled")

    def _redraw_bst(self):
        fig = viz.draw_bst(self.sim.dump_bst(), self._competitor_names())
        self._embed_figure(fig, self._bst_canvas_frame, "bst")

    def _redraw_rbt(self):
        fig = viz.draw_rbt(self.sim.dump_rbt(), self._competitor_names())
        self._embed_figure(fig, self._rbt_canvas_frame, "rbt")

    def _redraw_heap(self, problem_id: int):
        fig = viz.draw_heap(self.sim.dump_heap(problem_id), self._competitor_names(), problem_id)
        self._embed_figure(fig, self._heap_canvas_frames[problem_id], f"heap{problem_id}")

    def _embed_figure(self, fig: Figure, frame: tk.Frame, key: str):
        old = self._canvases.get(key)
        if old:
            try:
                old.get_tk_widget().destroy()
            except Exception:
                pass
            plt.close(old.figure)

        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self._canvases[key] = canvas

    def _card(self, parent, title: str) -> tk.Frame:
        outer = tk.Frame(parent, bg=BORDER, bd=1)
        outer.pack(fill="x", pady=5)
        inner = tk.Frame(outer, bg=PANEL, padx=12, pady=8)
        inner.pack(fill="x", padx=1, pady=1)
        tk.Label(inner, text=title, font=FONT_H, bg=PANEL, fg=GOLD).pack(anchor="w", pady=(0, 6))
        return inner

    def _labeled_entry(self, parent, label: str) -> tk.Entry:
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label, font=FONT_S, bg=PANEL, fg=SUBTEXT, width=10, anchor="w").pack(side="left")
        entry = tk.Entry(row, bg=BG, fg=TEXT, insertbackground=TEXT,
                         relief="flat", font=FONT_S, bd=4)
        entry.pack(side="left", fill="x", expand=True)
        return entry

    def _labeled_combo(self, parent, label: str, values: list) -> ttk.Combobox:
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label, font=FONT_S, bg=PANEL, fg=SUBTEXT, width=10, anchor="w").pack(side="left")
        style = ttk.Style()
        style.configure("Dark.TCombobox",
                        fieldbackground=BG, background=BG,
                        foreground=TEXT, selectbackground=ACCENT2,
                        arrowcolor=TEXT)
        cb = ttk.Combobox(row, values=values, state="readonly",
                           font=FONT_S, style="Dark.TCombobox")
        cb.set(values[0])
        cb.pack(side="left", fill="x", expand=True)
        return cb

    def _button(self, parent, text: str, command, color: str) -> tk.Button:
        return tk.Button(
            parent, text=text, command=command,
            bg=color, fg="white", font=FONT_B,
            activebackground=color, activeforeground="white",
            relief="flat", bd=0, cursor="hand2", pady=6,
        )

    def _on_close(self):
        self.sim.close()
        plt.close("all")
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()
