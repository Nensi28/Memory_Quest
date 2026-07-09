import random
import time
import tkinter as tk
from tkinter import messagebox

THEMES = [
    ("#0b1020", "#0f172a", "#0f1c72"),  # deep navy -> teal reveal
    ("#1b1227", "#3b0764", "#ff7ab6"),  # dark purple -> pink reveal
    ("#041625", "#064e3b", "#f59e0b"),  # dark teal -> amber reveal
    ("#0f172a", "#0ea5e9", "#7c3aed"),  # navy -> cyan card, violet reveal
    ("#231f20", "#ef4444", "#fbbf24"),  # charcoal -> red card, yellow reveal
]

SHAPES = list("★◆●▲■♣♥♠♦☀☁☂☕♫✿✈⚡✓∞")
NUMBERS = list("0123456789")
LETTERS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
EMOJIS = list("😀😁😂😃😎🎉🎯🏆🌟✨🔥🍀🎈🍎🍩🍪🥇🥳🌸💌🌹🌼💓💘❤️‍🔥💙🌊🌈🫧")


def text_color(bg_hex):
    h = bg_hex.lstrip("#")
    if len(h) != 6:
        return "white"
    r = int(h[0:2], 16)
    g = int(h[2:4], 16)
    b = int(h[4:6], 16)
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return "black" if luminance > 186 else "white"


