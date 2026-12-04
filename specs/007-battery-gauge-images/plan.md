# Implementation Plan: Battery Capacity shaded gauge images

**Branch**: `feature/007-battery-gauge-images` | **Spec**: [spec.md](spec.md)

## Approach

Speed Gauge's pattern (images pre-drawn per window size, clipped at run
time, live drawing as fallback), applied to the battery gauges.

**Rejected:** one image per % (101 per colour per orientation, about 800
files; far over the ~6 MB image memory once loaded as RGBA), and shading
from Lua rectangles (8 strips per battery looked choppy, 2026-12-03).

## Images (`tools/battery/make_battery.py`)

Mirrors `L`, `L_X`, `L_Y`, `nativeLayout()` and `BAND` from the app.
Writes to `src/Apps/AG-BatCp/img/`:

| Layout | Upright (double window) | On its side (small window) |
| --- | --- | --- |
| Default (150 × 68 / 150 × 23, DS-24 first version, emulator) | `u26x43-*` | `s85x21-*` |
| II native (223 × 147 / 223 × 51 visible) | `u38x92-*` | `s123x47-*` |

Each has `-b` (shell), `-g` (gloss) and `-f1`..`-f4` (liquid, band 1-4).
24 files, about 7 KB in total. An upright image starts at the body's left edge
and the cap's top; a side image at the body's top-left. The cap is centred
on the body in the image.

Shading: cylinder lighting from the upper left (light falls across the
width when upright, across the height on the side), a specular streak,
4 × 4 supersampling. Glass `(36, 42, 50)` at 94 % opacity, metal
`(186, 191, 198)`.

## App (`src/Apps/AG-BatCp.lua`)

- `imageSet(Lw, key)`: builds the file prefix from the layout, loads one
  file per call, caches the set in the layout table (`Lw.u`, `Lw.s`; a new
  native layout after a size change starts again). `printDouble` calls it
  once per frame, `drawSmall` once per frame.
- `drawImgGauge`: shell, clipped liquid (drawn at minus the clip corner,
  since `setClipping` moves the origin), a 1 px white line at alpha 60 on
  the liquid's edge, gloss, red outline on the low-voltage flash phase.
- `drawImgText`: white % text over a dark halo (`HALO`, `HALO_A`,
  `HALO_OFF`: eight 1 px offsets). If the halo costs too much CPU, the four
  diagonal offsets alone are the fallback.
- Live drawing (0.2.1) is unchanged and used when `imageSet` returns nil.
- `APP_VERSION` 0.3.0.

## Constitution check

Display only; no outputs, no new APIs (`loadImage`, `drawImage`,
`setClipping` are stubbed in `types/jeti.lua` and used by Speed Gauge). No
module-level per-frame allocation: the file names are built only while
loading. Assets stay in the app's own folder.

## Testing

No emulator here. A throwaway harness ran the app's print functions with a
recording `lcd` and replayed the calls into images (both layouts, both
themes, normal and low/lost states): images aligned with the fill
rectangles and the clip offsets matched. Transmitter checks: tasks.md T008-T011.
