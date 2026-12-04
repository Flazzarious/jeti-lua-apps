"""make_battery.py - pre-drawn, shaded battery images for Battery Capacity.

Copyright (c) 2026 Aaron George
SPDX-License-Identifier: MIT

Lua rectangles give flat gauges, and the DS-24 II enlarges Lua shapes
without smoothing. Images keep smooth shading (as Speed Gauge's dial does,
tools/dial/make_dial.py). For each battery size the app draws, this script
writes original artwork (spec 007):

    <o><W>x<H>-b.png    shell: glass body, metal ends and cap (drawn whole)
    <o><W>x<H>-g.png    gloss streaks over the glass (drawn whole, last)
    <o><W>x<H>-f1..4.png  the liquid in band colours green, yellow, orange,
                        red (BAND in the app), drawn through lcd.setClipping
                        so only the filled part shows

<o> is "u" (upright, double window) or "s" (on its side, small window); W x H
is the image size, which the app works out from its layout the same way.
Each image starts at the body's left edge and the cap's top (upright) or
the body's top (side), so it covers the body and cap.

Layouts: L (default drawing: both DS-24 versions and the emulator) and
nativeLayout() for the II's native drawing (visible 223 x 147 / 223 x 51).
The geometry must match L, L_X, L_Y, nativeLayout() and BAND in
src/Apps/AG-BatCp.lua. Run after changing either:

    python tools/battery/make_battery.py

Output goes to src/Apps/AG-BatCp/img/. Standard library only.
"""

import math
import struct
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "src" / "Apps" / "AG-BatCp" / "img"

# L in the app (default-mode pixels).
L = dict(
    slotW=37,
    sx=1, sy=1, sw=82, sh=21, capX=83, capY=7, capW=3, capH=9,
    sfx=3, sfy=3, sfw=78, sfh=17,
    dCapW=10, dCapY=12, dCapH=3, dx=5, dy=15, dw=26, dh=40,
    dfx=7, dfw=22, dfBottom=53, dfh=36,
)
L_X = ["sx", "sw", "capX", "capW", "sfx", "sfw", "slotW", "dCapW", "dx", "dw", "dfx", "dfw"]
L_Y = ["sy", "sh", "capY", "capH", "sfy", "sfh", "dCapY", "dCapH", "dy", "dh", "dfBottom"]
NATIVE_K = 1.45
NATIVE_H = {"double": (147, 68), "small": (51, 23)}  # visible height, base

BAND = [(99, 153, 34), (242, 194, 48), (239, 159, 39), (226, 75, 74)]
GLASS = (36, 42, 50)
METAL = (186, 191, 198)
SS = 4  # samples per pixel along each axis


def rnd(v):
    return math.floor(v + 0.5)


def layout(native, which):
    """L, or nativeLayout(h, base) for one window, as the app builds it."""
    if not native:
        return dict(L), 1.0
    h, base = NATIVE_H[which]
    sy = h / base
    t = dict(L)
    for k in L_X:
        t[k] = rnd(L[k] * NATIVE_K)
    for k in L_Y:
        t[k] = rnd(L[k] * sy)
    t["dfh"] = t["dfBottom"] - rnd((L["dfBottom"] - L["dfh"]) * sy)
    return t, NATIVE_K


# ---------------------------------------------------------------- geometry
# Rects are (x, y, w, h) in image pixels.

def upright_geo(t, k):
    w = t["dw"]
    h = t["dy"] + t["dh"] - t["dCapY"]
    capw, caph = t["dCapW"], t["dCapH"]
    return dict(
        w=w, h=h, axis="x", radius=2 * k,
        body=(0, t["dy"] - t["dCapY"], t["dw"], t["dh"]),
        cap=((w - capw) / 2, 0, capw, caph + 1),          # +1 tucks under the body
        fill=(t["dfx"] - t["dx"], t["dfBottom"] - t["dfh"] - t["dCapY"], t["dfw"], t["dfh"]),
        name="u%dx%d" % (w, h),
    )


def side_geo(t, k):
    w = t["capX"] + t["capW"] - t["sx"]
    h = t["sh"]
    return dict(
        w=w, h=h, axis="y", radius=2 * k,
        body=(0, 0, t["sw"], t["sh"]),
        cap=(t["capX"] - t["sx"] - 1, t["capY"] - t["sy"], t["capW"] + 1, t["capH"]),
        fill=(t["sfx"] - t["sx"], t["sfy"] - t["sy"], t["sfw"], t["sfh"]),
        name="s%dx%d" % (w, h),
    )


