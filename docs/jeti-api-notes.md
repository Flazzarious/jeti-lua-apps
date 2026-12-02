# Jeti Lua API — Working Notes

A summary of the facts from the JETI DC/DS Lua API v1.5 (December 2019) that
shape how apps in this repo are written. It is not a substitute for the full
reference: run `tools/pdf2md.sh` to generate `docs/vendor/jeti-api.md` locally
(it is gitignored because the PDF is JETI's copyrighted document).

Official PDF: https://github.com/JETImodel/Lua-Apps/tree/master/Doc

> The v1.5 document predates some DS-24 v2 firmware. Anything added after
> firmware 5.0x will be missing here and from `types/jeti.lua`. When you find a
> newer API document, update both.

## Runtime

- Lua 5.3.1, built with 32-bit integers and floats (`LUA_32BITS`). Integer
  overflow happens at ±2,147,483,647, and float precision is single, about 7
  significant digits. Don't accumulate large millisecond counters in floats.
- Bitwise operators (`&`, `|`, `>>`) are native; `bit32` is absent.
- Available on the radio: `package` (no `loadlib`), `table`, `string`, `math`,
  limited `io`. Absent: `os`, `debug`, `coroutine`.
- The emulator additionally includes `os`, `debug`, `coroutine`, `socket` and
  `mobdebug`, so it will not catch use of those.
- DC/DS-24 runs up to 10 apps per model. The hard 50 kB memory cap applies to
  DC/DS-14/16, not the 24 series, but memory is still shared by all apps.
- Lua allows at most 200 local variables in one function, and the file's main
  chunk counts as one: an app with ~200 file-level `local`s won't compile
  ("too many local variables"; LuaLS reports `local-limit`). Group related
  constants and state into tables. Speed Gauge 0.3.0 is at 191 of 200.

## Target hardware (DS-24 II)

- **Screen:** JETI lists the DC/DS-24 II display as 4", 480 × 480 px, color,
  with the JUi2 interface. The original DC/DS-24 was 320 × 240; the v1.5 API
  document and most community apps assume that older screen.
- **Window sizes:** measured in the emulator with `tools/probe/PROBE.lua`
  (firmware 6.04, 2026-09-27). They match the original DS-24's layout
  (157 px ≈ half of a 320-px-wide screen), and full screen is 320 × 260,
  not a 480-px canvas. On the II, full-screen sizes 3 and 4 give the same
  area. Lua on the II
  apparently keeps the older coordinate space, and the II may scale it up on
  its larger display. Design with these numbers, not with 480 × 480.
- **Firmware:** the emulator in use runs 6.04; Aaron's DS-24 II runs 6.06
  (6.06.2463, August 2026, the latest DC/DS-24 II release as of 2026-12-02)
  and his first-version DS-24 runs 5.08.
  The emulator predates 6.05, which changed Lua behavior: each callback is
  charged against a 10 ms budget, locals are isolated per app, deep
  recursion no longer crashes, and Lua forms no longer capture the encoder
  and Enter key. Check timing and key handling on the transmitter, not only
  in the emulator.
  6.05 also added Lua functions for volume control, Bluetooth key-press
  interception and GPIO on the expansion ports. JETI has not published
  their API, so `types/jeti.lua` doesn't stub them
  ([6.05 release notes](https://jetiitalia.it/blog/note-di-rilascio-aggiornamenti-jeti-model/aggiornamenti-dcds-24-ii)).
- **Device string:** `system.getDeviceType()` returns "JETI DS-24 II" in the
  emulator (firmware 6.04, 2026-09-27). Not yet checked on the transmitter.

| Area | Size on DS-24 II (px) |
| --- | --- |
| Small telemetry window | 157 × 60 (measured) |
| Large telemetry window | 157 × 127 (measured) |
| Full screen, status bar kept (size 3) | 320 × 260 (measured) |
| Full screen (size 4+) | 320 × 260 (measured, same as size 3) |
| Size 0 ("auto") | pilot chooses: 157 × 60 or 157 × 127 (measured 2026-09-27, PROBE MODE 3) |
| App form canvas | *not yet measured* |

**What is actually visible** (emulator screenshots with the probe's ruler,
2026-09-27). On the II the desktop draws each window's title bar inside the
reported canvas, and the bottom of the canvas is clipped, so about 25 px of
the reported height never shows. Lua coordinates are scaled about 1.44x to
fill the 480-px panel (320 × 1.44 ≈ 460 px plus the frame).

| Window | Reported | Visible |
| --- | --- | --- |
| Small | 157 × 60 | 157 × ~34 |
| Large | 157 × 127 | 157 × ~101 |
| Full screen (size 3) | 320 × 260 | 320 × ~236 |

- **Font heights:** `FONT_NORMAL` 18, `FONT_BIG` 22, `FONT_MINI` 13,
  `FONT_MAXI` 40 (probe, emulator 6.04).

**The real transmitter differs from the emulator** (DS-24 II, PROBE MODE 1,
transmitter screenshot `Screen001.png`, 2026-10-03). Design for these, not
the emulator's numbers above:

| Window | Emulator reports | Transmitter reports |
| --- | --- | --- |
| Small (size 1) | 157 × 60 (~34 visible) | **150 × 23**, all visible |
| Large (size 2) | 157 × 127 (~101 visible) | **150 × 68**, all visible |
| Full screen (size 3/4) | 320 × 260 (~236 visible) | **316 × 159**, all visible (PROBE MODE 2, `Screen004/005.png`) |

- The window title is drawn **above** the reported area, not inside it, so
  nothing is hidden: don't subtract a title height on the transmitter.
- **The first-version DS-24 reports almost the same sizes** (PROBE MODE 1,
  `D:\Screen001-003.png`, 2026-11-05, Aaron's DS-24 with 2017 firmware
  files): small **151 × 24**, large **151 × 69**, title drawn above, the
  whole canvas visible (ruler to 60+). Font heights there: `FONT_NORMAL` 18,
  `FONT_BOLD` 22, `FONT_MINI` 12, `FONT_MAXI` 40. Its screen is 320 × 240,
  dark blue theme. A layout for 150 × 23 / 150 × 68 fits both models.
  Full-screen size on the first version: not measured yet.
- **Battery Capacity on the first-version DS-24** (2026-11-05,
  `D:\Screen004-014.png`): rounded rectangles, filled rectangles, alpha
  (the faint "no data" grey), `setClipping` text and `getBgColor` all work
  as on the II; Amy WAVs queued with `AUDIO_QUEUE` play. Its CPU figure
  stayed at **9 %** while drawing both windows and running a SIM profile.
- **Battery Capacity on the DS-24 II** (2026-11-05 to 11-08): queued
  `playFile` and `playNumber` calls play in order as one phrase, so a
  `playNumber` waits behind a name file queued before it (T053). Drawing
  the % twice with `setClipping` (split across the fill edge) costs no
  visible CPU: four batteries in both windows stayed within the CPU limit
  over a 30-minute run, and a Battery Capacity callout waits while Flameout
  Alarm's test alarm plays (T034, T060).
- "Full screen" is not the whole panel on the transmitter: sizes 3 and 4
  both get a titled 316 × 159 area across the top two thirds. With size 3
  the desktop's model tile still covers its lower-left corner; size 4 has
  no overlap.
- Widths tell the two apart: the emulator reports 157 / 320, the
  transmitter 150 / 316.
- Font heights on the transmitter: `FONT_NORMAL` 17, `FONT_BIG` 20–21,
  `FONT_MINI` 12, `FONT_MAXI` 38–39 (the two probes read 20/38 in the
  small/large windows and 21/39 full screen).
- **`FONT_MINI` character widths** (transmitter, PROBE MODE 6, `Screen034.png`,
  2026-11-04), from `lcd.getTextWidth(FONT_MINI, c)`: A 6, B 5, C 6, D 6,
  E 4, F 4, G 6, H 6, I 2, J 4, K 5, L 4, M 7, N 6, O 6, P 5, Q 6, R 5, S 5,
  T 5, U 5, V 5, W 7, X 5, Y 5, Z 5; digits 0–9 all 4; "-" 2, space 2,
  "%" 6. **Single characters read rounded down**: whole strings measure
  about 0.6 px per character more than their characters' sum ("FLIGHT-2"
  38 vs 33, "BRAKES-2" 40, "TELEM" 27, "100%" 21, "8.1V 0.4A" 38;
  `FONT_NORMAL` and `FONT_BOLD` "100%" both 32). Measure whole strings with
  `getTextWidth` where `lcd` is available; elsewhere add 0.6 px per
  character (Battery Capacity's label fit check).
- Lua coordinates are enlarged about 1.45× on the 480 × 480 panel (the
  316 × 159 window covers 454 × 228 screen pixels). Lines are drawn at Lua
  resolution and then enlarged, so curves built from 5° segments look
  stepped.
- **Text is drawn at the panel's own resolution** (crisp, smooth), but
  lines, polygons and renderer shapes are drawn at Lua resolution and
  enlarged without smoothing: edges show hard stair-steps about 1.5 screen
  px each. Adding points to a curve doesn't help. Renderer alpha does work
  on the device (semi-transparent glow bands blend), so a wider translucent
  pass under an edge can soften it.
- In the default drawing mode no app gets more than this area: DFM-InsP
  (MIT; studied, not copied) registered size-4 windows, cleared
  `0, 0, 319, 158`, and shipped its panel images at 318 × 159. Native
  drawing (below) is how DFM-InsP and DFM-Maps now get more.
- **`lcd.setClipping(x, y, w, h)` also moves the origin** to (x, y): after
  it, `lcd.drawImage(0, 0, img)` puts the image's corner at the clip
  rectangle's corner, not the window's. Draw at `(-x, -y)` to keep window
  coordinates. Clipping itself works on images (transmitter, 2026-10-03,
  `Screen017/018.png`). `lcd.resetClipping()` restores the window.
- **Verified on the transmitter with Speed Gauge 0.3.0 (2026-10-03/04):**
  - `system.getDeviceType()` contains "24 II" (the gauge draws, not the
    "needs DS-24 II" notice); the emulator returns "JETI DS-24 II".
  - Size-0 windows let the pilot place them at single or double size.
  - Mono 16-bit 22.05 kHz WAVs play (Speed Gauge's app voice).
  - `°` renders in `lcd.drawText` ("°F" on the gauge panel).
  - One `lcd.renderer()` reused across frames works.
  - A temperature value's unit ends in "C" or "F" and is 2–3 bytes (the
    MSpeed temperature appears in Speed Gauge's filtered sensor list).
  - Worst single-call CPU with images for the dial and arcs: 14% at speed,
    full screen.
- The transmitter can save screenshots to the SD card root
  (`Screen001.png`, 480 × 480): the quickest way to check a layout.
- **Model tile:** the desktop's model tile (model name, image, page "n/3")
  stays in the bottom-left slot on every desktop page and is drawn **over** a
  full-screen Lua window, covering its lower-left 157 × ~110. No Lua API hides
  it; whether a desktop setting or size 4 avoids it is still being checked.

### Native drawing on the DS-24 II (studied and measured 2026-11-25)

Not in API v1.5. Found in Dave McQueeney's DFM apps
(github.com/davidmcq137/JetiLuaDFM, `dev` branch, MIT; studied, not copied):

- `system.setProperty("NativeDraw", 1)` switches Lua drawing to the
  panel's own pixels, without the 1.45× enlargement;
  `system.getProperty("NativeDraw")` returns 1 then, 0 in the default
  ("compatibility") mode. DFM-Maps and DFM-InsP set it in `init()` only when
  `getDeviceType()` contains "24 II", and check `getProperty` afterwards.
  DFM-InsP also switches it back to 0 while drawing a panel made for the old
  size, so it can change at run time.
- Their full-screen images are 458 × 343 (old size 320 × 160), drawn in
  ordinary size-4 windows. Dave's renderer test apps (ColorSwap, PolyLimit,
  ImgBudget) register **size 5** windows, described as "full screen"; the
  difference from size 4 is not documented.
- A JETI-authored test app in the same repo sets it too, and also uses
  `lcd.getColor` and `system.setTelemetryButton` (not stubbed here).
- Dave's notes from the same work: since firmware 6.05 each Lua callback is
  charged its wall time against a 10 ms budget by default (the Lua console's
  time-limit multiplier raises it); a single `lcd.loadImage` can use all of
  it. A renderer polyline breaks above about 128 points. Off-screen
  rendering can swap red and blue.

**Measured on the II** (firmware 6.06, `tools/probe/PROBE.lua` modes 1, 8
and 9, 2026-11-25):

- Native sizes: small **223 × 55**, large **223 × 151**, full screen (size 4)
  **458 × 343**, size 5 the same as size 4, form **460 × 317**. Each window's
  bottom 4 px are hidden (visible 223 × 51, 223 × 147, 458 × 339). Default
  mode for comparison: 150 × 23, 150 × 68, 316 × 159, form 310 × 175.
- Native pixels are the panel's: the window's top-left is screen (11, 85).
  Fonts (N/B/M/Mx height) are 26/31/18/57, against 17/20/12/38.
- **Per app:** a default-mode probe running beside a native one kept
  `getProperty("NativeDraw") == 0` and its default sizes. One app's
  setting doesn't change another's windows.
- It covers all of the app's windows and its form, not only full screen.
- Not yet tried on the first-version DS-24 (Speed Gauge doesn't set it
  there).

## CPU figure and off-screen images (emulator, 2026-09-27)

- **The "CPU" figure in Applications → User Applications is the highest
  per-call budget use seen, not a running average.** `system.getCPU()`
  returns how much of the current call's instruction/time budget has been
  used (0–100); at 100 the transmitter kills the script. The list keeps the
  maximum, so it stays high after one heavy call (start-up, or a heavy
  window draw) until the app restarts.
- To see live per-call numbers, call `system.getCPU()` at the end of `loop()`
  and of the print function and log them (Speed Gauge was measured this way:
  init 24, loop 0–1, small/double draw 12–18, full-screen draw 27–43).
- Flameout Alarm's double-size window (12 opaque renderer polygons, 12
  thin opaque outlines, three texts) measured **5–6%** per call on the
  DS-24 II (2026-10-06, `DEBUG_CPU`): 5% armed, 6% with the FLAMEOUT
  banner. Opaque fills and outlines are cheap, as below.
- Cost follows semi-transparent anti-aliased drawing (renderer polylines with
  alpha, e.g. glow bands) far more than plain fills: removing a full-window
  `drawFilledRectangle` and the filled face polygon changed nothing, while
  removing 16 alpha glow bands halved the figure.
- **Off-screen images didn't work:** `lcd.createImage(w, h)` plus
  `lcd.renderer(image.data)` and `lcd.drawImage` produced nothing visible,
  and the figure did not drop. Don't rely on off-screen rendering.

## Emulator telemetry (LeonAirRC's Emulated Telemetry)

- Installed in the emulator's Apps folder as `emutelem.lua` with its config in
  `Apps/EmulatedTelemetry/sensors.json` (this repo's copy:
  `tools/emulator/sensors.json`). Add "Emulated Telemetry" in Applications →
  User Applications alongside the app under test.
- It replaces `system.getSensors`, `getSensorByID` and `getSensorValueByID`,
  so apps must call them through `system` each time, never a saved copy.
- Each sensor's value follows its control (`input`), mapped from −1..1 to
  `lowerBound..upperBound`. **The control fully down (exactly −1) makes the
  sensor invalid**, i.e. "sensor lost".
- It also replaces `system.playFile`, `playNumber`, `playBeep`,
  `playSystemSound` and `vibration` with `print`: in the emulator, audio and
  vibration appear as lines in the Lua console instead of sound.
  `system.stopPlayback` is **not** replaced, so a stop leaves no console
  line; it shows only as the repeating lines ending (Flameout Alarm,
  2026-10-06).
- **`io.open` in the emulator needs a relative path** (JETI Studio 6.04,
  2026-10-05, Flameout Alarm): `io.open("/Apps/AG-FlmOt/cycle.wav", "r")`
  returns nil, while `io.open("Apps/AG-FlmOt/cycle.wav", "r")` works ("r"
  and "rb" alike). The transmitter opens the absolute path (Speed Gauge's
  voice check passes there). A file-existence check should try the
  absolute path, then the same path without its leading "/". Playback keeps
  the absolute path. Speed Gauge 0.3.0's check doesn't do this yet, so in
  the emulator it always falls back to DFM's sounds and `playNumber`.
- **The emulator plays no Lua audio even without that app** (JETI Studio,
  firmware 6.04, observed 2026-10-03: `playFile` with the telemetry app
  removed was silent). Anything that must be heard, such as WAV formats and
  the pause between queued files, can only be checked on the transmitter.

## Files and names

- Apps live in `/Apps` on the SD card as `NAME.lua`, filename in 8.3 format.
- The app's identity (and all model config for it) is derived from the
  filename. Renaming = losing its telemetry windows and settings.
- `require "mod"` looks in `/Apps/lib/mod.lua`, `/Apps/lib/mod/init.lua`,
  `/Apps/mod.lua`, `/Apps/mod/init.lua`.
- Pilots' own voice files live in `/Audio/<lang>` (e.g. `/Audio/en`);
  `/Audio` itself holds JETI's system sounds (`T_*.wav`) and the language
  folders (Aaron's DS-24 II card, 2026-10-10). Put files meant for the
  transmitter's voice pickers (Sounds on event) in `/Audio/<lang>`, using
  `system.getLocale()` for `<lang>`.
- **Copying files with Jeti's `io` works**: `io.read(f, 2048)` /
  `io.write(f, data)` in chunks copied two WAVs from `/Apps/AG-TrbSt` to
  `/Audio/en` byte-exact (sizes match), and Sounds on event could pick them
  (transmitter, 2026-10-10, Throttle Setup Wizard).
- Audio: relative paths resolve under `/Audio` and `/Audio/<lang>`. Foreground
  playback (`AUDIO_IMMEDIATE`, `AUDIO_QUEUE`) is WAV only; background accepts
  MP3.

## App lifecycle

The app file returns a table: `init`, `loop`, `destroy` (5.00+), `author`,
`version`, `name`.

| Callback | When | Restrictions |
| --- | --- | --- |
| `init(code)` | Model loaded/changed (1), fresh load (0), after USB disconnect (2) | No `lcd`, no `form` |
| `loop()` | Every ~20–30 ms, not guaranteed | No `lcd`, limited `form` |
| `destroy()` | Before the Lua environment is torn down | — |
| telemetry print `(w, h)` | When its desktop window is drawn | Canvas cleared before each call |
| form init `(subformId)` | Form opened or `form.reinit()` | Build components here |
| form key `(keyCode)` | Key pressed/released while form open | `form.preventDefault()` to swallow |
| form print `(w, h)` | Form drawn | Canvas cleared before each call |

- Up to 2 telemetry windows and 2 forms per app; a form may have up to 127
  subforms, switched with `form.reinit(n)`.
- Telemetry window size: 0 auto, 1 small, 2 large, 3 full screen with status
  bar, anything else full screen without it.

## Persistence (`system.pSave` / `system.pLoad`)

- Per-model storage, loaded before `init()` runs.
- Storable: 32-bit integer, string (< 64 bytes, printable), SwitchItem, array of
  ≤ 32 integers/strings, `nil` (deletes). **No floats, no keyed tables.**
- Keys: strings < 64 bytes. Keep to ≤ 30 keys per app.
- Written on model switch or power-off, not at the call.
- `SYSTEM` and `MODEL` constants exist for data scope; v1.5 does not document
  how to pass them, so treat everything as model-scoped.
- For larger data, write a file with `io` or `json.encode`.

## Sensors and inputs

- `system.getSensors()` returns every sensor entry; `param == 0` is the sensor's
  name row. Useful in a setup form, too heavy for `loop()`.
- The receivers' own values (U Rx, Q, A1/A2) are **not** sensors on the
  transmitter: Auto-detect lists nothing for a bare receiver and
  `getSensors()` has no entry. Read them with `system.getTxTelemetry()`
  (`rx1Voltage`, `rx1Percent`, `RSSI`, ...). After a link loss the voltages
  keep their last value, while `rx1Percent` (Q) and `RSSI` drop to 0, so
  check Q before trusting a voltage (DS-24 II, PROBE MODE 7). The emulator's
  `sensors.json` can fake them as sensors, so test this on the transmitter
  (DS-24, 2026-11-05, Battery Capacity).
- **Units seen on Aaron's sensors** (DS-24 II flight log and Battery
  Capacity's lists, 2026-11-07): CBOX210 "U Accu 1/2" `V`, "I Accu 1/2" `A`,
  "Capacity 1/2" `mAh` (used); VOLTARIO "Voltage" `V`; turbine ECU "Bat."
  `V`; SW "PwrVol" `V`; MSPEED "Velocity" `m/s`. The log writes the receivers
  as "Rx1"/"Rx2" with "U Rx1" `V` and "Q" `%`, but Lua still can't list them.
- **Sensor ids fit in 32 bits and may be negative** (e.g. -1598118838):
  saving them in a `pSave` integer array round-trips fine. Don't treat a
  negative id as "unset"; Battery Capacity reserves only -1 for receiver
  voltages, and the log's 10-digit device numbers are not the Lua ids.
- `system.getSensorByID(id, param)` returns a full entry;
  `system.getSensorValueByID(id, param)` returns a lighter one (no label/unit).
  Both return `nil` if the sensor doesn't exist. Always check `.valid`.
- Type 5 is date/time (`decimals == 0` means time), type 9 is GPS (decode
  `valGPS` with bit operations, or use the `gps` library).
- `system.getInputs("P1","SA",...)` returns raw controls in −1..1 (up to 8).
- For user-assigned switches, store a SwitchItem from `form.addInputbox` and read
  it with `system.getInputsVal(item)`.
- `form.addInputbox(item, true, ...)` only *allows* a proportional control:
  the pilot still has to choose proportional (P) in the assignment dialog.
  Assigned as a switch, a stick reads only its switched states. Check
  `system.getSwitchInfo(item).proportional` (transmitter, 2026-10-10,
  Throttle Setup Wizard).
- `system.openExternal(":servoSetup")` and `(":otherProps")` open Servo
  Setup and Other Model Options over the app's form; Esc returns to the
  same form screen (transmitter, 2026-10-10).
- `getInputs("O<n>")` is the final output after Throttle Cut / Idle, and
  isn't clipped at ±1: ±125% travel reads correctly (transmitter,
  2026-10-10).
- `system.getInputs("O<n>")` reads servo outputs: a ±100% travel throttle
  read 1000–2000 µs as `1500 + 500 * v` (transmitter, 2026-10-10).

## Forms

- `form.*` works only while this app's own form is displayed.
- `form.addIntbox` is integer-only (−32768..32767); display decimals by scaling.
- Component functions return an index used with `form.setValue`,
  `form.getValue`, `form.setProperties`.
- `form.setButton(n, text, state)` labels F1–F5 (max 7 chars, or `":icon"`).
- **Key codes are bit flags** (emulator 6.04, 2026-10-10, Turbine Throttle
  Setup): `KEY_1` 1, `KEY_2` 2, `KEY_3` 4, `KEY_4` 8, `KEY_5` 16, `KEY_ESC`
  32, `KEY_ENTER` 64, `KEY_RELEASED` −2147483648 (0x80000000). The key
  handler also gets a `KEY_RELEASED` after each press.
- **F5, ESC and power close the form** unless the key handler calls
  `form.preventDefault()`. Links (`form.addLink`) are chosen with the
  rotary press (`KEY_ENTER`); pressing F5 on a link closes the app's form
  instead.
- `form.question(...)` blocks the calling code until answered, so never call it
  from `loop()` in flight.

## Audio and alerts

- `system.playNumber(value, decimals, unit, label)`: unit and label must match
  the voice pack's `numbers.jsn` entries.
- `system.playBeep(repeat, freqHz, ms)`, `system.playSystemSound(SOUND_*)`,
  `system.stopPlayback([type])`, `system.vibration(rightStick, profile)`,
  `system.messageBox(text, seconds)`.

## Timing

- `system.getTimeCounter()`: milliseconds, for intervals and rate limiting.
- `system.getTime()`: seconds since 2000-01-01.
- `system.getDateTime()`: table with year, mon, day, hour, min, sec, dst.

## Forbidden in this repo (see constitution)

`system.registerControl`, `system.setControl`, `system.setProperty`, `os.*`,
`debug.*`, `coroutine.*`, and `gpio`/`serial` output without a scoped spec.
The one `setProperty` exception is `("NativeDraw", 0)` / `("NativeDraw", 1)`
(constitution 1.4.0, see "Native drawing on the DS-24 II").
