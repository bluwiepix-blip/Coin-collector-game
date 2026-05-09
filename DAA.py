import tkinter as tk
from tkinter import font as tkfont
import random

SNOW_WHITE = "#ffffff"
MORNING_MIST = "#fdf6f8"
POWDER_BLUSH = "#fce8ee"
LILAC_FOG = "#f3eaf7"
BUTTER_CREAM = "#fffde7"
BABY_ROSE = "#fce4ec"
ICED_PEACH = "#fff3e0"
DUSTY_MAUVE = "#e8b4c0"
PEBBLE_PINK = "#f0c4d0"
ROSE_QUARTZ = "#e8a0b4"
SOFT_SAGE = "#a8d5b0"
DUSTY_VIOLET = "#c9a8d8"
WARM_AMBER = "#f0c070"
BLUSH_CORAL = "#e8a0b4"
PETAL_PINK = "#f0b8c8"

CELL_DEFAULT = SNOW_WHITE
CELL_HOVER   = ICED_PEACH
CELL_VISITED = POWDER_BLUSH
CELL_HINT    = LILAC_FOG
CELL_GOAL    = BABY_ROSE
CELL_PLAYER  = POWDER_BLUSH

BORDER_DEFAULT = PEBBLE_PINK
BORDER_VISITED = ROSE_QUARTZ
BORDER_HINT    = SOFT_SAGE
BORDER_PLAYER  = DUSTY_VIOLET
BORDER_GOAL    = BLUSH_CORAL
BORDER_HOVER   = PETAL_PINK

CHARCOAL      = "#4a3f3f"
MULBERRY      = "#9c4468"
DUSTY_ROSE_TEXT = "#b07090"
MAUVE_LABEL   = "#a07888"
SNOW_TEXT     = SNOW_WHITE

WISTERIA  = "#c9a8d8"
SAGE_BTN  = "#a8c8a8"

BUTTERFLY_TINTS = [PETAL_PINK, DUSTY_VIOLET, ROSE_QUARTZ, SOFT_SAGE, WARM_AMBER]

DENSITY_RATIOS = {
    "Sparse": 0.15,  
    "Medium": 0.30,  
    "Dense":  0.50,  
}

class AnimatedCell:

    def __init__(self, parent, row, col, click_cb, hover_cb):
        self.row   = row
        self.col   = col
        self.state = "empty"

        self.frame = tk.Frame(
            parent, bg=CELL_DEFAULT,
            highlightbackground=BORDER_DEFAULT,
            highlightthickness=1, cursor="hand2",
        )
        self.frame.grid(row=row, column=col, padx=3, pady=3, ipadx=2, ipady=2)

        self.label = tk.Label(
            self.frame, text="", font=("Segoe UI Emoji", 14),
            bg=CELL_DEFAULT, fg=CHARCOAL, width=3, height=1,
        )
        self.label.pack()

        for widget in (self.frame, self.label):
            widget.bind("<Enter>",    lambda e, r=row, c=col: hover_cb(r, c, True))
            widget.bind("<Leave>",    lambda e, r=row, c=col: hover_cb(r, c, False))
            widget.bind("<Button-1>", lambda e, r=row, c=col: click_cb(r, c))

    def _set_bg(self, color):
        self.frame.config(bg=color)
        self.label.config(bg=color)

    def _set_border(self, color, width=1):
        self.frame.config(highlightbackground=color, highlightthickness=width)

    def apply_state(self, state, emoji="", butterfly_idx=0):
        self.state = state
        bg_map = {
            "empty":     CELL_DEFAULT,
            "butterfly": CELL_DEFAULT,
            "visited":   CELL_VISITED,
            "hint":      CELL_HINT,
            "player":    CELL_PLAYER,
            "goal":      CELL_GOAL,
        }
        border_map = {
            "empty":     BORDER_DEFAULT,
            "butterfly": BUTTERFLY_TINTS[butterfly_idx % len(BUTTERFLY_TINTS)],
            "visited":   BORDER_VISITED,
            "hint":      BORDER_HINT,
            "player":    BORDER_PLAYER,
            "goal":      BORDER_GOAL,
        }
        border_width = 2 if state in ("butterfly", "player", "goal", "hint") else 1
        self._set_bg(bg_map.get(state, CELL_DEFAULT))
        self._set_border(border_map.get(state, BORDER_DEFAULT), border_width)
        self.label.config(text=emoji)

    def on_hover(self, entering):
        if self.state in ("player", "goal", "hint"):
            return
        if entering:
            self._set_bg(CELL_HOVER)
            self._set_border(BORDER_HOVER, 2)
        else:
            self.apply_state(self.state, self.label.cget("text"))