def in_rrect(x, y, r, rad):
    rx, ry, rw, rh = r
    if x < rx or y < ry or x >= rx + rw or y >= ry + rh:
        return False
    rad = min(rad, rw / 2, rh / 2)
    cx = min(max(x, rx + rad), rx + rw - rad)
    cy = min(max(y, ry + rad), ry + rh - rad)
    return (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad


def in_rect(x, y, r):
    rx, ry, rw, rh = r
    return rx <= x < rx + rw and ry <= y < ry + rh


# ----------------------------------------------------------------- shading

def across(g, r, x, y):
    """Position across the cylinder, -1 (lit side) .. 1, within rect r."""
    rx, ry, rw, rh = r
    if g["axis"] == "x":
        return 2 * (x - rx) / rw - 1
    return 2 * (y - ry) / rh - 1


def lit(base, t, amb, spec_k, spec_w, gain=1.08):
    t = max(-0.999, min(0.999, t))
    n = math.sqrt(1 - t * t)
    diff = max(0.0, t * -0.45 + n * 0.89)
    diff = amb + (1 - amb) * diff
    spec = spec_k * math.exp(-((t + 0.42) / spec_w) ** 2)
    return tuple(min(1.0, c / 255 * diff * gain + spec) for c in base)


def sample_back(g, x, y):
    if in_rrect(x, y, g["body"], g["radius"]):
        f = g["fill"]
        bx, by, bw, bh = g["body"]
        if g["axis"] == "x":
            inside_len = f[1] <= y < f[1] + f[3]
            inside_x = f[0] <= x < f[0] + f[2]
        else:
            inside_len = f[0] <= x < f[0] + f[2]
            inside_x = f[1] <= y < f[1] + f[3]
        t = across(g, g["body"], x, y)
        if not inside_len:                        # metal ends
            return lit(METAL, t, 0.25, 0.85, 0.2) + (1.0,)
        if not inside_x:                          # glass wall
            return lit(GLASS, t, 0.5, 0.25, 0.16, 0.85) + (1.0,)
        return lit(GLASS, t, 0.55, 0.16, 0.16) + (0.94,)
    if in_rrect(x, y, g["cap"], g["radius"] * 0.7):
        return lit(METAL, across(g, g["cap"], x, y), 0.25, 0.95, 0.22) + (1.0,)
    return (0.0, 0.0, 0.0, 0.0)


def sample_fill(g, band):
    def f(x, y):
        if in_rect(x, y, g["fill"]):
            return lit(BAND[band], across(g, g["fill"], x, y), 0.34, 0.5, 0.14, 1.12) + (1.0,)
        return (0.0, 0.0, 0.0, 0.0)
    return f


def sample_gloss(g, x, y):
    if not in_rrect(x, y, g["body"], g["radius"]):
        return (0.0, 0.0, 0.0, 0.0)
    f = g["fill"]
    if g["axis"] == "x":
        along = (y - f[1]) / f[3]
    else:
        along = (x - f[0]) / f[2]
    if along < 0 or along > 1:
        return (0.0, 0.0, 0.0, 0.0)
    fade = min(1.0, along / 0.05, (1 - along) / 0.05)
    t = across(g, g["body"], x, y)
    a = 0.40 * math.exp(-((t + 0.52) / 0.09) ** 2) + 0.12 * math.exp(-((t - 0.62) / 0.06) ** 2)
    return (1.0, 1.0, 1.0, a * fade)


def render(g, fn):
    w, h = g["w"], g["h"]
    rows = []
    for py in range(h):
        row = bytearray()
        for px_ in range(w):
            r = gg = b = a = 0.0
            for sy in range(SS):
                for sx in range(SS):
                    c = fn(px_ + (sx + 0.5) / SS, py + (sy + 0.5) / SS)
                    r += c[0] * c[3]
                    gg += c[1] * c[3]
                    b += c[2] * c[3]
                    a += c[3]
            if a > 0:
                r, gg, b = r / a, gg / a, b / a
            a /= SS * SS
            row += bytes((rnd(r * 255), rnd(gg * 255), rnd(b * 255), rnd(a * 255)))
        rows.append(bytes(row))
    return rows


def write_png(path, w, h, rows):
    raw = b"".join(b"\x00" + r for r in rows)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    path.write_bytes(png)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    done = set()
    for native in (False, True):
        for which, geo in (("double", upright_geo), ("small", side_geo)):
            t, k = layout(native, which)
            g = geo(t, k)
            if g["name"] in done:
                continue
            done.add(g["name"])
            parts = [("b", lambda x, y: sample_back(g, x, y)),
                     ("g", lambda x, y: sample_gloss(g, x, y))]
            parts += [("f%d" % (i + 1), sample_fill(g, i)) for i in range(4)]
            for suffix, fn in parts:
                path = OUT / ("%s-%s.png" % (g["name"], suffix))
                write_png(path, g["w"], g["h"], render(g, fn))
            print("%-6s %-7s %s  body %s  fill %s" % (
                "native" if native else "default", which, g["name"], g["body"], g["fill"]))


if __name__ == "__main__":
    main()
