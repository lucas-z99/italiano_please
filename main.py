import pyperclip
import keyboard
import threading
import time
import sys


key_read = "ctrl+c"
key_toggle = "`"

is_active = True


def read_clipboard():
    if not is_active:
        return

    time.sleep(0.08)
    text = pyperclip.paste().strip()

    if text:
        read(text)


def toggle_active():
    global is_active
    GREEN = "\033[92m"
    RED = "\033[91m"
    RESET = "\033[0m"

    is_active = not is_active
    status = "ENABLED" if is_active else "DISABLED"
    color = GREEN if is_active else RED

    stop_reading()
    print(f"\n→ Reading is now {color}{status}{RESET}")


def hotkey_listener():
    keyboard.add_hotkey(key_read, read_clipboard, suppress=False)
    keyboard.add_hotkey(key_toggle, toggle_active, suppress=False)
    keyboard.wait()


if __name__ == "__main__":

    print("Sometimes it's slow... fo shur")
    print("(because the model is loading lol)")
    from streaming import read, stop_reading

    print("\n============   Ready   ============")
    print("")
    print("  [Ctrl+C] any text to read")
    print("  [`] to toggle ON / OFF")
    print("")

    threading.Thread(target=hotkey_listener, daemon=True).start()

    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        keyboard.unhook_all_hotkeys()
        stop_reading()
        sys.exit(0)
