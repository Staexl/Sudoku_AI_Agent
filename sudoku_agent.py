import tkinter as tk
from tkinter import messagebox, ttk
import random
import time
import copy
import threading

# ─────────────────────────────────────────────────────────────────────────────
# THEME CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
BG           = "#0f0f1a"
BG2          = "#1a1a2e"
BG3          = "#16213e"
ACCENT       = "#7c3aed"       # violet
ACCENT2      = "#06b6d4"       # cyan
SUCCESS      = "#10b981"       # emerald
DANGER       = "#ef4444"       # red
WARNING      = "#f59e0b"       # amber
TEXT         = "#e2e8f0"
TEXT_DIM     = "#64748b"
CELL_NORMAL  = "#1e1e3a"
CELL_ALT     = "#16162a"
CELL_GIVEN   = "#111128"
CELL_SOLVED  = "#0d2d1a"
CELL_ANIM    = "#2d1a4a"
CELL_ERROR   = "#2d0f0f"
CELL_HINT    = "#1a2d1a"
FONT_MAIN    = ("Segoe UI", 10)
FONT_NUM     = ("Segoe UI", 20, "bold")
FONT_TITLE   = ("Segoe UI", 18, "bold")
FONT_BTN     = ("Segoe UI", 9, "bold")
FONT_STATUS  = ("Segoe UI", 9)

