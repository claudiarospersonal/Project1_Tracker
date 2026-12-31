"""Terminal menu: move with the arrow keys and press Enter (Windows only)."""

import os


def read_key():
    """Wait for a key. Return "up", "down", "enter", "quit" or None for the rest."""
    import msvcrt  # only exists on Windows

    key = msvcrt.getwch()
    if key in ("\x00", "\xe0"):  # an arrow key sends two characters
        return {"H": "up", "P": "down"}.get(msvcrt.getwch())
    return {"\r": "enter", "\x1b": "quit", "\x03": "quit"}.get(key)  # Esc or Ctrl+C


def choose(options):
    """Return the name of the option chosen, or None to quit."""
    names = list(options)
    width = max(len(name) for name in names) + 2
    selected = 0
    os.system("")  # makes older Windows consoles understand the codes below
    print("Up/down arrows to move, Enter to choose, Esc to quit")
    while True:
        for i, name in enumerate(names):
            line = f"{name:<{width}}{options[name]}"
            print(f"\x1b[7m> {line}\x1b[0m" if i == selected else f"  {line}")
        key = read_key()
        if key == "enter":
            return names[selected]
        if key == "quit":
            return None
        if key in ("up", "down"):
            selected = (selected + (1 if key == "down" else -1)) % len(names)
        print(f"\x1b[{len(names)}A", end="")  # draw the list again on top
