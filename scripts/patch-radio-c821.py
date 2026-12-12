#!/usr/bin/env python3
"""Enable the existing RTL8821CE 88xx DMA plane in the Windows devourer build.

This is deliberately a build-only port: RTL8821CE (Jaguar2) already has its
firmware, MAC/PHY setup, and PCIe chip-id dispatch upstream.  Nekodrop's
RTL8822CE patch supplies the Windows-safe, polling 88xx DMA implementation;
this patch makes that same implementation available to Jaguar2 as well.
"""

import pathlib
import sys


def replace_once(path: pathlib.Path, old: str, new: str) -> None:
    text = path.read_text()
    if new in text:
        print(f"{path.name}: RTL8821CE Windows support already enabled")
        return
    if old not in text:
        raise SystemExit(f"{path}: expected upstream or RTL8822CE-patched text moved")
    path.write_text(text.replace(old, new, 1))
    print(f"{path.name}: enabled RTL8821CE 88xx DMA on Windows")


if len(sys.argv) != 2:
    raise SystemExit("usage: patch-radio-c821.py <winawdl-root>")

winawdl = pathlib.Path(sys.argv[1])
root = winawdl / "upstream" / "devourer"
cmake = root / "CMakeLists.txt"
transport = root / "src" / "PcieTransport.cpp"
radio_cmake = winawdl / "radio" / "CMakeLists.txt"

# winawdl intentionally turns every Jaguar chip off and then enables only the
# ones Nekodrop has shipped.  The devourer edits below are ineffective until
# this top-level cache flag is enabled too.
replace_once(
    radio_cmake,
    "# 8822CE (Jaguar3, chip-id 0x13) on the same 88xx BD ring plane.\n"
    "set(DEVOURER_JAGUAR3_8822C ON CACHE BOOL \"\" FORCE)",
    "# RTL8821CE (Jaguar2, chip-id 0x09) uses the same Windows 88xx BD plane.\n"
    "set(DEVOURER_JAGUAR2_8821C ON CACHE BOOL \"\" FORCE)\n"
    "# 8822CE (Jaguar3, chip-id 0x13) on the same 88xx BD ring plane.\n"
    "set(DEVOURER_JAGUAR3_8822C ON CACHE BOOL \"\" FORCE)",
)

replace_once(
    cmake,
    "if(NOT DEVOURER_KESTREL AND NOT DEVOURER_JAGUAR3_8822C)",
    "if(NOT DEVOURER_KESTREL AND NOT DEVOURER_JAGUAR3_8822C AND NOT DEVOURER_JAGUAR2_8821C)",
)
replace_once(
    cmake,
    "if((DEVOURER_JAGUAR2_8821C AND NOT WIN32) OR DEVOURER_JAGUAR3_8822C)",
    "# RTL8821CE and RTL8822CE use the polling 88xx DMA plane on Windows.\n"
    "    if(DEVOURER_JAGUAR2_8821C OR DEVOURER_JAGUAR3_8822C)",
)
replace_once(
    transport,
    "#if (defined(DEVOURER_HAVE_JAGUAR2_8821C) && !defined(_WIN32)) || \\\n    defined(DEVOURER_HAVE_JAGUAR3_8822C)",
    "#if defined(DEVOURER_HAVE_JAGUAR2_8821C) || \\\n    defined(DEVOURER_HAVE_JAGUAR3_8822C)",
)
