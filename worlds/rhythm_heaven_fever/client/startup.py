import json
import subprocess
import tkinter as tk
import psutil

from pathlib import Path
from tkinter import filedialog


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

# Dolphin configuration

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

def main():
    dolphin_path = get_dolphin_path()

    if dolphin_path is None:
        return

    if not dolphin_is_running():
        subprocess.Popen([str(dolphin_path)])

    root = tk.Tk()
    root.title("Rhythm Heaven Fever — Startup")
    root.geometry("480x350")
    root.minsize(420, 350)

    step_index = 0
    launch_client = False

    slot = None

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
    slot_label = tk.Label(
        root,
        text="Save Slot (1-4):",
        font=("Segoe UI", 10),
    )
    slot_entry = tk.Entry(
        root,
        width=5,
        justify="center",
        font=("Segoe UI", 11),
    )

    def validate_slot(value):
        return value == "" or (
            value.isdigit() and 1 <= int(value) <= 4
        )

    validate_command = root.register(validate_slot)

    slot_entry.config(
        validate="key",
        validatecommand=(validate_command, "%P"),
    )

    def update_step():
        title, text = STEPS[step_index]

        step_label.config(text=title)
        instruction.config(text=text)

        if step_index == 1:
            slot_label.pack(pady=(5, 0), before=next_button)
            slot_entry.pack(pady=(5, 10), before=next_button)
        else:
            slot_label.pack_forget()
            slot_entry.pack_forget()

        if step_index == len(STEPS) - 1:
            next_button.config(text="Launch Client")
        else:
            next_button.config(text="Next")

    def advance():
        nonlocal step_index, launch_client, slot

        if step_index == 1:
            value = slot_entry.get()

            if not value or not 1 <= int(value) <= 4:
                slot_entry.focus_set()
                return

            slot = int(value)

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

    if launch_client:
        from .RHFClient import run_client

        run_client(slot=slot)