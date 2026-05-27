import tkinter as tk
from tkinter import font as tkfont
import winsound
import threading

WORK_MINUTES = 25
SHORT_BREAK_MINUTES = 5
LONG_BREAK_MINUTES = 15
LONG_BREAK_AFTER = 4

COLORS = {
    "work":        {"bg": "#27ae60", "fg": "#ffffff", "btn": "#1e8449"},
    "short_break": {"bg": "#2ecc71", "fg": "#ffffff", "btn": "#25a35a"},
    "long_break":  {"bg": "#1a7a44", "fg": "#ffffff", "btn": "#145e34"},
}

LABELS = {
    "work":        "专注时间",
    "short_break": "短暂休息",
    "long_break":  "长时休息",
}


class PomodoroApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("番茄钟")
        self.resizable(False, False)
        self.configure(bg=COLORS["work"]["bg"])

        self.mode = "work"
        self.pomodoros_done = 0
        self.running = False
        self.remaining = WORK_MINUTES * 60
        self._job = None

        self._build_ui()
        self._apply_mode()

    def _build_ui(self):
        pad = {"padx": 30, "pady": 10}

        self.mode_label = tk.Label(self, text="", font=("Segoe UI", 14),
                                   bg=COLORS["work"]["bg"], fg="#ffffff")
        self.mode_label.pack(pady=(30, 0))

        self.timer_label = tk.Label(self, text="25:00",
                                    font=("Segoe UI", 72, "bold"),
                                    bg=COLORS["work"]["bg"], fg="#ffffff")
        self.timer_label.pack()

        self.pomodoro_label = tk.Label(self, text="", font=("Segoe UI", 11),
                                       bg=COLORS["work"]["bg"], fg="#ffdddd")
        self.pomodoro_label.pack(pady=(0, 10))

        btn_frame = tk.Frame(self, bg=COLORS["work"]["bg"])
        btn_frame.pack(pady=(10, 30))

        btn_cfg = dict(font=("Segoe UI", 12, "bold"), relief="flat",
                       cursor="hand2", width=8, pady=8)

        self.start_btn = tk.Button(btn_frame, text="开始", command=self._toggle,
                                   **btn_cfg)
        self.start_btn.grid(row=0, column=0, padx=8)

        self.reset_btn = tk.Button(btn_frame, text="重置", command=self._reset,
                                   **btn_cfg)
        self.reset_btn.grid(row=0, column=1, padx=8)

        self.skip_btn = tk.Button(btn_frame, text="跳过", command=self._skip,
                                  **btn_cfg)
        self.skip_btn.grid(row=0, column=2, padx=8)

    def _apply_mode(self):
        c = COLORS[self.mode]
        self.configure(bg=c["bg"])
        for widget in (self.mode_label, self.timer_label,
                       self.pomodoro_label):
            widget.configure(bg=c["bg"])
        self.mode_label.configure(fg=c["fg"],
                                  text=LABELS[self.mode])
        for btn in (self.start_btn, self.reset_btn, self.skip_btn):
            btn.configure(bg=c["btn"], fg=c["fg"],
                          activebackground=c["bg"],
                          activeforeground=c["fg"])

        done = self.pomodoros_done
        dots = "🍅" * done if done else "—"
        self.pomodoro_label.configure(
            text=f"已完成 {done} 个番茄  {dots}"
        )

    def _update_display(self):
        m, s = divmod(self.remaining, 60)
        self.timer_label.configure(text=f"{m:02d}:{s:02d}")

    def _toggle(self):
        if self.running:
            self.running = False
            self.start_btn.configure(text="继续")
            if self._job:
                self.after_cancel(self._job)
        else:
            self.running = True
            self.start_btn.configure(text="暂停")
            self._tick()

    def _tick(self):
        if not self.running:
            return
        if self.remaining > 0:
            self.remaining -= 1
            self._update_display()
            self._job = self.after(1000, self._tick)
        else:
            self.running = False
            self._on_complete()

    def _on_complete(self):
        threading.Thread(target=self._beep, daemon=True).start()
        if self.mode == "work":
            self.pomodoros_done += 1
            if self.pomodoros_done % LONG_BREAK_AFTER == 0:
                self._set_mode("long_break")
            else:
                self._set_mode("short_break")
        else:
            self._set_mode("work")

    def _beep(self):
        for _ in range(3):
            winsound.Beep(880, 200)
            winsound.Beep(660, 200)

    def _set_mode(self, mode):
        self.mode = mode
        durations = {
            "work": WORK_MINUTES,
            "short_break": SHORT_BREAK_MINUTES,
            "long_break": LONG_BREAK_MINUTES,
        }
        self.remaining = durations[mode] * 60
        self.start_btn.configure(text="开始")
        self._update_display()
        self._apply_mode()

    def _reset(self):
        if self._job:
            self.after_cancel(self._job)
        self.running = False
        durations = {
            "work": WORK_MINUTES,
            "short_break": SHORT_BREAK_MINUTES,
            "long_break": LONG_BREAK_MINUTES,
        }
        self.remaining = durations[self.mode] * 60
        self.start_btn.configure(text="开始")
        self._update_display()

    def _skip(self):
        if self._job:
            self.after_cancel(self._job)
        self.running = False
        self._on_complete()


if __name__ == "__main__":
    app = PomodoroApp()
    app.mainloop()
