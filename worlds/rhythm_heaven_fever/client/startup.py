import json
import subprocess
import tkinter as tk
import psutil

from pathlib import Path
from tkinter import filedialog

from kivy.config import Config

Config.set("input", "wm_touch", "disable")


# -------------------------------------------------------
# Configuration
# -------------------------------------------------------

CONFIG_DIR = (
    Path.home()
    / "AppData"
    / "Roaming"
    / "Archipelago"
    / "RHF"
)

CONFIG_FILE = CONFIG_DIR / "config.json"


# -------------------------------------------------------
# Startup instructions
# -------------------------------------------------------

STEPS = [
    (
        "Step 1 of 3",
        "Open Rhythm Heaven Fever in Dolphin.",
    ),
    (
        "Step 2 of 3",
        "Load or create slot 2 data.\n\n"
        "Do not start the game, unless this is a new file,\n"
        "where you should continue once you see the 3 guys.",
    ),
    (
        "Step 3 of 3",
        "Launching Archipelago client.\n"
        "Connect to the Archipelago room, then enter the save.",
    ),
]


# -------------------------------------------------------
# Dolphin configuration
# -------------------------------------------------------

def get_dolphin_path():
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open("r", encoding="utf-8") as f:
                config = json.load(f)

            path = Path(config.get("dolphin_path", ""))

            if path.is_file():
                return path

        except (OSError, json.JSONDecodeError):
            pass

    root = tk.Tk()
    root.withdraw()

    selected = filedialog.askopenfilename(
        title="Select Dolphin Emulator",
        filetypes=[
            ("Dolphin Emulator", "Dolphin.exe"),
            ("Executable files", "*.exe"),
            ("All files", "*.*"),
        ],
        parent=root,
    )

    root.destroy()

    if not selected:
        return None

    path = Path(selected)

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump(
            {"dolphin_path": str(path)},
            f,
            indent=4,
        )

    return path


def dolphin_is_running():
    for process in psutil.process_iter(["name"]):
        try:
            name = process.info["name"]

            if name and name.lower() == "dolphin.exe":
                return True

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    return False


# -------------------------------------------------------
# Startup window
# -------------------------------------------------------

def main():
    dolphin_path = get_dolphin_path()

    if dolphin_path is None:
        return

    if not dolphin_is_running():
        subprocess.Popen([str(dolphin_path)])

    root = tk.Tk()
    root.title("Rhythm Heaven Fever — Startup")
    root.geometry("480x300")
    root.minsize(420, 300)

    step_index = 0
    launch_client = False

    heading = tk.Label(
        root,
        text="Rhythm Heaven Fever",
        font=("Segoe UI", 14, "bold"),
        wraplength=440,
    )
    heading.pack(pady=(20, 10))

    step_label = tk.Label(
        root,
        font=("Segoe UI", 10),
    )
    step_label.pack(pady=5)

    instruction = tk.Label(
        root,
        font=("Segoe UI", 11),
        wraplength=440,
        justify="center",
    )
    instruction.pack(pady=10, expand=True)

    def update_step():
        title, text = STEPS[step_index]

        step_label.config(text=title)
        instruction.config(text=text)

        if step_index == len(STEPS) - 1:
            next_button.config(text="Launch Client")
        else:
            next_button.config(text="Next")

    def advance():
        nonlocal step_index, launch_client

        if step_index < len(STEPS) - 1:
            step_index += 1
            update_step()
            return

        launch_client = True
        root.destroy()

    next_button = tk.Button(
        root,
        text="Next",
        command=advance,
        width=18,
    )
    next_button.pack(pady=(0, 20))

    root.protocol("WM_DELETE_WINDOW", root.destroy)

    update_step()
    root.mainloop()

    # -------------------------------------------------------
    # Launch Archipelago client AFTER Tkinter exits
    # -------------------------------------------------------

    if launch_client:
        from .RHFClient import run_client

        run_client()


if __name__ == "__main__":
    main()