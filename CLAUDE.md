# Jeti Lua Apps

A collection of Lua 5.3 apps for a JETI DS-24 II transmitter (firmware 6.x),
built spec-first with GitHub Spec Kit (`/speckit-specify`, `/speckit-plan`,
`/speckit-tasks`, `/speckit-implement`). Each feature gets its own
`specs/NNN-name/`. A feature may create a new app or change an existing one.

## Open to-dos for Aaron

At the start of a session, remind Aaron of any items here before starting
other work. Remove an item once he says it's done.

- (none)

## Apps in this repo

| App (menu name) | Script | Spec | Based on |
| --- | --- | --- | --- |
| Speed Gauge | `src/Apps/AG-SpdGa.lua` | `specs/001-speed-gauge/` | DFM Speed Announcer (Dave McQueeney, MIT) |
| Throttle Setup Wizard | `src/Apps/AG-TrbSt.lua` | `specs/002-turbine-throttle-setup/` | original |
| Flameout Alarm | `src/Apps/AG-FlmOt.lua` | `specs/003-flameout-alarm/` | original |
| Battery Capacity | `src/Apps/AG-BatCp.lua` | `specs/005-battery-capacity/` | original |

Keep this table current when an app is added.

## License

The repo is MIT (`LICENSE`). Every app, lib module and style reference starts
with:

```lua
-- Copyright (c) 2026 Aaron George
-- SPDX-License-Identifier: MIT
```

`check.py` fails any `.lua` file without the SPDX line.

## Credit what you build on

When an app is derived from someone else's work, credit it everywhere
constitution VIII requires: the source header (with the original license
notice), the app's settings screen, the README, and `CREDITS.md`. Never remove
or shorten an existing credit or license notice.

## Read before writing any code

- `.specify/memory/constitution.md`: the rules. They override everything else,
  including specs and your own suggestions.
- `types/jeti.lua`: the only APIs that exist. If a function isn't declared there,
  don't call it. Check the API doc, add a stub with a source note, then use it.
- `docs/jeti-api-notes.md`: runtime limits, lifecycle, persistence rules.
- `docs/examples/style/HELLO.lua`: the style reference for a complete app.
- `docs/examples/jeti-demos/`: official demos. Copy their API usage, not their
  structure.
- `src/Apps/lib/`: shared modules. Check here before writing a helper another
  app may already have.
- Voice callouts or other speech files: follow the `jeti-voice` skill
  (`.claude/skills/jeti-voice/`) so every app uses the same Piper "Amy"
  voice, file format and credits.

## Layout and naming (constitution V and VII)

```
src/Apps/AG-xxxxx.lua      one file per app ("AG-" + 1-5 chars, 8.3)
src/Apps/AG-xxxxx/         that app's sounds, images, .jsn files
src/Apps/lib/ag_xxxxx.lua  shared module, loaded with require("ag_xxxxx")
```

- **Filenames are permanent once released.** Renaming loses users' settings.
- **Asset paths** in code are absolute: `/Apps/AG-xxxxx/sound.wav`.
- **Lib modules** return a table of functions and hold no module-level state.
  One copy is shared by every app. They never register forms or windows
  themselves.
- **Changing a lib module** means listing and re-checking every app that
  uses it.

## Hard rules (summary; the constitution has the detail)

- Never call `system.registerControl`, `system.setControl` or
  `system.setProperty`. Nothing an app does may affect flight. The one
  exception is `system.setProperty("NativeDraw", 0 or 1)` (constitution
  1.4.0, for Speed Gauge and the probe), which `check.py` allows.
- Every variable and function is `local`. An app file ends with
  `return { init=..., loop=..., author=..., version=..., name=... }`.
- No `os`, `debug`, `coroutine`, `bit32`. The JETI Studio emulator has them, but
  the transmitter doesn't.
- `lcd.*` only inside registered print functions; `form.*` only while the app's
  form is open.
- `system.pSave` stores integers, short strings, SwitchItems and small arrays.
  Scale floats to integers.
- `loop()` runs every 20-30 ms: rate-limit with `system.getTimeCounter()`, and
  don't format strings or build tables per call.

## Branches

- `main` is updated **only** by a pull request from `develop`. Never commit
  or push to `main` directly, and never open a PR into `main` from any other
  branch. GitHub enforces this (a ruleset on `main` plus the
  `PR source is develop` check in `.github/workflows/main-pr-source.yml`).
- Feature work goes on `feature/NNN-name`, branched from `develop`, with the
  same `NNN-name` as the spec folder, and is merged back into `develop` by
  pull request. Never commit directly to `develop` either.
- Release by following `RELEASING.md` step by step, every time: version
  bump, PR from `develop` into `main`, tag `<script>-v<version>` (e.g.
  `AG-SpdGa-v0.3.0`), GitHub Release (`--latest=false`), then the Apps.json
  publish branch.
- Spec Kit finds the feature via `.specify/feature.json`, not the branch
  name, so the `feature/` prefix is fine.
- Ask before pushing, opening or merging pull requests, or tagging.

## Checking work

- `python tools/check.py` must pass (syntax, forbidden APIs, AG- naming, UTF-8,
  LF, no `SIM = true`).
- LuaLS diagnostics must show no errors (configured by `.luarc.json`).
- You can't run the emulator. Say what to test in JETI Studio and on a test
  model instead of claiming the app works.

## Environment

- **Target:** the DS/DC-24 family, **both the II and the first version**
  (Aaron's goal from 2026-11-05: support both unless a problem shows up).
  Design for the Lua window sizes measured **on the transmitters**, not the
  II panel's 480 × 480 or the emulator's: small 150 × 23, large 150 × 68,
  full screen 316 × 159 on the II; small 151 × 24, large 151 × 69 on the
  first version (full screen 319 × 159 there); all visible, with the title
  drawn above the window. A layout for 150 × 23 / 150 × 68 fits both.
  Check new drawing on both (the first version runs older firmware, 5.08
  on Aaron's). The JETI Studio emulator (firmware 6.04) reports 157 × 60 /
  157 × 127 / 320 × 260 with a title bar inside. Speed Gauge runs on both
  since 0.4.0 (2026-11-08), with dial images per window size, Battery
  Capacity since 0.1.0 and Flameout Alarm since 0.2.0 (2026-11-08,
  untested there). Throttle Setup Wizard is form-only and listed for both.
  A first-version transmitter's card says `"hw":679` in
  `Config/Config.jsn` (the II's says 3867); JETI Studio's catalog uses
  678/679 and 3866/3867. Details, scaling and drawing limits are in
  `docs/jeti-api-notes.md`; measure more with `tools/probe/PROBE.lua`. The
  emulator plays no Lua audio, so voice can only be tested on the
  transmitter.

- Windows, PowerShell. Spec Kit scripts are the PowerShell variants.
- The deploy target is `/Apps` on the transmitter's SD card; `src/Apps/` mirrors
  it. The emulator's copy is `%LOCALAPPDATA%\JETI-Studio\Emulator\Apps`.
