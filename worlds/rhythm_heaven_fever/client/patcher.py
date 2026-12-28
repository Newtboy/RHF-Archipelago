import os
from pathlib import Path

# Strip 00000X00 bit (B button) from input if flag byte is set

game_ids = ["SOME01","SOMJ01","SOMP01","SOMK01"]
patch_name = "$Archipelago"

"""Gecko equivalent (US): 
C216C4DC 00000004
3D808000 898C2FF0
2C0C0000 41820008
540005A8 90030000
"""

patch_base = [
    "0x80002FDC:dword:0x3D808000",
    "0x80002FE0:dword:0x898C2FFF",
    "0x80002FE4:dword:0x2C0C0000",
    "0x80002FE8:dword:0x41820008",
    "0x80002FEC:dword:0x540005A8",
    "0x80002FF0:dword:0x90030000",
    "0x80002FF4:dword:0x60000000",    
]

patch_us = [
    "0x80002FF8:dword:0x481694E8",
    "0x8016C4DC:dword:0x4BE96B00"
]

patch_jp = [
    "0x80002FF8:dword:0x4816B6D8",
    "0x8016E6CC:dword:0x4BE94910"
]

patch_eu = [
    "0x80002FF8:dword:0x4816ADD8",
    "0x8016DDCC:dword:0x4BE95210"    
]

patch_kr = [
    "0x80002FF8:dword:0x481693B8",
    "0x8016C3AC:dword:0x4BE96C30"     
]

def install_patch():
    for game_id in game_ids:
        patch = patch_base.copy()

        match game_id:
            case "SOME01":
                patch.extend(patch_us)
            case "SOMJ01":
                patch.extend(patch_jp)
            case "SOMP01":
                patch.extend(patch_eu)
            case _:
                patch.extend(patch_kr)

        config_file =  Path(os.environ["APPDATA"]) / "Dolphin Emulator" / "GameSettings" / f"{game_id}.ini"

        config_file.parent.mkdir(parents=True, exist_ok=True)

        config_data = config_file.read_text().splitlines() if config_file.exists() else []

        write_lines = []
        our_patch = False

        # Keep any patches/codes that are not our patch
        for line in config_data:
            if line.startswith(("$")):
                our_patch = line.strip() == patch_name
            if not our_patch:
                write_lines.append(line)

        # Add our patch to the rest of the existing data
        for section, values in (("[OnFrame]", [patch_name, *patch]), ("[OnFrame_Enabled]", [patch_name])):
            if section not in write_lines:
                write_lines.append(section)
            write_start = write_lines.index(section) + 1

            for i, line in enumerate(values): write_lines.insert(write_start + i, line)

        # Write file
        config_file.write_text("\n".join(write_lines) + "\n")