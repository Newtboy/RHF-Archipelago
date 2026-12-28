import json
import subprocess
import tkinter as tk
import psutil
import io
import pkgutil

from pathlib import Path
from tkinter import filedialog
from PIL import Image, ImageDraw, ImageTk

from .patcher import *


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
        "Step 1 of 2",
        "Open Rhythm Heaven Fever in Dolphin.\n\n"
        "If the game was already open AND you've never opened the client on this PC before, stop emulation and reboot the game before connecting to ensure our patch gets applied.\n\n"
        "This patch doesn't affect normal gameplay and is fine to leave active."
    ),
    (
        "Step 2 of 2",
        "Launch the Archipelago client.\n\n"
        "Connect the client on the title screen menu BEFORE loading a file.\n\n"
        "Once you load a file, this will be the file you always use for this multiworld. Loading into a different file after reconnecting could be unpredictable and lead to unobtained locations being sent."
    ),
]

WIDTH = 640
HEIGHT = 360
FOOTER_HEIGHT = 50
PADDING = 20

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

def load_background():
    data = pkgutil.get_data(__package__, "assets/rhf_bg.jpg")
    image = Image.open(io.BytesIO(data)).convert("RGBA")

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    top = HEIGHT - FOOTER_HEIGHT
    draw.rectangle((0, top, WIDTH, HEIGHT), fill=(0, 0, 0, 192))

    return Image.alpha_composite(image, overlay)

def main():
    # Install patches
    install_patch()

    dolphin_path = get_dolphin_path()

    if dolphin_path is None:
        return

    if not dolphin_is_running():
        subprocess.Popen([str(dolphin_path)])

    root = tk.Tk()
    root.title("Rhythm Heaven Fever Archipelago Client - Startup")
    root.geometry(f"{WIDTH}x{HEIGHT}")
    root.resizable(False, False)

    step_index = 0
    launch_client = False

    canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, highlightthickness=0)
    canvas.pack()

    background = ImageTk.PhotoImage(load_background(), master=root)
    canvas.create_image(0, 0, image=background, anchor="nw")
    canvas.image = background

    step_text = canvas.create_text(
        PADDING, PADDING,
        anchor="nw",
        font=("Bahnschrift", 24, "bold"),
        fill="white",
    )
    instruction_text = canvas.create_text(
        PADDING, PADDING + 60,
        anchor="nw",
        width=WIDTH - 2 * PADDING,
        font=("Corbel", 14),
        fill="white",
    )

    def update_step():
        title, text = STEPS[step_index]

        canvas.itemconfig(step_text, text=title)
        canvas.itemconfig(instruction_text, text=text)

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
        width=14,
        font=("Corbel",12)
    )

    canvas.create_window(
        WIDTH - PADDING, HEIGHT - FOOTER_HEIGHT // 2,
        anchor="e",
        window=next_button
    )

    update_step()
    root.mainloop()

    if launch_client:
        from .RHFClient import run_client

        run_client()