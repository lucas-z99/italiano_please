import tkinter as tk
import pyperclip
import keyboard  # For global hotkeys
import threading  # To run hotkey listener in background
import sys
import time
from streaming import read, stop_reading


hotkey = "ctrl+c"


def read_clipboard():
    time.sleep(0.08)  # ← let Windows finish the copy
    text = pyperclip.paste().strip()
    if text:
        read(text)


def hotkey_listener():
    keyboard.add_hotkey(hotkey, read_clipboard, suppress=False)
    keyboard.wait()  # Keeps the thread alive


def on_close():
    stop_reading()
    keyboard.unhook_all_hotkeys()  # Clean up hotkeys
    root.quit()
    sys.exit(0)


# GUI
root = tk.Tk()
root.title("Italiano please")
root.geometry("320x160")
root.protocol("WM_DELETE_WINDOW", on_close)

read_button = tk.Button(
    root,
    text="Read Clipboard  (Ctrl+C)",
    command=read_clipboard,
    font=("Segoe UI", 10, "bold"),
)
read_button.pack(pady=25)

stop_button = tk.Button(root, text="Stop Reading", command=stop_reading)
stop_button.pack(pady=10)

# Start global hotkey listener
threading.Thread(target=hotkey_listener, daemon=True).start()

root.mainloop()
