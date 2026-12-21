import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("ULTRON - Voice Recognition")
root.geometry("800x500")
root.configure(bg="#101827")

title = tk.Label(
    root,
    text="ULTRON",
    font=("Arial", 28, "bold"),
    fg="#00D9FF",
    bg="#101827"
)
title.pack(pady=20)

subtitle = tk.Label(
    root,
    text="VOICE RECOGNITION SYSTEM",
    font=("Arial", 13),
    fg="white",
    bg="#101827"
)
subtitle.pack()

status = tk.Label(
    root,
    text="SYSTEM READY",
    font=("Arial", 12, "bold"),
    fg="#00FF88",
    bg="#101827"
)
status.pack(pady=20)

display = tk.Text(
    root,
    font=("Arial", 18),
    bg="#182536",
    fg="white",
    insertbackground="white",
    wrap="word",
    height=10,
    width=60
)
display.pack(padx=25, pady=10, fill="both", expand=True)

display.insert("end", "Your recognized words will appear here...")

root.mainloop()