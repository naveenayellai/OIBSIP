import secrets
import string
import tkinter as tk
from tkinter import ttk, messagebox
import datetime

# ── Optional clipboard support ───────────────────────────────────────────────
try:
    import pyperclip
    CLIP_AVAILABLE = True
except ImportError:
    CLIP_AVAILABLE = False

# ── Ambiguous characters that look similar ───────────────────────────────────
AMBIGUOUS = set("0Ol1I|`")

# ── Colour palette ────────────────────────────────────────────────────────────
C = {
    "bg":          "#0f172a",
    "card":        "#1e293b",
    "card2":       "#162032",
    "border":      "#334155",
    "accent":      "#6366f1",
    "accent_h":    "#4f46e5",
    "success":     "#22c55e",
    "success_h":   "#16a34a",
    "danger":      "#ef4444",
    "warning":     "#f59e0b",
    "txt":         "#f8fafc",
    "muted":       "#94a3b8",
    "weak":        "#ef4444",
    "medium":      "#f59e0b",
    "strong":      "#22c55e",
    "very_strong": "#06b6d4",
    # Strength bar fill colours
    "bar_empty":   "#1e293b",
}


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _lerp_color(c1, c2, t):
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


# ════════════════════════════════════════════════════════════════════════════
#  PASSWORD ENGINE
# ════════════════════════════════════════════════════════════════════════════
def build_charset(use_upper, use_lower, use_digits, use_symbols, exclude_ambiguous):
    pools = []
    if use_upper:
        p = string.ascii_uppercase
        if exclude_ambiguous:
            p = "".join(c for c in p if c not in AMBIGUOUS)
        pools.append(p)
    if use_lower:
        p = string.ascii_lowercase
        if exclude_ambiguous:
            p = "".join(c for c in p if c not in AMBIGUOUS)
        pools.append(p)
    if use_digits:
        p = string.digits
        if exclude_ambiguous:
            p = "".join(c for c in p if c not in AMBIGUOUS)
        pools.append(p)
    if use_symbols:
        p = string.punctuation
        if exclude_ambiguous:
            p = "".join(c for c in p if c not in AMBIGUOUS)
        pools.append(p)
    return pools


