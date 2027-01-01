import os
import ctypes
import psutil
import sys
from pathlib import Path
from .RHFEnums import Region
from ctypes import wintypes

game_ids = ["SOME01","SOMJ01","SOMP01","SOMK01"]
patch_name = "$Archipelago"


def b_button(region: Region):
    """
    Gecko equivalent (US): 
    C216C4DC 00000004
    3D808000 898C2FF0
    2C0C0000 41820008
    540005A8 90030000
    """    

    patch = [
        "0x80002FDC:dword:0x3D808000",
        "0x80002FE0:dword:0x898C2FFF",
        "0x80002FE4:dword:0x2C0C0000",
        "0x80002FE8:dword:0x41820008",
        "0x80002FEC:dword:0x540005A8",
        "0x80002FF0:dword:0x90030000",
        "0x80002FF4:dword:0x60000000",    
    ]

    match region:
        case Region.US:
            patch_extend = [
                "0x80002FF8:dword:0x481694E8",
                "0x8016C4DC:dword:0x4BE96B00"
            ]
        case Region.JP:
            patch_extend = [
                "0x80002FF8:dword:0x4816B6D8",
                "0x8016E6CC:dword:0x4BE94910"
            ]
        case Region.EU:
            patch_extend = [
                "0x80002FF8:dword:0x4816ADD8",
                "0x8016DDCC:dword:0x4BE95210"    
            ]  
        case _:          
            patch_extend = [
                "0x80002FF8:dword:0x481693B8",
                "0x8016C3AC:dword:0x4BE96C30"     
            ]   

    patch.extend(patch_extend)         

    return patch

def grid_refresh(region: Region):
    """
    Gecko Equivalent (US):
    C21D9CE0 00000014
    3D808000 896C2FFE
    2C0B0001 4082008C
    81630000 3D80802E
    618C5B64 7C0B6000
    40820078 9421FFD0
    7C0802A6 90010034
    90610008 9081000C
    90A10010 90C10014
    90E10018 9101001C
    91210020 91410024
    3D808000 39600000
    996C2FFE 38800001
    618CD848 7D8903A6
    4E800421 80610008
    8081000C 80A10010
    80C10014 80E10018
    8101001C 81210020
    81410024 80010034
    7C0803A6 38210030
    9421FFF0 00000000
    """

    patch = [
        "0x80002F3C:dword:0x3D808000",
        "0x80002F40:dword:0x896C2FFE",
        "0x80002F44:dword:0x2C0B0001",
        "0x80002F48:dword:0x4082008C",
        "0x80002F4C:dword:0x81630000",
        "0x80002F50:dword:0x3D80802E",
        "0x80002F58:dword:0x7C0B6000",
        "0x80002F5C:dword:0x40820078",
        "0x80002F60:dword:0x9421FFD0",
        "0x80002F64:dword:0x7C0802A6",
        "0x80002F68:dword:0x90010034",
        "0x80002F6C:dword:0x90610008",
        "0x80002F70:dword:0x9081000C",
        "0x80002F74:dword:0x90A10010",
        "0x80002F78:dword:0x90C10014",
        "0x80002F7C:dword:0x90E10018",
        "0x80002F80:dword:0x9101001C",
        "0x80002F84:dword:0x91210020",
        "0x80002F88:dword:0x91410024",
        "0x80002F8C:dword:0x3D808000",
        "0x80002F90:dword:0x39600000",
        "0x80002F94:dword:0x996C2FFE",
        "0x80002F98:dword:0x38800001",
        "0x80002FA0:dword:0x7D8903A6",
        "0x80002FA4:dword:0x4E800421",
        "0x80002FA8:dword:0x80610008",
        "0x80002FAC:dword:0x8081000C",
        "0x80002FB0:dword:0x80A10010",
        "0x80002FB4:dword:0x80C10014",
        "0x80002FB8:dword:0x80E10018",
        "0x80002FBC:dword:0x8101001C",
        "0x80002FC0:dword:0x81210020",
        "0x80002FC4:dword:0x81410024",
        "0x80002FC8:dword:0x80010034",
        "0x80002FCC:dword:0x7C0803A6",
        "0x80002FD0:dword:0x38210030",
        "0x80002FD4:dword:0x9421FFF0"
                
    ]

    match region:
        case Region.US:
            patch_extend = [
                "0x80002F54:dword:0x618C5B64",
                "0x80002F9C:dword:0x618CD848",
                "0x80002FD8:dword:0x481D6D0C",
                "0x801D9CE0:dword:0x4BE2925C"
            ]
        case Region.JP:
            patch_extend = [
                "0x80002F54:dword:0x618CCFA4",
                "0x80002F9C:dword:0x618CD6D8",
                "0x80002FD8:dword:0x481D88DC",
                "0x801DB8B0:dword:0x4BE2768C"
            ]
        case Region.EU:
            patch_extend = [
                "0x80002F54:dword:0x618C8064",  
                "0x80002F9C:dword:0x618CD938",
                "0x80002FD8:dword:0x481D8920",
                "0x801DB8F4:dword:0x4BE27648"
            ]  
        case _:          
            patch_extend = [
                "0x80002F54:dword:0x618C59A4",
                "0x80002F9C:dword:0x618CD848",
                "0x80002FD8:dword:0x481D6BDC",
                "0x801D9BB0:dword:0x4BE2938C"
            ]   

    patch.extend(patch_extend)    
    
    return patch

