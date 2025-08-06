import tkinter as tk
from tkinter import ttk
import threading
import math
import winsound
from plyer import notification

class PomodoroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pomodoro Timer")

        # --- Variables ---
        self.work_var = tk.IntVar(value=25)
        self.rest_var = tk.IntVar(value=5)
        self.time_left = 0
        self.total_time = 0
        self.running = False
        self.paused = False
        self.on_break = False
        self.sound_on = True

        # --- Dropdown Menus ---
        tk.Label(root, text="Work (min):").pack()
        ttk.Combobox(root, textvariable=self.work_var,
                     values=[5, 10, 15, 20, 25, 30], width=5).pack()

        tk.Label(root, text="Rest (min):").pack()
        ttk.Combobox(root, textvariable=self.rest_var,
                     values=[5, 10, 15], width=5).pack()

        # --- Timer Display ---
        self.timer_label = tk.Label(root, text="00:00", font=("Helvetica", 40))
        self.timer_label.pack(pady=10)

        self.status_label = tk.Label(root, text="Ready", font=("Helvetica", 14))
        self.status_label.pack(pady=5)

        # --- Canvas for Circular Progress ---
        self.canvas_size = 200
        self.canvas = tk.Canvas(root, width=self.canvas_size, height=self.canvas_size, bg="white")
        self.canvas.pack(pady=10)
        self.arc = self.canvas.create_arc(10, 10, 190, 190, start=90, extent=0, fill="green")

        # --- Buttons Frame ---
        btn_frame = tk.Frame(root)
        btn_frame.pack()

        # Play/Pause button
        self.play_pause_btn = tk.Button(btn_frame, text="▶", font=("Helvetica", 20), width=3, command=self.toggle_timer)
        self.play_pause_btn.grid(row=0, column=0, padx=5)

        # Stop/Reset button
        self.stop_btn = tk.Button(btn_frame, text="⏹", font=("Helvetica", 20), width=3, command=self.reset_timer)
        self.stop_btn.grid(row=0, column=1, padx=5)


    # --- Button Functions ---
    def toggle_timer(self):
        if not self.running:
            self.start_timer()
        else:
            self.paused = not self.paused
            self.play_pause_btn.config(text="▶" if self.paused else "⏸")

    def start_timer(self):
        self.running = True
        self.paused = False
        self.on_break = False
        self.time_left = self.work_var.get() * 60
        self.total_time = self.time_left
        self.status_label.config(text="Work Time")
        self.play_pause_btn.config(text="⏸")
        self.countdown()

    def countdown(self):
        if self.running:
            if not self.paused:
                if self.time_left > 0:
                    mins, secs = divmod(self.time_left, 60)
                    self.timer_label.config(text=f"{mins:02}:{secs:02}")
                    self.update_progress()

                    self.time_left -= 1
                    self.root.after(1000, self.countdown)
                else:
                    # Timer finished - single beep
                    self.play_beep()

                    if self.on_break:
                        self.notify("Break over! Get back to work.")
                    else:
                        self.notify("Good job! Now rest.")

                    # Switch between work and break
                    self.on_break = not self.on_break
                    if self.on_break:
                        self.time_left = self.rest_var.get() * 60
                        self.total_time = self.time_left
                        self.status_label.config(text="Break Time")
                        self.canvas.itemconfig(self.arc, fill="blue")
                    else:
                        self.time_left = self.work_var.get() * 60
                        self.total_time = self.time_left
                        self.status_label.config(text="Work Time")
                        self.canvas.itemconfig(self.arc, fill="green")

                    self.countdown()
            else:
                self.root.after(500, self.countdown)

    def reset_timer(self):
        self.running = False
        self.paused = False
        self.time_left = 0
        self.timer_label.config(text="00:00")
        self.status_label.config(text="Ready")
        self.play_pause_btn.config(text="▶")
        self.canvas.itemconfig(self.arc, extent=0)


    # --- Single Beep at End ---
    def play_beep(self):
        if self.sound_on:
            threading.Thread(
                target=lambda: winsound.Beep(1000, 400),  # 1kHz, 0.4 sec
                daemon=True
            ).start()

    def notify(self, message):
        notification.notify(
            title="Pomodoro Timer",
            message=message,
            timeout=5
        )

    # --- Progress Circle ---
    def update_progress(self):
        if self.total_time > 0:
            progress = (self.total_time - self.time_left) / self.total_time
            angle = progress * -360
            self.canvas.itemconfig(self.arc, extent=angle)

# Run App
root = tk.Tk()
app = PomodoroApp(root)
root.mainloop()