def generate_password(length, pools):
    """
    Guarantees at least one character from each selected pool,
    fills the rest randomly, then shuffles using secrets.
    """
    if not pools:
        raise ValueError("Select at least one character type.")
    if length < len(pools):
        raise ValueError(f"Length must be at least {len(pools)} for the selected types.")

    full_pool = "".join(pools)
    # Guarantee one from each pool
    password_chars = [secrets.choice(p) for p in pools]
    # Fill remainder
    password_chars += [secrets.choice(full_pool) for _ in range(length - len(pools))]
    # Cryptographically-safe shuffle
    for i in range(len(password_chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        password_chars[i], password_chars[j] = password_chars[j], password_chars[i]
    return "".join(password_chars)


def score_password(pw, pools):
    """Returns (score 0-100, label, colour)."""
    length = len(pw)
    diversity = len(pools)

    # Length score  (0-50)
    length_score = min(50, (length - 8) * 2.5 + 10) if length >= 8 else 0

    # Diversity score (0-30)
    diversity_score = diversity * 7.5

    # Entropy bonus (0-20) – penalise repeated chars
    unique_ratio = len(set(pw)) / length if length else 0
    entropy_score = unique_ratio * 20

    total = int(length_score + diversity_score + entropy_score)
    total = max(0, min(100, total))

    if total < 35:
        return total, "Weak 🔴", C["weak"]
    elif total < 60:
        return total, "Medium 🟡", C["medium"]
    elif total < 80:
        return total, "Strong 🟢", C["strong"]
    else:
        return total, "Very Strong 💎", C["very_strong"]


# ════════════════════════════════════════════════════════════════════════════
#  GUI
# ════════════════════════════════════════════════════════════════════════════
class PasswordGeneratorApp:
    HISTORY_LIMIT = 5

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔐 SecureGen  —  Random Password Generator  |  Oasis Infobyte")
        self.root.configure(bg=C["bg"])
        self.root.resizable(True, True)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        w, h = 760, 680
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

        # State variables
        self.length_var       = tk.IntVar(value=16)
        self.use_upper        = tk.BooleanVar(value=True)
        self.use_lower        = tk.BooleanVar(value=True)
        self.use_digits       = tk.BooleanVar(value=True)
        self.use_symbols      = tk.BooleanVar(value=False)
        self.exclude_ambig    = tk.BooleanVar(value=False)
        self.auto_copy        = tk.BooleanVar(value=True)
        self.current_password = tk.StringVar(value="")
        self.history          = []   # list of (password, timestamp)

        self._build_ui()

    # ── Helpers ──────────────────────────────────────────────────────────────
    def _label(self, parent, text, font=None, fg=None, **kw):
        return tk.Label(parent, text=text,
                        font=font or ("Segoe UI", 10),
                        bg=kw.pop("bg", C["card"]),
                        fg=fg or C["txt"], **kw)

    def _btn(self, parent, text, cmd, bg, hbg, fg=None, font=None, **kw):
        b = tk.Button(parent, text=text, command=cmd,
                      font=font or ("Segoe UI", 10, "bold"),
                      bg=bg, fg=fg or C["txt"],
                      activebackground=hbg, activeforeground=C["txt"],
                      bd=0, relief="flat", cursor="hand2", **kw)
        b.bind("<Enter>", lambda e: b.config(bg=hbg))
        b.bind("<Leave>", lambda e: b.config(bg=bg))
        return b

    def _card(self, parent, **kw):
        return tk.Frame(parent, bg=C["card"],
                        highlightbackground=C["border"],
                        highlightthickness=1, **kw)

    def _checkbox(self, parent, text, var, cmd=None):
        cb = tk.Checkbutton(
            parent, text=text, variable=var,
            command=cmd or self._on_settings_change,
            bg=C["card"], fg=C["txt"],
            activebackground=C["card"], activeforeground=C["txt"],
            selectcolor=C["accent"],
            font=("Segoe UI", 10), bd=0
        )
        return cb

    # ── UI Construction ───────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_titlebar()
        body = tk.Frame(self.root, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=18, pady=10)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(1, weight=1)

        self._build_controls(body)
        self._build_output(body)
        self._build_history(body)

    def _build_titlebar(self):
        bar = tk.Frame(self.root, bg=C["card"], height=52)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        tk.Label(bar, text="🔐  SECUREGEN",
                 font=("Segoe UI", 15, "bold"),
                 bg=C["card"], fg=C["accent"]).pack(side="left", padx=18)
        tk.Label(bar, text="Cryptographically Secure Password Generator  —  Oasis Infobyte",
                 font=("Segoe UI", 9), bg=C["card"], fg=C["muted"]).pack(side="left")
        tk.Label(bar, text="🔒  secrets module",
                 font=("Segoe UI", 9, "bold"), bg=C["card"], fg=C["success"]).pack(side="right", padx=18)

    def _build_controls(self, parent):
        card = self._card(parent)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 10))

        # ── Length ─────────────────────────────────────────────────────────
        tk.Label(card, text="  ⚙  CONFIGURATION", font=("Segoe UI", 10, "bold"),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w", pady=(10, 6))

        length_row = tk.Frame(card, bg=C["card"])
        length_row.pack(fill="x", padx=14, pady=(0, 6))

        tk.Label(length_row, text="Length:", font=("Segoe UI", 10),
                 bg=C["card"], fg=C["txt"]).pack(side="left")

        self.length_spin = tk.Spinbox(
            length_row, from_=4, to=128, textvariable=self.length_var,
            width=5, font=("Segoe UI", 11, "bold"),
            bg=C["card2"], fg=C["accent"],
            insertbackground=C["txt"],
            buttonbackground=C["border"],
            relief="flat", bd=1,
            command=self._on_settings_change
        )
        self.length_spin.pack(side="left", padx=(8, 16))
        self.length_spin.bind("<KeyRelease>", lambda e: self._on_settings_change())

        self.length_slider = tk.Scale(
            length_row, from_=4, to=128, orient="horizontal",
            variable=self.length_var,
            command=lambda v: self._on_settings_change(),
            bg=C["card"], fg=C["txt"],
            troughcolor=C["border"],
            activebackground=C["accent"],
            highlightthickness=0, bd=0, length=220
        )
        self.length_slider.pack(side="left")

        # ── Character types ────────────────────────────────────────────────
        sep = tk.Frame(card, bg=C["border"], height=1)
        sep.pack(fill="x", padx=14, pady=8)

        tk.Label(card, text="  Character Types", font=("Segoe UI", 9, "bold"),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w", padx=14)

        types_grid = tk.Frame(card, bg=C["card"])
        types_grid.pack(fill="x", padx=14, pady=6)

        cb_data = [
            ("🔠  Uppercase  (A–Z)",  self.use_upper),
            ("🔡  Lowercase  (a–z)",  self.use_lower),
            ("🔢  Digits  (0–9)",     self.use_digits),
            ("🔣  Symbols  (!@#…)",   self.use_symbols),
        ]
        for i, (lbl, var) in enumerate(cb_data):
            row, col = divmod(i, 2)
            self._checkbox(types_grid, lbl, var).grid(
                row=row, column=col, sticky="w", padx=8, pady=4)

        sep2 = tk.Frame(card, bg=C["border"], height=1)
        sep2.pack(fill="x", padx=14, pady=8)

        tk.Label(card, text="  Options", font=("Segoe UI", 9, "bold"),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w", padx=14)

        opts = tk.Frame(card, bg=C["card"])
        opts.pack(fill="x", padx=14, pady=6)
        self._checkbox(opts, "🚫  Exclude ambiguous chars  (0, O, l, 1, |…)",
                       self.exclude_ambig).pack(anchor="w", pady=2)
        self._checkbox(opts, "📋  Auto-copy on generate",
                       self.auto_copy).pack(anchor="w", pady=2)

        # ── Generate button ────────────────────────────────────────────────
        sep3 = tk.Frame(card, bg=C["border"], height=1)
        sep3.pack(fill="x", padx=14, pady=10)

        self._btn(card, "⚡  Generate Password", self._generate,
                  C["accent"], C["accent_h"],
                  font=("Segoe UI", 12, "bold")).pack(
            fill="x", padx=14, pady=(0, 14), ipady=10)

    def _build_output(self, parent):
        card = self._card(parent)
        card.grid(row=0, column=1, sticky="nsew", pady=(0, 10))

        tk.Label(card, text="  🔑  GENERATED PASSWORD",
                 font=("Segoe UI", 10, "bold"),
                 bg=C["card"], fg=C["muted"]).pack(anchor="w", pady=(10, 6))

        # Password display box
        pw_frame = tk.Frame(card, bg=C["card2"],
                            highlightbackground=C["accent"],
                            highlightthickness=1)
        pw_frame.pack(fill="x", padx=14, pady=(0, 10))

        self.pw_label = tk.Label(
            pw_frame, textvariable=self.current_password,
            font=("Consolas", 14, "bold"),
            bg=C["card2"], fg=C["success"],
            wraplength=300, justify="center",
            padx=12, pady=14
        )
        self.pw_label.pack(fill="x")

        # Action buttons row
        btn_row = tk.Frame(card, bg=C["card"])
        btn_row.pack(fill="x", padx=14, pady=(0, 12))
        btn_row.columnconfigure(0, weight=1)
        btn_row.columnconfigure(1, weight=1)

        self.copy_btn = self._btn(btn_row, "📋  Copy", self._copy_password,
                                  C["success"], C["success_h"],
                                  font=("Segoe UI", 10, "bold"))
        self.copy_btn.grid(row=0, column=0, sticky="ew", ipadx=4, ipady=6, padx=(0, 4))

        self._btn(btn_row, "🔄  Regenerate", self._generate,
                  C["border"], "#475569",
                  font=("Segoe UI", 10, "bold")).grid(
            row=0, column=1, sticky="ew", ipadx=4, ipady=6)

        # ── Strength Indicator ─────────────────────────────────────────────
        sep = tk.Frame(card, bg=C["border"], height=1)
        sep.pack(fill="x", padx=14, pady=6)

        tk.Label(card, text="  Password Strength",
                 font=("Segoe UI", 9, "bold"), bg=C["card"], fg=C["muted"]).pack(anchor="w", padx=14)

        bar_outer = tk.Frame(card, bg=C["border"], height=18)
        bar_outer.pack(fill="x", padx=14, pady=6)
        bar_outer.pack_propagate(False)

        self.strength_bar = tk.Frame(bar_outer, bg=C["weak"], width=0, height=18)
        self.strength_bar.place(x=0, y=0, relheight=1)

        strength_row = tk.Frame(card, bg=C["card"])
        strength_row.pack(fill="x", padx=14)

        self.strength_label = tk.Label(
            strength_row, text="—",
            font=("Segoe UI", 11, "bold"),
            bg=C["card"], fg=C["muted"]
        )
        self.strength_label.pack(side="left")

        self.score_label = tk.Label(
            strength_row, text="",
            font=("Segoe UI", 9),
            bg=C["card"], fg=C["muted"]
        )
        self.score_label.pack(side="right")

        # Length info
        self.info_label = tk.Label(
            card, text="Configure options above and click Generate.",
            font=("Segoe UI", 9), bg=C["card"], fg=C["muted"],
            wraplength=280, justify="left"
        )
        self.info_label.pack(anchor="w", padx=14, pady=(8, 14))

        # Bar reference frame (to measure width)
        self._bar_outer = bar_outer

    def _build_history(self, parent):
        card = self._card(parent)
        card.grid(row=1, column=0, columnspan=2, sticky="nsew")

        header = tk.Frame(card, bg=C["card"])
        header.pack(fill="x", padx=14, pady=(10, 6))
        tk.Label(header, text="  📜  SESSION HISTORY  (last 5 — never saved to disk)",
                 font=("Segoe UI", 10, "bold"), bg=C["card"], fg=C["muted"]).pack(side="left")
        self._btn(header, "🗑  Clear", self._clear_history,
                  C["danger"], "#dc2626",
                  font=("Segoe UI", 9, "bold")).pack(side="right", ipadx=8, ipady=2)

        # Table headers
        cols = tk.Frame(card, bg=C["card2"])
        cols.pack(fill="x", padx=14)
        for txt, w in [("#", 3), ("Password", 48), ("Length", 7), ("Strength", 14), ("Time", 10)]:
            tk.Label(cols, text=txt, font=("Segoe UI", 9, "bold"),
                     bg=C["card2"], fg=C["muted"],
                     width=w, anchor="w").pack(side="left", padx=4, pady=4)

        self.history_frame = tk.Frame(card, bg=C["card"])
        self.history_frame.pack(fill="both", expand=True, padx=14, pady=(4, 14))

    # ── Logic ─────────────────────────────────────────────────────────────────
    def _get_pools(self):
        return build_charset(
            self.use_upper.get(),
            self.use_lower.get(),
            self.use_digits.get(),
            self.use_symbols.get(),
            self.exclude_ambig.get()
        )

    def _validate(self):
        pools = self._get_pools()
        if not pools:
            messagebox.showwarning("⚠ No Character Types",
                                   "Please select at least one character type.")
            return None, None

        try:
            length = int(self.length_var.get())
        except ValueError:
            messagebox.showwarning("⚠ Invalid Length", "Enter a valid numeric length.")
            return None, None

        if length < 8:
            messagebox.showwarning("⚠ Length Too Short",
                                   "Minimum password length is 8 characters.")
            self.length_var.set(8)
            return None, None

        if length < len(pools):
            messagebox.showwarning("⚠ Length Conflict",
                                   f"Length must be at least {len(pools)} to fit all selected types.")
            return None, None

        return length, pools

    def _generate(self):
        length, pools = self._validate()
        if length is None:
            return

        pw = generate_password(length, pools)
        self.current_password.set(pw)

        # Strength
        score, label, colour = score_password(pw, pools)
        self._update_strength(score, label, colour)

        # Info line
        types_used = sum([
            self.use_upper.get(), self.use_lower.get(),
            self.use_digits.get(), self.use_symbols.get()
        ])
        active_types = []
        if self.use_upper.get():   active_types.append("Uppercase")
        if self.use_lower.get():   active_types.append("Lowercase")
        if self.use_digits.get():  active_types.append("Digits")
        if self.use_symbols.get(): active_types.append("Symbols")
        excl = " · Ambiguous excluded" if self.exclude_ambig.get() else ""
        self.info_label.config(
            text=f"{length} chars · {', '.join(active_types)}{excl}",
            fg=C["muted"]
        )

        # Auto-copy
        if self.auto_copy.get() and CLIP_AVAILABLE:
            pyperclip.copy(pw)
            self.copy_btn.config(text="✅  Copied!")
            self.root.after(1500, lambda: self.copy_btn.config(text="📋  Copy"))

        # History
        self._add_history(pw, label, colour)

    def _update_strength(self, score, label, colour):
        self.strength_label.config(text=label, fg=colour)
        self.score_label.config(text=f"Score: {score}/100", fg=colour)

        self.root.update_idletasks()
        total_width = self._bar_outer.winfo_width()
        fill_width = max(6, int(total_width * score / 100))
        self.strength_bar.place(x=0, y=0, width=fill_width, relheight=1)
        self.strength_bar.config(bg=colour)

    def _copy_password(self):
        pw = self.current_password.get()
        if not pw:
            messagebox.showinfo("Nothing to Copy", "Generate a password first.")
            return
        if CLIP_AVAILABLE:
            pyperclip.copy(pw)
            self.copy_btn.config(text="✅  Copied!")
            self.root.after(1500, lambda: self.copy_btn.config(text="📋  Copy"))
        else:
            # Fallback: use tkinter clipboard
            self.root.clipboard_clear()
            self.root.clipboard_append(pw)
            self.root.update()
            self.copy_btn.config(text="✅  Copied!")
            self.root.after(1500, lambda: self.copy_btn.config(text="📋  Copy"))

    def _add_history(self, pw, strength_label, colour):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.history.insert(0, (pw, len(pw), strength_label, colour, ts))
        if len(self.history) > self.HISTORY_LIMIT:
            self.history = self.history[:self.HISTORY_LIMIT]
        self._redraw_history()

    def _redraw_history(self):
        for widget in self.history_frame.winfo_children():
            widget.destroy()

        if not self.history:
            tk.Label(self.history_frame, text="No passwords generated yet.",
                     font=("Segoe UI", 9, "italic"), bg=C["card"], fg=C["muted"]).pack(pady=10)
            return

        row_colours = [C["card"], C["card2"]]
        for idx, (pw, length, s_lbl, s_col, ts) in enumerate(self.history):
            row_bg = row_colours[idx % 2]
            row = tk.Frame(self.history_frame, bg=row_bg)
            row.pack(fill="x", pady=1)

            num_lbl = tk.Label(row, text=f" {idx+1}", width=3,
                               font=("Segoe UI", 9), bg=row_bg, fg=C["muted"], anchor="w")
            num_lbl.pack(side="left", padx=4, pady=6)

            pw_lbl = tk.Label(row, text=pw, width=48,
                              font=("Consolas", 9, "bold"), bg=row_bg, fg=C["success"], anchor="w")
            pw_lbl.pack(side="left", padx=4)

            len_lbl = tk.Label(row, text=str(length), width=7,
                               font=("Segoe UI", 9), bg=row_bg, fg=C["muted"], anchor="w")
            len_lbl.pack(side="left", padx=4)

            str_lbl = tk.Label(row, text=s_lbl, width=14,
                               font=("Segoe UI", 9, "bold"), bg=row_bg, fg=s_col, anchor="w")
            str_lbl.pack(side="left", padx=4)

            time_lbl = tk.Label(row, text=ts, width=10,
                                font=("Segoe UI", 9), bg=row_bg, fg=C["muted"], anchor="w")
            time_lbl.pack(side="left", padx=4)

            # Copy button per row
            def _copy_row(p=pw):
                if CLIP_AVAILABLE:
                    pyperclip.copy(p)
                else:
                    self.root.clipboard_clear()
                    self.root.clipboard_append(p)
                    self.root.update()

            cb = self._btn(row, "📋", _copy_row, C["border"], C["accent"],
                           font=("Segoe UI", 8))
            cb.pack(side="right", padx=6, pady=4, ipadx=2)

    def _clear_history(self):
        self.history.clear()
        self._redraw_history()

    def _on_settings_change(self):
        """Live-update strength preview if a password is already shown."""
        pw = self.current_password.get()
        if pw:
            pools = self._get_pools()
            if pools:
                score, label, colour = score_password(pw, pools)
                self._update_strength(score, label, colour)

    # ── Run ───────────────────────────────────────────────────────────────────
    def run(self):
        self._redraw_history()
        self.root.mainloop()


# ── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = PasswordGeneratorApp()
    app.run()
