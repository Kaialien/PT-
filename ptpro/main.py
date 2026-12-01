import tkinter as tk
from tkinter import messagebox
from pagereplace import fifo, lru, optimal, parse_reference_string, validate_inputs

BG = "#fdf2f8"
CARD = "#ffffff"
INK = "#1f2430"
MUTE = "#6b7280"
LINE = "#fbcfe8"
DARK = "#831843"
BLUE = "#ec4899"
BLUE_BG = "#fce7f3"
RUN = "#db2777"
RUN_HOVER = "#be185d"
PINK_LN = "#f9a8d4"
RED_BG, RED_TX, RED_LN = "#fde8e8", "#b42318", "#f3b4b4"
GRN_BG, GRN_TX, GRN_LN = "#dcf5e4", "#146c3a", "#a7dfbd"
EMPTY_BG, EMPTY_TX = "#f8e8f0", "#d4a5bf"
PANEL_BG = "#fffafc"

FONT = "Segoe UI"
MONO = "Consolas"

HEADER_TAG = "Wonder Pets"

ALGOS = {"FIFO": fifo, "LRU": lru, "Optimal": optimal}
PILLS = ["FIFO", "LRU", "Optimal", "Compare all"]


def rrect(c, x0, y0, x1, y1, r=8, **kw):
    """Rounded rectangle on a Canvas."""
    pts = [
        x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
        x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
        x0, y1, x0, y1 - r, x0, y0 + r, x0, y0,
    ]
    return c.create_polygon(pts, smooth=True, **kw)


def normalize(frames, n):
    """Make every frame list exactly n items, using '-' for empty slots."""
    out = []
    for v in list(frames)[:n]:
        out.append("-" if v is None or str(v).strip() in ("", "-1", "None") else str(v))
    out += ["-"] * (n - len(out))
    return out


class SimplePageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Page Replacement Simulator")
        self.root.geometry("1100x760")
        self.root.minsize(820, 560)
        self.root.configure(bg=BG)

        self.build_header()
        self.build_controls()
        self.build_results_area()
        self.show_empty_state()

        self.root.bind("<Return>", lambda e: self.run_simulation())

    def build_header(self):
        bar = tk.Frame(self.root, bg=DARK, height=56)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)
        tk.Label(
            bar, text="Page Replacement Simulator", bg=DARK, fg="white",
            font=(FONT, 14, "bold"),
        ).pack(side=tk.LEFT, padx=20)
        tk.Label(
            bar, text=HEADER_TAG, bg=DARK, fg="#9ca3af", font=(FONT, 10)
        ).pack(side=tk.RIGHT, padx=20)

    def build_controls(self):
        panel = tk.Frame(self.root, bg=CARD, padx=20, pady=16)
        panel.pack(fill=tk.X)

        row = tk.Frame(panel, bg=CARD)
        row.pack(fill=tk.X)

        col1 = tk.Frame(row, bg=CARD)
        col1.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(col1, text="Reference string", bg=CARD, fg=MUTE,
                 font=(FONT, 9)).pack(anchor="w")
        self.pages_entry = tk.Entry(
            col1, font=(MONO, 12), relief="flat", bg="#fff7fb", fg=INK,
            insertbackground=INK, highlightthickness=1,
            highlightbackground=PINK_LN, highlightcolor=BLUE,
        )
        self.pages_entry.insert(0, "7 0 1 2 0 3 0 4 2 3 0 3 2")
        self.pages_entry.pack(fill=tk.X, ipady=8, pady=(4, 0))

        col2 = tk.Frame(row, bg=CARD)
        col2.pack(side=tk.LEFT, padx=(16, 0))
        tk.Label(col2, text="Frames", bg=CARD, fg=MUTE,
                 font=(FONT, 9)).pack(anchor="w")
        self.frames_spin = tk.Spinbox(
            col2, from_=1, to=10, width=5, justify="center",
            font=(FONT, 12, "bold"), relief="flat", bg="#fff7fb", fg=INK,
            highlightthickness=1, highlightbackground=PINK_LN,
            highlightcolor=BLUE, buttonbackground="#fff7fb",
        )
        self.frames_spin.delete(0, "end")
        self.frames_spin.insert(0, "3")
        self.frames_spin.pack(ipady=7, pady=(4, 0))

        col3 = tk.Frame(row, bg=CARD)
        col3.pack(side=tk.LEFT, padx=(16, 0), anchor="s")
        self.run_btn = tk.Label(
            col3, text="\u25B6   RUN", bg=RUN, fg="white",
            font=(FONT, 11, "bold"), padx=26, pady=9, cursor="hand2",
        )
        self.run_btn.pack()
        self.run_btn.bind("<Button-1>", lambda e: self.run_simulation())
        self.run_btn.bind("<Enter>", lambda e: self.run_btn.config(bg=RUN_HOVER))
        self.run_btn.bind("<Leave>", lambda e: self.run_btn.config(bg=RUN))

        tk.Label(panel, text="Algorithm", bg=CARD, fg=MUTE,
                 font=(FONT, 9)).pack(anchor="w", pady=(14, 4))
        pill_row = tk.Frame(panel, bg=CARD)
        pill_row.pack(anchor="w")

        self.algo = tk.StringVar(value="FIFO")
        self.pills = {}
        for name in PILLS:
            lbl = tk.Label(pill_row, text=name, padx=16, pady=6, cursor="hand2",
                           highlightthickness=1)
            lbl.pack(side=tk.LEFT, padx=(0, 8))
            lbl.bind("<Button-1>", lambda e, n=name: self.select_algo(n))
            self.pills[name] = lbl
        self.select_algo("FIFO")

        tk.Frame(self.root, bg=LINE, height=1).pack(fill=tk.X)

    def select_algo(self, name):
        self.algo.set(name)
        for n, lbl in self.pills.items():
            if n == name:
                lbl.config(bg=BLUE, fg="white", font=(FONT, 10, "bold"),
                           highlightbackground=BLUE)
            else:
                lbl.config(bg=CARD, fg=INK, font=(FONT, 10),
                           highlightbackground=PINK_LN)

    def build_results_area(self):
        wrap = tk.Frame(self.root, bg=BG)
        wrap.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0)
        vbar = tk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        hbar = tk.Scrollbar(wrap, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)

        vbar.pack(side=tk.RIGHT, fill=tk.Y)
        hbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.results = tk.Frame(self.canvas, bg=BG)
        self.win_id = self.canvas.create_window((0, 0), window=self.results, anchor="nw")

        self.results.bind("<Configure>", self._on_inner_resize)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        self.root.bind_all("<MouseWheel>", self._wheel)
        self.root.bind_all("<Button-4>", self._wheel)
        self.root.bind_all("<Button-5>", self._wheel)

    def _on_inner_resize(self, _e=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_resize(self, e):
        self.canvas.itemconfigure(
            self.win_id, width=max(e.width, self.results.winfo_reqwidth())
        )

    def _wheel(self, e):
        if e.num == 4:
            step = -1
        elif e.num == 5:
            step = 1
        else:
            step = -1 if e.delta > 0 else 1
        if e.state & 0x0001:  # Shift held -> horizontal
            self.canvas.xview_scroll(step, "units")
        else:
            self.canvas.yview_scroll(step, "units")

    def show_empty_state(self):
        box = tk.Frame(self.results, bg=BG)
        box.pack(fill=tk.X, pady=80)
        tk.Label(box, text="Ready to simulate", bg=BG, fg=INK,
                 font=(FONT, 16, "bold")).pack()
        tk.Label(box, text="Enter a reference string, pick an algorithm, then press Run.",
                 bg=BG, fg=MUTE, font=(FONT, 10)).pack(pady=(6, 0))

    def run_simulation(self):
        try:
            pages = parse_reference_string(self.pages_entry.get())
            frames_count = validate_inputs(pages, self.frames_spin.get())
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        selected = self.algo.get()
        names = ["FIFO", "LRU", "Optimal"] if selected == "Compare all" else [selected]

        for w in self.results.winfo_children():
            w.destroy()

        summary = {}
        for name in names:
            faults, hits, trace = ALGOS[name](pages, frames_count)
            summary[name] = (faults, hits)
            self.add_result_card(name, frames_count, len(pages), trace, faults, hits)

        if selected == "Compare all":
            self.add_summary_card(summary)

        self.root.update_idletasks()
        self._on_inner_resize()
        self.canvas.yview_moveto(0)
        self.canvas.xview_moveto(0)

    def make_card(self):
        card = tk.Frame(self.results, bg=CARD, highlightthickness=1,
                        highlightbackground=LINE, padx=18, pady=16)
        card.pack(fill=tk.X, padx=20, pady=(16, 0))
        return card

    def stat_box(self, parent, label, value, fg, bg):
        box = tk.Frame(parent, bg=bg, padx=16, pady=10)
        tk.Label(box, text=label, bg=bg, fg=fg, font=(FONT, 9)).pack(anchor="w")
        tk.Label(box, text=value, bg=bg, fg=fg, font=(FONT, 20, "bold")).pack(anchor="w")
        return box

    def add_result_card(self, name, frames_count, total_pages, trace, faults, hits):
        card = self.make_card()

        tk.Label(card, text=name, bg=CARD, fg=INK,
                 font=(FONT, 13, "bold")).pack(anchor="w", pady=(0, 10))

        stats = tk.Frame(card, bg=CARD)
        stats.pack(fill=tk.X, pady=(0, 14))
        ratio = (hits / total_pages * 100) if total_pages else 0
        items = [
            ("Page faults", str(faults), RED_TX, RED_BG),
            ("Page hits", str(hits), GRN_TX, GRN_BG),
            ("Hit ratio", f"{ratio:.0f}%", BLUE, BLUE_BG),
        ]
        for i, (lbl, val, fg, bg) in enumerate(items):
            stats.columnconfigure(i, weight=1, uniform="stat")
            self.stat_box(stats, lbl, val, fg, bg).grid(
                row=0, column=i, sticky="ew", padx=(0 if i == 0 else 10, 0)
            )

        self.draw_trace(card, frames_count, trace)

        legend = tk.Frame(card, bg=CARD)
        legend.pack(anchor="w", pady=(10, 0))
        tk.Label(legend, bg=RED_BG, width=2, highlightthickness=1,
                 highlightbackground=RED_LN).pack(side=tk.LEFT)
        tk.Label(legend, text="Page fault (new page loaded)", bg=CARD, fg=MUTE,
                 font=(FONT, 9)).pack(side=tk.LEFT, padx=(6, 18))
        tk.Label(legend, bg=GRN_BG, width=2, highlightthickness=1,
                 highlightbackground=GRN_LN).pack(side=tk.LEFT)
        tk.Label(legend, text="Page hit", bg=CARD, fg=MUTE,
                 font=(FONT, 9)).pack(side=tk.LEFT, padx=(6, 0))

    def draw_trace(self, parent, frames_count, trace):
        row_h, gap = 34, 6
        pad, header_h = 14, 30
        col_step_w = 64
        col_page_w = 72
        col_frame_w = 68
        col_stat_w = 80

        x_step = pad
        x_page = x_step + col_step_w + gap
        x_frames = [
            x_page + col_page_w + gap + r * (col_frame_w + gap)
            for r in range(frames_count)
        ]
        x_stat = (
            (x_frames[-1] + col_frame_w + gap)
            if frames_count
            else (x_page + col_page_w + gap)
        )

        width = x_stat + col_stat_w + pad
        height = pad * 2 + header_h + gap + len(trace) * (row_h + gap)

        c = tk.Canvas(
            parent, width=width, height=height, bg=PANEL_BG,
            highlightthickness=1, highlightbackground=LINE,
        )
        c.pack(anchor="w")

        headers = [
            ("Step", x_step, col_step_w),
            ("Page", x_page, col_page_w),
            *[(f"F{r + 1}", x_frames[r], col_frame_w) for r in range(frames_count)],
            ("Status", x_stat, col_stat_w),
        ]
        for title, hx, hw in headers:
            rrect(c, hx, pad, hx + hw, pad + header_h, 6, fill=DARK, outline=DARK)
            c.create_text(
                hx + hw / 2, pad + header_h / 2, text=title,
                fill="white", font=(FONT, 9, "bold"),
            )

        prev = ["-"] * frames_count
        y_top = pad + header_h + gap

        for idx, (page, frames, status) in enumerate(trace):
            y = y_top + idx * (row_h + gap)
            cur = normalize(frames, frames_count)
            is_fault = str(status).strip().upper().startswith("F")

            rrect(c, x_step, y, x_step + col_step_w, y + row_h, 6, fill="white", outline=LINE)
            c.create_text(
                x_step + col_step_w / 2, y + row_h / 2, text=str(idx + 1),
                fill=MUTE, font=(FONT, 10, "bold"),
            )

            rrect(c, x_page, y, x_page + col_page_w, y + row_h, 6, fill=BLUE_BG, outline=PINK_LN)
            c.create_text(
                x_page + col_page_w / 2, y + row_h / 2, text=str(page),
                fill=DARK, font=(FONT, 11, "bold"),
            )

            for r, v in enumerate(cur):
                fx = x_frames[r]
                if v == "-":
                    bg_col, ln_col, tx_col, weight = EMPTY_BG, EMPTY_BG, EMPTY_TX, ""
                elif v != prev[r]:
                    bg_col, ln_col, tx_col, weight = RED_BG, RED_LN, RED_TX, "bold"
                else:
                    bg_col, ln_col, tx_col, weight = "white", "#f3c6dc", INK, ""

                rrect(c, fx, y, fx + col_frame_w, y + row_h, 6, fill=bg_col, outline=ln_col)
                c.create_text(
                    fx + col_frame_w / 2, y + row_h / 2, text=v,
                    fill=tx_col, font=(FONT, 10, weight) if weight else (FONT, 10),
                )
            prev = cur

            st_bg = RED_BG if is_fault else GRN_BG
            st_ln = RED_LN if is_fault else GRN_LN
            st_fg = RED_TX if is_fault else GRN_TX
            st_txt = "FAULT" if is_fault else "HIT"

            rrect(c, x_stat, y, x_stat + col_stat_w, y + row_h, 6, fill=st_bg, outline=st_ln)
            c.create_text(
                x_stat + col_stat_w / 2, y + row_h / 2, text=st_txt,
                fill=st_fg, font=(FONT, 9, "bold"),
            )

    def add_summary_card(self, summary):
        card = self.make_card()
        tk.Label(card, text="Summary", bg=CARD, fg=INK,
                 font=(FONT, 13, "bold")).pack(anchor="w", pady=(0, 10))

        best = min(f for f, _ in summary.values())
        most = max(f for f, _ in summary.values()) or 1
        winners = [n for n, (f, _) in summary.items() if f == best]

        bar_w, row_h = 360, 34
        c = tk.Canvas(card, width=bar_w + 260, height=row_h * len(summary) + 6,
                      bg=CARD, highlightthickness=0)
        c.pack(anchor="w")

        for i, (name, (f, h)) in enumerate(summary.items()):
            y = i * row_h + 4
            is_best = name in winners
            c.create_text(0, y + 12, text=name, anchor="w", fill=INK,
                          font=(FONT, 10, "bold"))
            rrect(c, 90, y + 2, 90 + bar_w, y + 22, 6, fill=EMPTY_BG, outline=EMPTY_BG)
            w = max(14, int(bar_w * f / most))
            col, ln = (GRN_BG, GRN_LN) if is_best else (RED_BG, RED_LN)
            rrect(c, 90, y + 2, 90 + w, y + 22, 6, fill=col, outline=ln)
            c.create_text(90 + bar_w + 14, y + 12, anchor="w",
                          text=f"{f} faults / {h} hits",
                          fill=GRN_TX if is_best else RED_TX, font=(FONT, 10))

        tk.Label(card, text=f"Best: {' / '.join(winners)} ({best} faults)",
                 bg=GRN_BG, fg=GRN_TX, font=(FONT, 10, "bold"),
                 padx=12, pady=5).pack(anchor="w", pady=(10, 0))


if __name__ == "__main__":
    root = tk.Tk()
    app = SimplePageApp(root)
    root.mainloop()