class MemoryQuest:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Quest - 100 Levels Edition")
        self.root.geometry("900x950")

        self.level = 1
        self.max_level = 100
        self.first_card = None
        self.second_card = None
        self.locked = False
        self.moves = 0
        self.start_time = None
        self.hide_delay = 0
        self.timer_id = None
        pass

        self.top = tk.Frame(root)
        self.top.pack(fill="x", padx=15, pady=10)

        self.level_label = tk.Label(self.top, font=("Segoe UI", 13, "bold"))
        self.level_label.pack(side="left")

        self.moves_label = tk.Label(self.top, font=("Segoe UI", 13, "bold"))
        self.moves_label.pack(side="left", padx=20)

        self.time_label = tk.Label(self.top, font=("Segoe UI", 13, "bold"))
        self.time_label.pack(side="right")

        self.info_label = tk.Label(root, font=("Segoe UI", 11))
        self.info_label.pack()

        self.board = tk.Frame(root)
        self.board.pack(pady=20)

        self.bottom = tk.Frame(root)
        self.bottom.pack(fill="x", padx=15, pady=10)

        tk.Button(
            self.bottom,
            text="Restart",
            command=self.start_level,
            bg="#2563eb",
            fg="white",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        tk.Button(
            self.bottom,
            text="Quit",
            command=root.destroy,
            bg="#dc2626",
            fg="white",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="right")

        self.start_level()

    def get_level_config(self):
        grid_pattern = [2, 4, 4, 6, 6, 8, 8, 10]
        grid = grid_pattern[(self.level - 1) % len(grid_pattern)]

        if self.level % 10 == 0:
            grid = min(grid + 2, 10)

        hide_delay = max(250, 900 - (self.level * 5))
        theme = THEMES[(self.level // 5) % len(THEMES)]
        return grid, hide_delay, theme

    def get_symbols_for_level(self, pairs):
        mode = (self.level - 1) % 5
        if mode == 0:
            pool = SHAPES
        elif mode == 1:
            pool = NUMBERS
        elif mode == 2:
            pool = LETTERS
        elif mode == 3:
            pool = EMOJIS
        else:
            pool = SHAPES + NUMBERS + LETTERS + EMOJIS

        # Ensure enough unique symbols
        if len(pool) < pairs:
            times = (pairs // len(pool)) + 1
            pool = (pool * times)[: pairs]

        return pool[:pairs]

    def apply_theme(self, theme):
        bg, card, reveal = theme

        # Window background stays white; cards use theme colors
        self.root.configure(bg="white")
        self.top.configure(bg="white")
        self.board.configure(bg="white")
        # bottom frame exists as self.bottom
        try:
            self.bottom.configure(bg="white")
        except Exception:
            pass

        # Labels use dark text on white background for readability
        for widget in [self.level_label, self.moves_label, self.time_label, self.info_label]:
            widget.configure(bg="white", fg="#0b1020")

        self.card_color = card
        self.reveal_color = reveal
        self.card_text_color = text_color(self.card_color)
        self.reveal_text_color = text_color(self.reveal_color)

    def start_level(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)

        grid, self.hide_delay, theme = self.get_level_config()
        self.apply_theme(theme)

        for widget in self.board.winfo_children():
            widget.destroy()

        self.first_card = None
        self.second_card = None
        self.locked = False
        self.moves = 0

        total_cards = grid * grid
        pairs = total_cards // 2

        symbols = self.get_symbols_for_level(pairs)
        values = symbols * 2
        random.shuffle(values)

        self.values = values
        self.revealed = [False] * total_cards
        self.buttons = []

        idx = 0
        for r in range(grid):
            for c in range(grid):
                btn = tk.Button(
                    self.board,
                    text="?",
                    width=4,
                    height=2,
                    font=("Segoe UI", 18, "bold"),
                    bg=self.card_color,
                    fg=self.card_text_color,
                    command=lambda i=idx: self.flip_card(i),
                )
                btn.grid(row=r, column=c, padx=8, pady=8)
                self.buttons.append(btn)
                idx += 1

        self.level_label.config(text=f"Level: {self.level}/100")
        self.moves_label.config(text="Moves: 0")
        self.info_label.config(
            text=f"Grid: {grid}x{grid} | Pairs: {pairs} | Hide Delay: {self.hide_delay}ms"
        )

        self.start_time = time.time()
        self.update_timer()

    def update_timer(self):
        elapsed = int(time.time() - self.start_time)
        self.time_label.config(text=f"Time: {elapsed}s")
        self.timer_id = self.root.after(1000, self.update_timer)

    def flip_card(self, index):
        if self.locked or self.revealed[index]:
            return

        # Prevent matching the same card on double-click
        if self.first_card is not None and index == self.first_card:
            return

        # Animate reveal then handle match logic in callback
        self.animate_reveal(index, lambda: self._after_reveal(index))

    def _after_reveal(self, index):
        if self.first_card is None:
            self.first_card = index
        else:
            self.second_card = index
            self.moves += 1
            self.moves_label.config(text=f"Moves: {self.moves}")
            self.check_match()

    def animate_reveal(self, index, callback=None):
        # simple two-step flip: blank -> show symbol
        btn = self.buttons[index]
        # briefly show blank/back color to simulate flip
        btn.config(text="", image="", bg=self.card_color)

        def show():
            val = self.values[index]
            btn.config(text=val, bg=self.reveal_color, fg=self.reveal_text_color)
            if callback:
                callback()

        # delay slightly to give flip effect
        self.root.after(120, show)

    def check_match(self):
        a, b = self.first_card, self.second_card

        if a is None or b is None:
            return

        if self.values[a] == self.values[b]:
            self.revealed[a] = True
            self.revealed[b] = True
            self.buttons[a].config(bg="#16a34a", fg="white")
            self.buttons[b].config(bg="#16a34a", fg="white")
            self.first_card = None
            self.second_card = None

            if all(self.revealed):
                self.complete_level()
        else:
            self.locked = True
            self.root.after(self.hide_delay, self.hide_cards)

    def hide_cards(self):
        a, b = self.first_card, self.second_card
        if a is not None and b is not None:
            # animate hide: briefly clear then show back-face
            self.buttons[a].config(text="", image="", bg=self.card_color)
            self.buttons[b].config(text="", image="", bg=self.card_color)

            def back():
                self.buttons[a].config(text="?", bg=self.card_color, fg=self.card_text_color)
                self.buttons[b].config(text="?", bg=self.card_color, fg=self.card_text_color)

            self.root.after(120, back)
        self.first_card = None
        self.second_card = None
        self.locked = False

    def complete_level(self):
        elapsed = round(time.time() - self.start_time, 2)
        self.show_completion_popup(elapsed)

    def show_completion_popup(self, elapsed):
        popup = tk.Toplevel(self.root)
        popup.transient(self.root)
        popup.grab_set()
        popup.title("Level Complete")

        theme = THEMES[(self.level // 5) % len(THEMES)]
        bg = theme[0]
        popup.configure(bg=bg)

        msg = tk.Label(
            popup,
            text=f"🎉 Level {self.level} Complete! 🎉",
            font=("Segoe UI", 18, "bold"),
            bg=bg,
            fg="white",
            pady=10,
        )
        msg.pack()

        info = tk.Label(
            popup,
            text=f"Time: {elapsed}s\nMoves: {self.moves}",
            font=("Segoe UI", 12),
            bg=bg,
            fg="white",
            pady=10,
        )
        info.pack()

        btn_frame = tk.Frame(popup, bg=bg)
        btn_frame.pack(pady=10)

        def next_level():
            popup.destroy()
            if self.level < self.max_level:
                self.level += 1
                self.start_level()

        def go_home():
            popup.destroy()
            self.root.destroy()

        tk.Button(
            btn_frame,
            text="Next Level",
            command=next_level,
            bg="#10b981",
            fg="white",
            width=12,
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left", padx=8)

        tk.Button(
            btn_frame,
            text="Home",
            command=go_home,
            bg="#ef4444",
            fg="white",
            width=12,
            font=("Segoe UI", 11, "bold"),
        ).pack(side="right", padx=8)


if __name__ == "__main__":
    root = tk.Tk()
    MemoryQuest(root)
    root.mainloop()