"""
Maybe useful notes for later (all addresses US):

- The extra row (cafe, etc.) is controlled via a different function, most likely candidate 8000DD5C.
  At a guess this uses r3 as the menu object (unknown for this but likely same as grid menu object 910e9d34),
  r4 as tile number (0-4 for extra tiles), r5 as appearance (similar to levels, 0 - hidden, 1 - locked, 2 - unlocked)

- Similar function likely exists somewhere for the rhythm toys / endless game unlock statuses.
  Like the extras they appear to unlock solely based on the calculation of how many medals you have
  After that calculation there may be a similar function to determine whether to show it or leave it locked, I haven't explored this

- If we ever want to have the option to include 2p games it likely uses a different menu object and we'll have to find that.
"""

def get_config_path(dolphin_path):
    # Check order: -u/-user argument (can only get this if dolphin is already running,this is probably pretty rare),
    #   Windows: portable mode, UserConfigPath registry key, documents, appdata
    #   Linux: flatpak install, portable mode, DOLPHIN_EMU_USERPATH environment variable, legacy file path, default
    
    # -u
    for process in psutil.process_iter(["name"]):
        try:
            if (process.info["name"] or "").lower() not in ["dolphin.exe", "dolphin-emu"]:
                continue

            args = process.cmdline()

            for i, arg in enumerate(args):
                if arg.startswith("--user="):
                    return Path(arg.split("=", 1)[1])                
                elif arg in ("-u", "--user") and i + 1 < len(args):
                    return Path(args[i + 1])
        except:
            continue

    if sys.platform == "win32":
        return config_windows(dolphin_path)
    elif sys.platform.startswith("linux"):
        return config_linux(dolphin_path)
    else:
        raise RuntimeError(f"Unsupported platform: {sys.platform}")    

def config_windows(dolphin_path):
    # Portable
    exe_dir = dolphin_path.parent

    if (exe_dir / "portable.txt").exists() or read_registry("LocalUserConfig") == 1:
        return exe_dir / "User"

    # Registry 
    custom = read_registry("UserConfigPath")
    if custom:
        return Path(custom)

    # Documents
    buffer = ctypes.create_unicode_buffer(wintypes.MAX_PATH)    
    ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buffer)
    documents = Path(buffer.value)

    if (documents / "Dolphin Emulator").is_dir():
        return documents / "Dolphin Emulator"

    # Appdata / fallback
    return Path(os.environ["APPDATA"]) / "Dolphin Emulator"

def config_linux(dolphin_path):
    FLATPAK = "org.DolphinEmu.dolphin-emu"

    # Flatpak
    if dolphin_path.name == FLATPAK:
        return Path.home() / ".var/app" / FLATPAK / "data/dolphin-emu"

    # Portable
    if (dolphin_path.parent / "portable.txt").exists():
        return dolphin_path.parent / "User"

    # Environment variable
    if custom := os.environ.get("DOLPHIN_EMU_USERPATH"):
        return Path(custom)

    # Legacy
    legacy = Path.home() / ".dolphin-emu"
    if legacy.is_dir():
        return legacy

    # Default / fallback
    data = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share"
    return Path(data) / "dolphin-emu"

def read_registry(subKey):
    import winreg

    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Dolphin Emulator")
    except FileNotFoundError:
        return None

    try:
        value, _ = winreg.QueryValueEx(key, subKey)
    except FileNotFoundError:
        winreg.CloseKey(key)
        return None

    winreg.CloseKey(key)
    return value

def install_patch(dolphin_path):
    config_path = get_config_path(dolphin_path)

    for game_id in game_ids:
        patch = []

        match game_id:
            case "SOME01":                
                patch.extend(b_button(Region.US))
                patch.extend(grid_refresh(Region.US))
            case "SOMJ01":
                patch.extend(b_button(Region.JP))
                patch.extend(grid_refresh(Region.JP))
            case "SOMP01":
                patch.extend(b_button(Region.EU))
                patch.extend(grid_refresh(Region.EU))
            case _:
                patch.extend(b_button(Region.KR))
                patch.extend(grid_refresh(Region.KR))

        config_file =  config_path / "GameSettings" / f"{game_id}.ini"

        config_file.parent.mkdir(parents=True, exist_ok=True)

        config_data = config_file.read_text().splitlines() if config_file.exists() else []

        write_lines = []
        our_patch = False

        # Keep any patches/codes that are not our patch
        for line in config_data:
            if line.startswith("$"):
                our_patch = line.strip() == patch_name
            elif line.startswith("["):
                our_patch = False
                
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