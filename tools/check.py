#!/usr/bin/env python3
"""Pre-emulator checks for Jeti Lua apps (constitution: Verification step 2).

1. Syntax-checks every .lua file under src/ and docs/examples/style/ with a
   Lua 5.3 compiler, if one is on PATH (luac5.3, luac53 or luac, and only
   if it reports Lua 5.3). Skipped with a warning otherwise.
2. Scans for APIs the constitution forbids or that don't exist on the radio.
3. Checks files are UTF-8 without BOM, with LF line endings.
4. Checks names in src/Apps (Principle V):
     src/Apps/AG-xxxxx.lua      app script: "AG-" + 1-5 chars (8.3)
     src/Apps/AG-xxxxx/         that app's assets (same name, no .lua)
     src/Apps/lib/ag_xxxxx.lua  shared module: "ag_" + 1-5 chars
   Nothing else may sit at the top of src/Apps.
5. Checks every checked .lua file declares its license in the first 15 lines
   ("SPDX-License-Identifier: MIT"), per LICENSE and constitution VIII.
6. Fails an app that sets `local SIM = true`: simulated sensors are for
   bench copies only, and the repo copy is what gets released (RELEASING.md).

Exit code is non-zero if anything fails. Run from anywhere:
    python tools/check.py
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
APPS = SRC / "Apps"
LIB = APPS / "lib"
# Checked like app code but not deployed (style reference).
EXTRA = [ROOT / "docs" / "examples" / "style"]

# (pattern, reason). Matched against code with comments and strings stripped.
FORBIDDEN = [
    (r"\bsystem\s*\.\s*registerControl\b", "Principle I: Lua controls can be assigned to flight functions"),
    (r"\bsystem\s*\.\s*setControl\b", "Principle I: Lua controls can be assigned to flight functions"),
    (r"\bsystem\s*\.\s*setProperty\b", "Principle I: can change wireless/trainer mode; only "
     "system.setProperty(\"NativeDraw\", 0 or 1) is allowed"),
    (r"\bos\s*\.", "Principle III: os library does not exist on the transmitter"),
    (r"\bdebug\s*\.", "Principle III: debug library does not exist on the transmitter"),
    (r"\bcoroutine\s*\.", "Principle III: coroutine library does not exist on the transmitter"),
    (r"\bbit32\s*\.", "Principle III: bit32 is absent; use native bitwise operators"),
    (r"\bmobdebug\b", "Emulator-only debugger; remove before deploying"),
]
# The one exception to a FORBIDDEN pattern (Principle I, constitution 1.4.0):
# the raw text right after a system.setProperty match must be
# ("NativeDraw", 0) or ("NativeDraw", 1), with literal arguments.
ALLOWED_AFTER = {
    FORBIDDEN[2][0]: re.compile(r'\s*\(\s*"NativeDraw"\s*,\s*[01]\s*\)'),
}
# Allowed only with an explicit spec; reported as warnings.
CAUTION = [
    (r"\bgpio\s*\.\s*(write|mode)\b", "Principle I: gpio output needs a scoped spec"),
    (r"\bserial\s*\.\s*write\b", "Principle I: serial output needs a scoped spec"),
]

APP_NAME = re.compile(r"^AG-[A-Za-z0-9]{1,5}$")        # stem of app script / asset folder
LIB_NAME = re.compile(r"^ag_[a-z0-9]{1,5}\.lua$")      # shared module file
IGNORED = {".gitkeep", ".DS_Store", "Thumbs.db"}
SPDX = "SPDX-License-Identifier: MIT"
SPDX_LINES = 15
SIM_ON = re.compile(r"^\s*local\s+SIM\s*=\s*true\b", re.MULTILINE)


def check_layout(errors: list[str]) -> None:
    """Enforce the AG- naming convention for everything under src/Apps."""
    if not APPS.is_dir():
        return
    for entry in sorted(APPS.iterdir()):
        rel = entry.relative_to(ROOT).as_posix()
        if entry.name in IGNORED or entry == LIB:
            continue
        if entry.is_dir():
            if not APP_NAME.match(entry.name):
                errors.append(f"{rel}/: asset folder must be named AG-xxxxx (Principle V)")
            elif not (APPS / f"{entry.name}.lua").exists():
                errors.append(f"{rel}/: asset folder has no matching {entry.name}.lua")
        elif entry.suffix == ".lua":
            if not APP_NAME.match(entry.stem):
                errors.append(f"{rel}: app file must be AG-xxxxx.lua, 8.3 (Principle V)")
        else:
            errors.append(f"{rel}: only AG-xxxxx.lua apps, their folders and lib/ belong here")
    if LIB.is_dir():
        for entry in sorted(LIB.rglob("*")):
            rel = entry.relative_to(ROOT).as_posix()
            if entry.name in IGNORED:
                continue
            if entry.is_dir() or entry.parent != LIB or not LIB_NAME.match(entry.name):
                errors.append(f"{rel}: lib modules must be flat files named ag_xxxxx.lua (Principle V)")


def strip_comments_and_strings(code: str) -> str:
    """Blank out comments and string literals so scans only see code."""
    out = []
    i, n = 0, len(code)
    while i < n:
        if code.startswith("--", i):
            m = re.match(r"--\[(=*)\[", code[i:])
            if m:
                end = code.find("]" + m.group(1) + "]", i)
                end = n if end == -1 else end + len(m.group(1)) + 2
            else:
                end = code.find("\n", i)
                end = n if end == -1 else end
            out.append(re.sub(r"[^\n]", " ", code[i:end]))
            i = end
            continue
        m = re.match(r"\[(=*)\[", code[i:])
        if m:
            end = code.find("]" + m.group(1) + "]", i)
            end = n if end == -1 else end + len(m.group(1)) + 2
            out.append(re.sub(r"[^\n]", " ", code[i:end]))
            i = end
            continue
        ch = code[i]
        if ch in "\"'":
            j = i + 1
            while j < n and code[j] != ch and code[j] != "\n":
                j += 2 if code[j] == "\\" else 1
            out.append(" " * (min(j + 1, n) - i))
            i = j + 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    check_layout(errors)
    files = sorted(SRC.rglob("*.lua"))
    for extra in EXTRA:
        files += sorted(extra.rglob("*.lua"))

    # Chocolatey's lua53 package names it luac53. Only a 5.3 compiler counts:
    # 5.4 accepts syntax the transmitter's 5.3 rejects (e.g. <const>).
    luac = (shutil.which("luac5.3") or shutil.which("luac53")
            or shutil.which("luac"))
    if luac is None:
        warnings.append("luac not found on PATH; syntax check skipped")
    else:
        version = subprocess.run(
            [luac, "-v"], capture_output=True, text=True
        )
        banner = (version.stdout + version.stderr).strip()
        if "Lua 5.3" not in banner:
            warnings.append(f"{luac} is not Lua 5.3 ({banner}); syntax check skipped")
            luac = None

    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{rel}: has a UTF-8 BOM (Principle V)")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{rel}: not valid UTF-8 ({exc}) (Principle V)")
            continue
        if b"\r\n" in raw:
            errors.append(f"{rel}: CRLF line endings (Principle V)")
        if SPDX not in "\n".join(text.splitlines()[:SPDX_LINES]):
            errors.append(f"{rel}: missing '-- {SPDX}' in the first {SPDX_LINES} lines (Principle VIII)")
        sim = SIM_ON.search(text)
        if sim:
            lineno = text.count("\n", 0, sim.start()) + 1
            errors.append(f"{rel}:{lineno}: SIM = true; only bench copies simulate sensors (RELEASING.md)")

        if luac:
            result = subprocess.run(
                [luac, "-p", str(path)], capture_output=True, text=True
            )
            if result.returncode != 0:
                errors.append(f"{rel}: syntax error: {result.stderr.strip()}")

        code = strip_comments_and_strings(text)
        raw_lines = text.splitlines()
        for lineno, line in enumerate(code.splitlines(), start=1):
            for pattern, reason in FORBIDDEN:
                allowed = ALLOWED_AFTER.get(pattern)
                for m in re.finditer(pattern, line):
                    # Stripping keeps columns, so m.end() indexes the raw line.
                    if allowed and allowed.match(raw_lines[lineno - 1], m.end()):
                        continue
                    errors.append(f"{rel}:{lineno}: forbidden API ({reason})")
            for pattern, reason in CAUTION:
                if re.search(pattern, line):
                    warnings.append(f"{rel}:{lineno}: {reason}")

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"FAIL  {e}")
    print(f"{len(files)} file(s) checked, {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