class ButterflyCollector:

    def __init__(self, root):
        self.root = root
        self.root.title("🦋 Coin Collector")
        self.root.configure(bg=MORNING_MIST)
        self.root.resizable(True, True)

        self._cells         = {}
        self._butterfly_idx = {}
        self._visited       = set()
        self._hint_shown    = False

        self._build_header()
        self._build_controls()
        self._build_board_area()
        self._build_scorebar()
        self._build_legend()

        self.root.bind("<Right>", self.move_right)
        self.root.bind("<Down>",  self.move_down)

        self.init_board()


    def _build_header(self):
        hdr = tk.Frame(self.root, bg=DUSTY_MAUVE, pady=10)
        hdr.pack(fill="x")
        title_font = tkfont.Font(family="Georgia", size=18, weight="bold")
        sub_font   = tkfont.Font(family="Georgia", size=9,  slant="italic")
        tk.Label(hdr, text="🦋 Coin Collector 🌸", font=title_font,
                 bg=DUSTY_MAUVE, fg=SNOW_TEXT).pack()
        tk.Label(hdr, text="Collect butterflies before reaching the goal!",
                 font=sub_font, bg=DUSTY_MAUVE, fg=CHARCOAL).pack()

    def _build_controls(self):
        ctrl = tk.Frame(self.root, bg=SNOW_WHITE, pady=8)
        ctrl.pack(fill="x", padx=16, pady=(10, 0))

        lbl_font  = tkfont.Font(family="Helvetica", size=9, weight="bold")
        entry_cfg = dict(width=4, bg=ICED_PEACH, fg=MULBERRY, relief="flat",
                         font=("Helvetica", 10, "bold"), justify="center")

        tk.Label(ctrl, text="ROWS", font=lbl_font,
                 bg=SNOW_WHITE, fg=MAUVE_LABEL).grid(row=0, column=0)
        self.rows_entry = tk.Entry(ctrl, **entry_cfg)
        self.rows_entry.insert(0, "6")
        self.rows_entry.grid(row=0, column=1)

        tk.Label(ctrl, text="COLS", font=lbl_font,
                 bg=SNOW_WHITE, fg=MAUVE_LABEL).grid(row=0, column=2)
        self.cols_entry = tk.Entry(ctrl, **entry_cfg)
        self.cols_entry.insert(0, "6")
        self.cols_entry.grid(row=0, column=3)

        tk.Label(ctrl, text="DENSITY", font=lbl_font,
                 bg=SNOW_WHITE, fg=MAUVE_LABEL).grid(row=0, column=4)

        self.density_var = tk.StringVar(value="Medium")
        self.density_var.trace_add("write", lambda *_: self.init_board())


        density_menu = tk.OptionMenu(ctrl, self.density_var,
                                     "Sparse", "Medium", "Dense")
        density_menu.grid(row=0, column=5)

        tk.Button(ctrl, text="New Game",
                  bg=WISTERIA, command=self.init_board).grid(row=0, column=6, padx=6)
        tk.Button(ctrl, text="Show Optimal Path",
                  bg=SAGE_BTN, command=self.show_hint).grid(row=0, column=7, padx=6)

    def _build_board_area(self):
        outer = tk.Frame(self.root, bg=MORNING_MIST, pady=12)
        outer.pack()
        card = tk.Frame(outer, bg=SNOW_WHITE, highlightbackground=PEBBLE_PINK,
                        highlightthickness=1, padx=10, pady=10)
        card.pack()
        self.board_frame = tk.Frame(card, bg=SNOW_WHITE)
        self.board_frame.pack()

    def _build_scorebar(self):
        bar = tk.Frame(self.root, bg=SNOW_WHITE, pady=8)
        bar.pack(fill="x", padx=16)

        score_font = tkfont.Font(family="Georgia", size=12, weight="bold")

        self.score_label = tk.Label(bar, text="🦋 0 / 0 collected",
                                    font=score_font, bg=SNOW_WHITE, fg=MULBERRY)
        self.score_label.pack(side="left", padx=16)

        self.steps_label = tk.Label(bar, text="Steps: 0",
                                    bg=SNOW_WHITE, fg=DUSTY_ROSE_TEXT)
        self.steps_label.pack(side="left")

        self.density_info_label = tk.Label(bar, text="",
                                           bg=SNOW_WHITE, fg=DUSTY_ROSE_TEXT)
        self.density_info_label.pack(side="left", padx=12)

        self.optimal_label = tk.Label(bar, text="Best possible: 0",
                                      bg=SNOW_WHITE, fg=DUSTY_ROSE_TEXT)
        self.optimal_label.pack(side="right", padx=16)

    def _build_legend(self):
        leg = tk.Frame(self.root, bg=MORNING_MIST, pady=6)
        leg.pack()


    def init_board(self):

        try:
            rows = max(2, min(12, int(self.rows_entry.get())))
            cols = max(2, min(12, int(self.cols_entry.get())))
        except (ValueError, AttributeError):
            return

        self.rows = rows
        self.cols = cols

        for w in self.board_frame.winfo_children():
            w.destroy()

        self._cells.clear()
        self._butterfly_idx.clear()
        self._visited.clear()

        self.robot = [0, 0]
        self.score = 0
        self.steps = 0
        b_color_counter = 0

        self.board = [[0] * self.cols for _ in range(self.rows)]

    
        usable_cells = self.rows * self.cols - 2

        ratio            = DENSITY_RATIOS[self.density_var.get()]
        butterfly_count  = round(usable_cells * ratio) 
        butterfly_count  = max(1, min(butterfly_count, usable_cells))
     

        positions = [
            (i, j)
            for i in range(self.rows)
            for j in range(self.cols)
            if not (i == 0 and j == 0)
            and not (i == self.rows - 1 and j == self.cols - 1)
        ]
        random.shuffle(positions)

        for idx in range(butterfly_count):
            i, j = positions[idx]
            self.board[i][j] = 1
            self._butterfly_idx[(i, j)] = b_color_counter % len(BUTTERFLY_TINTS)
            b_color_counter += 1

        self.original = [r[:] for r in self.board]
        self._calculate_dp()

        for i in range(self.rows):
            for j in range(self.cols):
                ac = AnimatedCell(
                    self.board_frame, i, j,
                    click_cb=self.move_to,
                    hover_cb=self._on_hover,
                )
                self._cells[(i, j)] = ac

        self._update_ui()

        pct = int(ratio * 100)
        self.density_info_label.config(
            text=f"[{self.density_var.get()} ({pct}%): {butterfly_count} 🦋 placed]"
        )

    def _calculate_dp(self):
        self.dp = [[0] * self.cols for _ in range(self.rows)]
        for i in range(self.rows):
            for j in range(self.cols):
                up   = self.dp[i - 1][j] if i > 0 else 0
                left = self.dp[i][j - 1] if j > 0 else 0
                self.dp[i][j] = max(up, left) + self.original[i][j]
        self.max_items = self.dp[self.rows - 1][self.cols - 1]

    def _update_ui(self):
        r, c = self.robot
        self._visited.add((r, c))

        for (i, j), ac in self._cells.items():
            goal = (i == self.rows - 1 and j == self.cols - 1)
            if (i, j) == (r, c):
                ac.apply_state("player", "🦋")
            elif (i, j) in self._visited:
                ac.apply_state("visited", "·")
            elif goal:
                ac.apply_state("goal", "🏁")
            elif self.board[i][j] == 1:
                bidx = self._butterfly_idx.get((i, j), 0)
                ac.apply_state("butterfly", "🦋", bidx)
            else:
                ac.apply_state("empty", "")

        if self.board[r][c] == 1:
            self.board[r][c] = 0
            self.score += 1

        self.score_label.config(text=f"🦋 {self.score} / {self.max_items} collected")
        self.steps_label.config(text=f"Steps: {self.steps}")
        self.optimal_label.config(text=f"Best possible: {self.max_items}")

        if r == self.rows - 1 and c == self.cols - 1:
            self.root.after(150, self._show_win_screen)


    def _show_win_screen(self):
        win = tk.Toplevel(self.root)
        win.title("🌸 You did it!")
        win.configure(bg=MORNING_MIST)
        win.resizable(False, False)
        win.grab_set()  # modal

        self.root.update_idletasks()
        x = self.root.winfo_x() + self.root.winfo_width()  // 2 - 170
        y = self.root.winfo_y() + self.root.winfo_height() // 2 - 160
        win.geometry(f"340x320+{x}+{y}")

        tk.Label(win, text="🌸", font=("Segoe UI Emoji", 36),
                 bg=MORNING_MIST).pack(pady=(18, 0))

        tk.Label(win, text="You reached the goal!",
                 font=tkfont.Font(family="Georgia", size=16, weight="bold"),
                 bg=MORNING_MIST, fg=MULBERRY).pack(pady=(4, 12))

        card = tk.Frame(win, bg=BABY_ROSE,
                        highlightbackground=PEBBLE_PINK, highlightthickness=1,
                        padx=20, pady=14)
        card.pack(padx=24, fill="x")

        lbl_font  = tkfont.Font(family="Helvetica", size=11)
        val_font  = tkfont.Font(family="Helvetica", size=11, weight="bold")
        eff_font  = tkfont.Font(family="Helvetica", size=11, weight="bold")
        rate_font = tkfont.Font(family="Helvetica", size=11, weight="bold")

        efficiency = (
            round(self.score / self.max_items * 100)
            if self.max_items > 0 else 100
        )

        if efficiency == 100:
            rating      = "🌸 Perfect!"
            rating_color = MULBERRY
        elif efficiency >= 75:
            rating      = "⭐ Great!"
            rating_color = "#b07030"
        elif efficiency >= 50:
            rating      = "👍 Good"
            rating_color = "#507890"
        else:
            rating      = "🌱 Keep trying!"
            rating_color = DUSTY_ROSE_TEXT

        eff_color = "#5c8a5c" if efficiency == 100 else "#b07030"

        rows_data = [
            ("Butterflies Collected:",
             f"{self.score} / {self.max_items}", CHARCOAL),
            ("Steps Taken:",
             str(self.steps),                    CHARCOAL),
            ("Efficiency:",
             f"{efficiency}%",                   eff_color),
            ("Rating:",
             rating,                             rating_color),
        ]

        for label_text, value_text, val_color in rows_data:
            row_frame = tk.Frame(card, bg=BABY_ROSE)
            row_frame.pack(fill="x", pady=3)
            tk.Label(row_frame, text=label_text, font=lbl_font,
                     bg=BABY_ROSE, fg=MAUVE_LABEL,
                     anchor="w", width=22).pack(side="left")
            tk.Label(row_frame, text=value_text, font=val_font,
                     bg=BABY_ROSE, fg=val_color).pack(side="left")

        btn_frame = tk.Frame(win, bg=MORNING_MIST)
        btn_frame.pack(pady=18)

        def play_again():
            win.destroy()
            self.init_board()

        tk.Button(
            btn_frame, text="✦  Play Again",
            font=tkfont.Font(family="Helvetica", size=10, weight="bold"),
            bg=WISTERIA, fg=CHARCOAL, relief="flat",
            padx=14, pady=6, cursor="hand2",
            command=play_again,
        ).pack(side="left", padx=10)

        tk.Button(
            btn_frame, text="✕  Close",
            font=tkfont.Font(family="Helvetica", size=10, weight="bold"),
            bg="#d8c8c8", fg=CHARCOAL, relief="flat",
            padx=14, pady=6, cursor="hand2",
            command=win.destroy,
        ).pack(side="left", padx=10)

    def show_hint(self):
        i = self.rows - 1
        j = self.cols - 1
        path = []
        while i >= 0 and j >= 0:
            path.append((i, j))
            if i == 0:
                j -= 1
            elif j == 0:
                i -= 1
            elif self.dp[i - 1][j] > self.dp[i][j - 1]:
                i -= 1
            else:
                j -= 1
        for (pi, pj) in path:
            if (pi, pj) not in self._visited and (pi, pj) != tuple(self.robot):
                self._cells[(pi, pj)].apply_state("hint", "·")


    def move_right(self, event=None):
        if self.robot[1] < self.cols - 1:
            self.robot[1] += 1
            self.steps += 1
            self._update_ui()

    def move_down(self, event=None):
        if self.robot[0] < self.rows - 1:
            self.robot[0] += 1
            self.steps += 1
            self._update_ui()

    def move_to(self, r, c):
        cr, cc = self.robot
        if (r == cr and c == cc + 1) or (c == cc and r == cr + 1):
            self.robot = [r, c]
            self.steps += 1
            self._update_ui()

    def _on_hover(self, r, c, entering):
        self._cells[(r, c)].on_hover(entering)


if __name__ == "__main__":
    root = tk.Tk()
    root.minsize(500, 480)
    app = ButterflyCollector(root)
    root.mainloop()