# ─────────────────────────────────────────────────────────────────────────────
# SUDOKU LOGIC  (AC-3 + Backtracking)
# ─────────────────────────────────────────────────────────────────────────────
class SudokuLogic:
    def __init__(self):
        self.board   = [[0] * 9 for _ in range(9)]
        self.domains = {}
        self.arcs    = []
        self._init_arcs()

    # ── Arc initialisation ──────────────────────────────────────────────────
    def _init_arcs(self):
        arc_set = set()
        for i in range(9):
            for j in range(9):
                for k in range(9):
                    if k != j:
                        arc_set.add(((i, j), (i, k)))
                    if k != i:
                        arc_set.add(((i, j), (k, j)))
                sr, sc = 3 * (i // 3), 3 * (j // 3)
                for r in range(sr, sr + 3):
                    for c in range(sc, sc + 3):
                        if (r, c) != (i, j):
                            arc_set.add(((i, j), (r, c)))
        self.arcs = list(arc_set)

    # ── Domain initialisation ───────────────────────────────────────────────
    def init_domains(self, board):
        self.domains = {}
        for i in range(9):
            for j in range(9):
                if board[i][j] != 0:
                    self.domains[(i, j)] = [board[i][j]]
                else:
                    self.domains[(i, j)] = list(range(1, 10))

    # ── AC-3 ────────────────────────────────────────────────────────────────
    def revise(self, xi, xj):
        revised = False
        if len(self.domains[xj]) == 1:
            val = self.domains[xj][0]
            if val in self.domains[xi]:
                self.domains[xi].remove(val)
                revised = True
        return revised

    def ac3(self):
        queue = self.arcs.copy()
        while queue:
            xi, xj = queue.pop(0)
            if self.revise(xi, xj):
                if len(self.domains[xi]) == 0:
                    return False
                for arc in self.arcs:
                    if arc[1] == xi and arc[0] != xj:
                        if arc not in queue:
                            queue.append(arc)
        return True

    def solve_ac3_step(self, board):
        self.init_domains(board)
        if not self.ac3():
            return False, False
        changed = False
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0 and len(self.domains[(i, j)]) == 1:
                    board[i][j] = self.domains[(i, j)][0]
                    changed = True
        return changed, True

    # ── Validity ─────────────────────────────────────────────────────────────
    def is_valid(self, board, num, pos):
        r, c = pos
        if any(board[r][i] == num and i != c for i in range(9)):
            return False
        if any(board[i][c] == num and i != r for i in range(9)):
            return False
        br, bc = r // 3 * 3, c // 3 * 3
        for i in range(br, br + 3):
            for j in range(bc, bc + 3):
                if board[i][j] == num and (i, j) != pos:
                    return False
        return True

    # ── Backtracking ─────────────────────────────────────────────────────────
    def solve_backtracking(self, board, step_callback=None, delay=0.015):
        empty = self.find_empty(board)
        if not empty:
            return True
        r, c = empty
        for num in range(1, 10):
            if self.is_valid(board, num, (r, c)):
                board[r][c] = num
                if step_callback:
                    step_callback(r, c, num, "bt_place")
                    time.sleep(delay)
                if self.solve_backtracking(board, step_callback, delay):
                    return True
                board[r][c] = 0
                if step_callback:
                    step_callback(r, c, 0, "bt_erase")
                    time.sleep(delay)
        return False

    def find_empty(self, board):
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0:
                    return (i, j)
        return None

    # ── Combined solver ───────────────────────────────────────────────────────
    def solve_combined(self, board, step_callback=None, delay=0.015):
        while True:
            changed, solvable = self.solve_ac3_step(board)
            if not solvable:
                return False
            if changed:
                if step_callback:
                    for row in range(9):
                        for col in range(9):
                            if board[row][col] != 0:
                                step_callback(row, col, board[row][col], "ac3")
                    time.sleep(0.18)
            else:
                break
        if not self.find_empty(board):
            return True
        return self.solve_backtracking(board, step_callback, delay)

    # ── Puzzle generator ──────────────────────────────────────────────────────
    def generate_puzzle(self, difficulty):
        board = [[0] * 9 for _ in range(9)]
        for i in range(0, 9, 3):
            nums = random.sample(range(1, 10), 9)
            idx = 0
            for r in range(i, i + 3):
                for c in range(i, i + 3):
                    board[r][c] = nums[idx]
                    idx += 1
        self.solve_backtracking(board)
        removals = {"Easy": 30, "Medium": 45, "Hard": 55}.get(difficulty, 40)
        positions = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(positions)
        for r, c in positions[:removals]:
            board[r][c] = 0
        return board

    def get_hint(self, board):
        """Return (r, c, value) for one easy-to-fill empty cell, or None."""
        temp = copy.deepcopy(board)
        self.init_domains(temp)
        self.ac3()
        for i in range(9):
            for j in range(9):
                if temp[i][j] == 0 and len(self.domains[(i, j)]) == 1:
                    return (i, j, self.domains[(i, j)][0])
        # fallback: solve and pick first empty
        sol = copy.deepcopy(board)
        if self.solve_backtracking(sol):
            for i in range(9):
                for j in range(9):
                    if board[i][j] == 0:
                        return (i, j, sol[i][j])
        return None


# ─────────────────────────────────────────────────────────────────────────────
# HELPER
# ─────────────────────────────────────────────────────────────────────────────
def _lighten(hex_color, amount=0x18):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = min(255, r + amount)
    g = min(255, g + amount)
    b = min(255, b + amount)
    return f"#{r:02x}{g:02x}{b:02x}"


# ─────────────────────────────────────────────────────────────────────────────
# SUDOKU GUI
# ─────────────────────────────────────────────────────────────────────────────
class SudokuGUI:
    CELL_SIZE = 60
    PAD       = 4
    BLOCK_GAP = 4

    def __init__(self, root: tk.Tk):
        self.root    = root
        self.logic   = SudokuLogic()
        self.solving = False
        self.paused  = False
        self.timer_running = False
        self.elapsed = 0
        self.start_time = 0
        self.diff_var   = tk.StringVar(value="Medium")
        self.speed_var  = tk.IntVar(value=2)
        self.mode_var   = tk.StringVar(value="Mode 1: AI Demo")
        self.status_var = tk.StringVar(value="Ready — generate a puzzle or enter your own board.")
        self.phase_var  = tk.StringVar(value="")
        self.cell_state = [[""] * 9 for _ in range(9)]
        self.cell_vals  = [[0] * 9 for _ in range(9)]
        self.selected_cell = None
        self._configure_root()
        self._build_layout()
        self._draw_grid()
        self._start_timer_display()

    # ── Root window ───────────────────────────────────────────────────────────
    def _configure_root(self):
        self.root.title("Sudoku AI Solver")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.root.update_idletasks()
        w, h = 920, 700
        x = (self.root.winfo_screenwidth()  - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    # ── Layout skeleton ───────────────────────────────────────────────────────
    def _build_layout(self):
        # Title bar
        title_frame = tk.Frame(self.root, bg=BG, pady=12)
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="⬡  SUDOKU  AI", font=("Segoe UI", 22, "bold"),
                 fg=ACCENT, bg=BG).pack(side="left", padx=24)
        tk.Label(title_frame, text="Arc Consistency  +  Backtracking",
                 font=FONT_STATUS, fg=TEXT_DIM, bg=BG).pack(side="left")
        self.timer_lbl = tk.Label(title_frame, text="00:00",
                                  font=("Segoe UI Semibold", 14), fg=ACCENT2, bg=BG)
        self.timer_lbl.pack(side="right", padx=24)
        tk.Label(title_frame, text="⏱", font=("Segoe UI", 13), fg=TEXT_DIM, bg=BG
                 ).pack(side="right")

        tk.Frame(self.root, bg=ACCENT, height=2).pack(fill="x")

        # Main content
        content = tk.Frame(self.root, bg=BG)
        content.pack(fill="both", expand=True, padx=16, pady=12)

        left = tk.Frame(content, bg=BG)
        left.pack(side="left", fill="y")
        self._build_grid_frame(left)

        right = tk.Frame(content, bg=BG, width=280)
        right.pack(side="right", fill="y", padx=(20, 0))
        right.pack_propagate(False)
        self._build_controls(right)

        # Status bar
        status_bar = tk.Frame(self.root, bg=BG3, pady=6)
        status_bar.pack(fill="x", side="bottom")
        tk.Frame(status_bar, bg=ACCENT, width=4).pack(side="left", fill="y")
        tk.Label(status_bar, textvariable=self.status_var,
                 font=FONT_STATUS, fg=TEXT_DIM, bg=BG3, anchor="w"
                 ).pack(side="left", padx=10)
        tk.Label(status_bar, textvariable=self.phase_var,
                 font=("Segoe UI", 9, "bold"), fg=ACCENT, bg=BG3
                 ).pack(side="right", padx=12)

    # ── Grid canvas ───────────────────────────────────────────────────────────
    def _build_grid_frame(self, parent):
        border = tk.Frame(parent, bg=ACCENT, bd=0)
        border.pack(pady=8)
        inner = tk.Frame(border, bg=BG2, padx=3, pady=3)
        inner.pack()

        CS, GAP, BLK = self.CELL_SIZE, self.PAD, self.BLOCK_GAP
        canvas_w = 9 * CS + 6 * GAP + 2 * (GAP + BLK)
        self.canvas = tk.Canvas(inner, width=canvas_w, height=canvas_w,
                                bg=BG2, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<Key>",      self._on_canvas_key)
        self.canvas.bind("<BackSpace>", self._on_canvas_backspace)
        self.canvas.focus_set()

        self._cell_x = []
        self._cell_y = []
        x = 0
        for c in range(9):
            self._cell_x.append(x)
            x += CS + GAP + (BLK if c in (2, 5) else 0)
        y = 0
        for r in range(9):
            self._cell_y.append(y)
            y += CS + GAP + (BLK if r in (2, 5) else 0)

    # ── Controls panel ────────────────────────────────────────────────────────
    def _build_controls(self, parent):
        def section(lbl):
            tk.Label(parent, text=lbl, font=("Segoe UI", 8, "bold"),
                     fg=TEXT_DIM, bg=BG, anchor="w").pack(fill="x", pady=(14, 2))
            tk.Frame(parent, bg=TEXT_DIM, height=1).pack(fill="x")

        def btn(text, cmd, color=ACCENT):
            b = tk.Button(parent, text=text, command=cmd,
                          font=FONT_BTN, bg=color, fg=TEXT,
                          relief="flat", bd=0, cursor="hand2",
                          activebackground=_lighten(color), activeforeground=TEXT,
                          padx=10, pady=8)
            b.pack(fill="x", pady=3)
            b.bind("<Enter>", lambda e: b.config(bg=_lighten(color)))
            b.bind("<Leave>", lambda e: b.config(bg=color))
            return b

        section("● GAME MODE")
        for m in ["Mode 1: AI Demo", "Mode 2: Custom Board"]:
            tk.Radiobutton(parent, text=m, variable=self.mode_var, value=m,
                           font=FONT_MAIN, fg=TEXT, bg=BG, selectcolor=BG2,
                           activebackground=BG, activeforeground=ACCENT
                           ).pack(anchor="w")

        section("● DIFFICULTY")
        rf = tk.Frame(parent, bg=BG)
        rf.pack(fill="x")
        for d in ["Easy", "Medium", "Hard"]:
            tk.Radiobutton(rf, text=d, variable=self.diff_var, value=d,
                           font=FONT_MAIN, fg=TEXT, bg=BG, selectcolor=BG2,
                           activebackground=BG, activeforeground=ACCENT
                           ).pack(side="left", expand=True)

        section("● SOLVE SPEED")
        sf = tk.Frame(parent, bg=BG)
        sf.pack(fill="x")
        for label, val in [("Slow", 1), ("Med", 2), ("Fast", 3)]:
            tk.Radiobutton(sf, text=label, variable=self.speed_var, value=val,
                           font=FONT_MAIN, fg=TEXT, bg=BG, selectcolor=BG2,
                           activebackground=BG, activeforeground=ACCENT
                           ).pack(side="left", expand=True)

        section("● ACTIONS")
        btn("⚡  Generate Puzzle", self.generate_puzzle, ACCENT)
        self.solve_btn = btn("▶  AI Solve", self.ai_solve, "#1d4ed8")
        self.pause_btn = btn("⏸  Pause / Resume", self.toggle_pause, "#374151")
        btn("💡  Hint", self.give_hint, "#065f46")
        btn("✔  Validate Board", self.validate_board, "#92400e")
        btn("✖  Clear Board", self.clear_board, "#1f2937")

        section("● LEGEND")
        for color, label in [
            (CELL_GIVEN,  "Given clue"),
            (CELL_SOLVED, "Solved by AC-3"),
            (CELL_ANIM,   "Backtracking"),
            (CELL_HINT,   "Hint"),
            (CELL_ERROR,  "Conflict"),
        ]:
            row = tk.Frame(parent, bg=BG)
            row.pack(fill="x", pady=1)
            tk.Frame(row, bg=color, width=14, height=14).pack(side="left", padx=(0, 6))
            tk.Label(row, text=label, font=FONT_STATUS, fg=TEXT_DIM, bg=BG
                     ).pack(side="left")

        section("● STATS")
        self.stats_var = tk.StringVar(value="No solve yet.")
        tk.Label(parent, textvariable=self.stats_var, font=FONT_STATUS,
                 fg=ACCENT2, bg=BG, justify="left", wraplength=240
                 ).pack(anchor="w")

    # ── Draw full grid ────────────────────────────────────────────────────────
    def _draw_grid(self):
        self.canvas.delete("all")
        for r in range(9):
            for c in range(9):
                self._draw_cell(r, c)
        self._draw_block_borders()

    def _draw_block_borders(self):
        """Draw thick lines separating the 3×3 blocks."""
        CS, GAP, BLK = self.CELL_SIZE, self.PAD, self.BLOCK_GAP
        # Vertical lines after col 2 and col 5
        for col_idx in (2, 5):
            x = self._cell_x[col_idx] + CS + GAP // 2
            self.canvas.create_line(x, 0, x, self.canvas.winfo_reqheight(),
                                    fill=ACCENT, width=2)
        # Horizontal lines after row 2 and row 5
        for row_idx in (2, 5):
            y = self._cell_y[row_idx] + CS + GAP // 2
            self.canvas.create_line(0, y, self.canvas.winfo_reqwidth(), y,
                                    fill=ACCENT, width=2)

    def _cell_bg(self, r, c):
        state = self.cell_state[r][c]
        if state == "given":   return CELL_GIVEN
        if state == "ac3":     return CELL_SOLVED
        if state == "bt":      return CELL_ANIM
        if state == "error":   return CELL_ERROR
        if state == "hint":    return CELL_HINT
        if state == "user":    return CELL_NORMAL
        # default alternating
        return CELL_NORMAL if (r // 3 + c // 3) % 2 == 0 else CELL_ALT

    def _cell_fg(self, r, c):
        state = self.cell_state[r][c]
        if state == "given":  return TEXT
        if state == "ac3":    return SUCCESS
        if state == "bt":     return "#c084fc"   # light violet
        if state == "error":  return DANGER
        if state == "hint":   return WARNING
        if state == "user":   return ACCENT2
        return TEXT_DIM

    def _draw_cell(self, r, c, flash=False):
        CS = self.CELL_SIZE
        x0 = self._cell_x[c]
        y0 = self._cell_y[r]
        x1, y1 = x0 + CS, y0 + CS

        bg = self._cell_bg(r, c)
        if flash:
            bg = _lighten(bg, 0x30)

        # Selection highlight
        is_selected = (self.selected_cell == (r, c))
        outline = ACCENT2 if is_selected else bg
        width   = 2      if is_selected else 0

        self.canvas.create_rectangle(x0, y0, x1, y1,
                                     fill=bg, outline=outline,
                                     width=width, tags=f"cell_{r}_{c}")

        val = self.cell_vals[r][c]
        if val != 0:
            cx, cy = x0 + CS // 2, y0 + CS // 2
            self.canvas.create_text(cx, cy, text=str(val),
                                    font=FONT_NUM,
                                    fill=self._cell_fg(r, c),
                                    tags=f"num_{r}_{c}")

    def refresh_cell(self, r, c, flash=False):
        """Redraw one cell (and re-draw block borders over it)."""
        self.canvas.delete(f"cell_{r}_{c}")
        self.canvas.delete(f"num_{r}_{c}")
        self._draw_cell(r, c, flash)
        self._draw_block_borders()

    def refresh_all(self):
        self._draw_grid()

    # ── Mouse click ───────────────────────────────────────────────────────────
    def _on_canvas_click(self, event):
        if self.solving:
            return
        CS = self.CELL_SIZE
        clicked = None
        for r in range(9):
            for c in range(9):
                x0 = self._cell_x[c]
                y0 = self._cell_y[r]
                if x0 <= event.x < x0 + CS and y0 <= event.y < y0 + CS:
                    clicked = (r, c)
                    break
            if clicked:
                break
        if clicked:
            old = self.selected_cell
            self.selected_cell = clicked
            if old:
                self.refresh_cell(old[0], old[1])
            self.refresh_cell(clicked[0], clicked[1])
            self.canvas.focus_set()

    # ── Keyboard ──────────────────────────────────────────────────────────────
    def _on_canvas_key(self, event):
        if self.solving or not self.selected_cell:
            return
        r, c = self.selected_cell
        # Arrow navigation
        if event.keysym == "Up"    and r > 0: self._move_selection(r-1, c); return
        if event.keysym == "Down"  and r < 8: self._move_selection(r+1, c); return
        if event.keysym == "Left"  and c > 0: self._move_selection(r, c-1); return
        if event.keysym == "Right" and c < 8: self._move_selection(r, c+1); return

        if self.cell_state[r][c] == "given":
            return  # cannot edit given cells
        ch = event.char
        if ch.isdigit() and ch != "0":
            num = int(ch)
            board = self._get_board()
            board[r][c] = 0
            if not self.logic.is_valid(board, num, (r, c)):
                self.cell_state[r][c] = "error"
                self.status_var.set(f"⚠ {num} conflicts with Sudoku rules at ({r+1},{c+1})!")
            else:
                self.cell_state[r][c] = "user"
                self.status_var.set(f"Placed {num} at ({r+1},{c+1})")
            self.cell_vals[r][c] = num
            self.refresh_cell(r, c)

    def _on_canvas_backspace(self, event):
        if self.solving or not self.selected_cell:
            return
        r, c = self.selected_cell
        if self.cell_state[r][c] != "given":
            self.cell_vals[r][c]  = 0
            self.cell_state[r][c] = ""
            self.refresh_cell(r, c)

    def _move_selection(self, r, c):
        old = self.selected_cell
        self.selected_cell = (r, c)
        if old:
            self.refresh_cell(old[0], old[1])
        self.refresh_cell(r, c)

    # ── Timer ─────────────────────────────────────────────────────────────────
    def _start_timer_display(self):
        def tick():
            if self.timer_running:
                self.elapsed = time.time() - self.start_time
            secs  = int(self.elapsed)
            mins  = secs // 60
            secs %= 60
            self.timer_lbl.config(text=f"{mins:02d}:{secs:02d}")
            self.root.after(500, tick)
        tick()

    def _reset_timer(self):
        self.elapsed    = 0
        self.start_time = time.time()
        self.timer_running = True

    def _stop_timer(self):
        self.timer_running = False

    # ── Board helpers ─────────────────────────────────────────────────────────
    def _get_board(self):
        return [row[:] for row in self.cell_vals]

    def _set_board(self, board, given_mask=None):
        for r in range(9):
            for c in range(9):
                self.cell_vals[r][c] = board[r][c]
                if given_mask and given_mask[r][c]:
                    self.cell_state[r][c] = "given"
                elif board[r][c] != 0:
                    self.cell_state[r][c] = "user"
                else:
                    self.cell_state[r][c] = ""
        self.refresh_all()

    # ── Generate puzzle ───────────────────────────────────────────────────────
    def generate_puzzle(self):
        if self.solving:
            return
        diff  = self.diff_var.get()
        board = self.logic.generate_puzzle(diff)
        given = [[board[r][c] != 0 for c in range(9)] for r in range(9)]
        self.selected_cell = None
        self._set_board(board, given)
        self._reset_timer()
        filled = sum(1 for r in range(9) for c in range(9) if board[r][c] != 0)
        self.status_var.set(f"{diff} puzzle — {filled} givens, {81-filled} empty. Click ▶ AI Solve or play manually!")
        self.phase_var.set("")
        self.stats_var.set("No solve yet.")

    # ── Clear board ───────────────────────────────────────────────────────────
    def clear_board(self):
        if self.solving:
            return
        self.cell_vals  = [[0] * 9 for _ in range(9)]
        self.cell_state = [[""] * 9 for _ in range(9)]
        self.selected_cell = None
        self._stop_timer()
        self.elapsed = 0
        self.refresh_all()
        self.status_var.set("Board cleared. Enter your own puzzle or generate one.")
        self.phase_var.set("")
        self.stats_var.set("No solve yet.")

    # ── Validate board ────────────────────────────────────────────────────────
    def validate_board(self):
        if self.solving:
            return
        board = self._get_board()
        conflict = False
        for r in range(9):
            for c in range(9):
                v = board[r][c]
                if v == 0:
                    continue
                board[r][c] = 0
                if not self.logic.is_valid(board, v, (r, c)):
                    self.cell_state[r][c] = "error"
                    conflict = True
                board[r][c] = v
        if conflict:
            self.refresh_all()
            self.status_var.set("⚠ Board has conflicts — red cells violate Sudoku rules!")
            return
        temp = copy.deepcopy(self._get_board())
        tl   = SudokuLogic()
        if tl.solve_backtracking(temp):
            self.status_var.set("✔ Board is valid and solvable!")
            messagebox.showinfo("Validation", "The puzzle is valid and solvable ✔")
        else:
            self.status_var.set("✘ Board has no solution.")
            messagebox.showerror("Validation", "This puzzle has no valid solution.")

    # ── Hint ──────────────────────────────────────────────────────────────────
    def give_hint(self):
        if self.solving:
            return
        result = self.logic.get_hint(self._get_board())
        if result is None:
            messagebox.showinfo("Hint", "No hints available — board may already be complete.")
            return
        r, c, val = result
        if self.cell_state[r][c] == "given":
            return
        self.cell_vals[r][c]  = val
        self.cell_state[r][c] = "hint"
        self.refresh_cell(r, c)
        self.status_var.set(f"💡 Hint: cell ({r+1},{c+1}) = {val}")

    # ── Pause / Resume ────────────────────────────────────────────────────────
    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self._stop_timer()
            self.status_var.set("⏸ Solving paused. Click Pause/Resume to continue.")
        else:
            self.start_time = time.time() - self.elapsed
            self.timer_running = True
            self.status_var.set("▶ Solving resumed…")

    # ── AI Solve ──────────────────────────────────────────────────────────────
    def ai_solve(self):
        if self.solving:
            return
        board = self._get_board()
        for r in range(9):
            for c in range(9):
                v = board[r][c]
                if v == 0:
                    continue
                board[r][c] = 0
                if not self.logic.is_valid(board, v, (r, c)):
                    messagebox.showerror("Error", "Board has conflicts. Fix them first.")
                    board[r][c] = v
                    return
                board[r][c] = v

        self.solving = True
        self._reset_timer()
        self.phase_var.set("Phase: Initialising…")
        self.status_var.set("AI is solving…")

        delay_map = {1: 0.06, 2: 0.015, 3: 0.003}
        delay = delay_map.get(self.speed_var.get(), 0.015)

        bt_count  = [0]
        ac3_count = [0]
        solve_board = copy.deepcopy(board)

        def step_callback(r, c, val, kind):
            while self.paused:
                time.sleep(0.1)
            if kind == "ac3":
                ac3_count[0] += 1
                self.cell_state[r][c] = "ac3"
            elif kind == "bt_place":
                bt_count[0] += 1
                self.cell_state[r][c] = "bt"
            elif kind == "bt_erase":
                self.cell_state[r][c] = ""
            self.cell_vals[r][c] = val
            self.root.after(0, self.refresh_cell, r, c)
            if kind == "ac3":
                self.root.after(0, self.phase_var.set, f"Phase: AC-3  (steps: {ac3_count[0]})")
            else:
                self.root.after(0, self.phase_var.set, f"Phase: Backtracking  (placements: {bt_count[0]})")

        def solve_thread():
            t0 = time.time()
            success = self.logic.solve_combined(solve_board, step_callback, delay)
            elapsed = time.time() - t0
            if success:
                for r in range(9):
                    for c in range(9):
                        self.cell_vals[r][c] = solve_board[r][c]
                        if self.cell_state[r][c] not in ("given",):
                            self.cell_state[r][c] = "ac3" if ac3_count[0] >= bt_count[0] else "bt"
                self.root.after(0, self.refresh_all)
                self._stop_timer()
                stats = (f"Solved in {elapsed:.2f}s\n"
                         f"AC-3 steps: {ac3_count[0]}\n"
                         f"BT placements: {bt_count[0]}")
                self.root.after(0, self.stats_var.set, stats)
                self.root.after(0, self.status_var.set, "✔ Puzzle solved!")
                self.root.after(0, self.phase_var.set, "Done ✔")
                self.root.after(0, lambda: messagebox.showinfo(
                    "Solved!", f"Solved in {elapsed:.2f}s\n"
                               f"AC-3: {ac3_count[0]} steps  |  Backtracking: {bt_count[0]} placements"))
            else:
                self._stop_timer()
                self.root.after(0, self.status_var.set, "✘ AI could not solve this puzzle.")
                self.root.after(0, self.phase_var.set, "Failed ✘")
                self.root.after(0, lambda: messagebox.showerror("Failed", "AI could not solve the puzzle."))
            self.solving = False

        threading.Thread(target=solve_thread, daemon=True).start()


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = SudokuGUI(root)
    root.mainloop()
