#!/usr/bin/env python3
"""
hex_to_rgba.py
Scans the folder it lives in (recursively) for .json files and replaces
all hex colors with rgba(...) versions, in place. No arguments required.
Final summary JSON includes a map of hex -> rgba changes per file.
"""

import json
import re
from pathlib import Path

HEX_PATTERN = re.compile(
    r'(?P<prefix>\b|(?<=:)|(?<=\s)|(?<=")|(?<=\')|(?<=\()|(?<=,))'
    r'(?P<hex>#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8}))'
    r'(?P<suffix>\b|(?=\s)|(?=[,)\"])|(?=[,\')}])|(?=$))'
)

def hex_to_rgba_str(h: str) -> str:
    h = h.lstrip('#')
    if len(h) == 3:
        r, g, b = (int(c*2, 16) for c in h)
        a = 1.0
    elif len(h) == 4:
        r, g, b, a_hex = (h[0]*2, h[1]*2, h[2]*2, h[3]*2)
        r, g, b = int(r, 16), int(g, 16), int(b, 16)
        a = int(a_hex, 16) / 255.0
    elif len(h) == 6:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = 1.0
    elif len(h) == 8:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = int(h[6:8], 16) / 255.0
    else:
        raise ValueError(f"Unsupported hex length for #{h}")
    alpha_str = f"{a:.2f}".rstrip('0').rstrip('.') if a != 1.0 else "1"
    return f"rgba({r}, {g}, {b}, {alpha_str})"

def replace_hexes_in_text(text: str, file_path: str) -> tuple[str, int, dict]:
    count = 0
    changes = {}
    def _repl(m: re.Match) -> str:
        nonlocal count
        original = m.group('hex')
        rgba = hex_to_rgba_str(original)
        count += 1
        changes[original] = rgba
        return f"{m.group('prefix')}{rgba}{m.group('suffix')}"
    new_text = HEX_PATTERN.sub(_repl, text)
    return new_text, count, changes

def process_file(path: Path) -> tuple[int, dict]:
    try:
        text = path.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        text = path.read_text(encoding='utf-8', errors='replace')
    new_text, changed, changes = replace_hexes_in_text(text, str(path))
    if changed:
        path.write_text(new_text, encoding='utf-8')
    return changed, changes

def main():
    root = Path(__file__).parent.resolve()
    total_files, total_changes = 0, 0
    changed_files = []
    for p in root.glob("**/*.json"):
        if not p.is_file():
            continue
        total_files += 1
        changed, changes = process_file(p)
        if changed:
            total_changes += changed
            changed_files.append({
                "path": str(p),
                "replacements": changed,
                "changes": changes
            })
    summary = {
        "scanned_files": total_files,
        "files_changed": len(changed_files),
        "total_replacements": total_changes,
        "changed_files": changed_files
    }
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()