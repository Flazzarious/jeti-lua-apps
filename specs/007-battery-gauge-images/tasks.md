# Tasks: Battery Capacity shaded gauge images

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

## Build

- [x] T001 `tools/battery/make_battery.py`: shell, gloss and 4 liquid images per layout (FR-001, FR-003, FR-007)
- [x] T002 Generate the 24 images into `src/Apps/AG-BatCp/img/`
- [x] T003 `imageSet()`: one file per frame, cached per layout, nil while loading or if missing (FR-004, FR-005)
- [x] T004 `drawImgGauge()` and `drawImgText()`: clipped liquid, edge line, gloss, red flash, split text (FR-001, FR-002, FR-006)
- [x] T005 Use them in `drawSmall` and `drawUpright`; live drawing kept as the fallback
- [x] T006 `APP_VERSION` 0.3.0; README notes the images and the fallback
- [x] T012 % text: white with a dark halo instead of band-coloured split text (FR-006, 2026-12-03)
- [x] T007 `python tools/check.py` and `luac -p` pass; harness replay of both layouts and themes

## Check on the transmitter (Aaron)

- [ ] T008 DS-24 II, testing sensor: both windows, 4 batteries, dark and light theme; sweep 100 → 0 % and check the colour bands, the 2 px minimum and the haloed % text on every colour (SC-001)
- [ ] T009 Low-voltage alarm: red outline flashes; lost telemetry: empty shell with "NO / TELEM" (spec US1 scenarios 3-4)
- [ ] T010 `DEBUG_CPU` on: CPU per call in the double window with 4 batteries; 30-minute run with no CPU-limit error (SC-002)
- [ ] T011 Rename `img/` on the SD card: plain 0.2.1 gauges, no errors (SC-003); then the first-version DS-24 (SC-001)

Seen so far (2026-12-04, released as 0.3.0 for others to try): on the DS-24
II in the dark theme, one battery in both windows at 84 % (green), 18 % (red)
and 7 % with the red low-voltage outline and the red fill still visible under
the haloed text (E:\Screen036-038); on the first-version DS-24, one battery
in both windows at 92 % (D:\Screen033). Still open: four batteries, the light
theme, "NO / TELEM", the CPU run and the fallback without `img/`.
