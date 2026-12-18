"""Small always-on-top floating orb. Click = open HUD, right-click = hide orb."""
import math
import threading
import time
import webbrowser

import config
import hud

SPEED = {"idle": (22, 1.5, 0.8), "listening": (26, 3, 2.5), "thinking": (22, 2, 8), "speaking": (28, 8, 6)}


def start():
    threading.Thread(target=_run, daemon=True).start()


def _run():
    try:
        import tkinter as tk
        root = tk.Tk()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.config(bg="black")
        try:
            root.attributes("-transparentcolor", "black")
        except tk.TclError:
            pass
        size = 120
        root.geometry(f"{size}x{size}+{root.winfo_screenwidth() - size - 30}+{root.winfo_screenheight() - size - 80}")
        cv = tk.Canvas(root, width=size, height=size, bg="black", highlightthickness=0)
        cv.pack()
        url = f"http://127.0.0.1:{config.HUD_PORT}"
        cv.bind("<Button-1>", lambda e: webbrowser.open(url))
        cv.bind("<Button-3>", lambda e: root.destroy())

        def tick():
            base, amp, spd = SPEED.get(hud._state["state"], SPEED["idle"])
            r = base + amp * math.sin(time.time() * spd)
            c = size / 2
            cv.delete("all")
            for i, col in enumerate(("#003d1a", "#00a844", "#00ff66")):
                rr = r + 6 - i * 6
                cv.create_oval(c - rr, c - rr, c + rr, c + rr, fill=col, outline="")
            a = (time.time() * 70) % 360
            cv.create_arc(c - r - 14, c - r - 14, c + r + 14, c + r + 14, start=a, extent=100, style="arc", outline="#00ff66", width=3)
            cv.create_arc(c - r - 14, c - r - 14, c + r + 14, c + r + 14, start=a + 180, extent=60, style="arc", outline="#00a844", width=2)
            root.after(33, tick)

        tick()
        root.mainloop()
    except Exception as e:
        print(f"(Orb unavailable: {e})")
