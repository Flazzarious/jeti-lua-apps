# Jeti Lua Apps

A collection of Lua apps for the JETI DS-24 transmitters (II and first
version; see each app for what it draws on which), built with a
spec-driven workflow (GitHub Spec Kit + Claude Code) in VS Code.

## Apps

| App | Script | Status | Spec | Based on |
| --- | --- | --- | --- | --- |
| Speed Gauge | [`AG-SpdGa.lua`](src/Apps/AG-SpdGa.lua) | Released (0.5.3) | [001](specs/001-speed-gauge/spec.md) | DFM Speed Announcer by Dave McQueeney (MIT) |
| Flameout Alarm | [`AG-FlmOt.lua`](src/Apps/AG-FlmOt.lua) | Released (0.3.0) | [003](specs/003-flameout-alarm/spec.md) | Original |
| Throttle Setup Wizard | [`AG-TrbSt.lua`](src/Apps/AG-TrbSt.lua) | Released (0.1.0) | [002](specs/002-turbine-throttle-setup/spec.md) | Original |
| Battery Capacity | [`AG-BatCp.lua`](src/Apps/AG-BatCp.lua) | Released (0.3.0) | [005](specs/005-battery-capacity/spec.md) | Original |

### Screenshots

Taken on a DS-24 II transmitter.

**Speed Gauge:** full screen at 162 mph, single and double size

<img src="docs/apps/img/speed-gauge.png" width="200" alt="Speed Gauge XL (full screen): dial at 178 mph, max 233, with stall, overspeed, air density, elevation, temperature and raw speed rows">
<img src="docs/apps/img/speed-gauge-double.png" width="200" alt="Speed Gauge single-size speed bar and double-size dial at 96 mph, max 219, on the main screen">

**Flameout Alarm:** armed at idle (35,000 RPM), flameout alarm, disarmed

<img src="docs/apps/img/flameout-alarm-armed.png" width="200" alt="Flameout Alarm armed at 35,000 RPM, the sweep lit up to the idle marker">
<img src="docs/apps/img/flameout-alarm-flameout.png" width="200" alt="Flameout Alarm showing the red FLAMEOUT alarm at 0 RPM">
<img src="docs/apps/img/flameout-alarm-disarmed.png" width="200" alt="Flameout Alarm disarmed at 0 RPM, the idle marker on the unlit sweep">

**Throttle Setup Wizard:** a guided step, verify passed,
the summary. Full guide:
[Throttle Setup Wizard](docs/apps/throttle-setup-wizard.md).

<img src="docs/apps/img/throttle-setup-wizard-guide-2.png" width="200" alt="Throttle Setup Wizard guided step 2: Throttle-Cut output value -100%">
<img src="docs/apps/img/throttle-setup-wizard-verify-passed.png" width="200" alt="Throttle Setup Wizard Verify: all four passed">
<img src="docs/apps/img/throttle-setup-wizard-summary.png" width="200" alt="Throttle Setup Wizard Summary: setup complete with measured values">

**Battery Capacity:** both window sizes with the shaded gauges at 84 % and
18 %, and an empty pack (red low-voltage outline). More:
[Battery Capacity](docs/apps/battery-capacity.md).

<img src="docs/apps/img/battery-capacity-main.png" width="200" alt="Battery Capacity: the flight pack at 84% in the single-size and double-size windows">
<img src="docs/apps/img/battery-capacity-alarm.png" width="200" alt="Battery Capacity: the flight pack at 7% and 21.5 V, outlined in red for the low-voltage alarm">
<img src="docs/apps/img/battery-capacity-windows.png" width="200" alt="Battery Capacity: the flight pack at 18%, filled red, in both windows">

### Speed Gauge

Speaks your model's airspeed, warns of stall and overspeed, and shows a
speedometer on the main screen. It is based on Dave McQueeney's DFM Speed
Announcer, with its callout timing and warnings kept and a gauge, air density
correction and a new voice added. It only listens and informs: it never
controls the model.

It works with a pitot airspeed sensor such as the JETI MSpeed (anything that
reports speed as a telemetry value), or with GPS speed. With GPS the warnings
use ground speed, so wind shifts them, and there is no air density
correction.

Using an MSpeed? Aaron's
[3D-printable pitot tube mounts](https://www.thingiverse.com/thing:7462814)
are on Thingiverse. The probe snaps into either version: a straight one for
under a wing, or one that tilts the probe 3° nose-out for the side of a
fuselage that curves in toward the nose.

**Setup** (Applications → Speed Gauge):

- **Speed sensor**, **sensor type** (airspeed or GPS) and **units** (mph,
  km/h, knots, m/s or ft/s). Every speed setting follows the units, and
  changing them converts the values.
- A **callouts on/off switch** for normal callouts, and optionally a
  **continuous callouts switch** for quick number-only updates (see "The
  two switches" below).
- Your model's **landing**, **stall** and **overspeed** speeds, entered as
  the model's sea-level values. The settings flag an illogical order (stall
  must be below landing, landing below overspeed).
- **Gauge max**: the top of the dial. Set it to your sensor's top
  speed to use its whole range (MSpeed: 350 km/h / 215 mph; MSpeed 450 EX:
  450 km/h / 280 mph). 0 = auto: overspeed + 15%.

The two switches:

- **Callouts on/off switch:** the normal callouts. While it's on, Speed
  Gauge speaks your speed with its unit ("eighty five miles per hour"),
  slowly when the speed is steady and more often when it changes or you
  slow down to land (details below).
- **Continuous callouts switch:** for moments when you want constant
  updates, such as a speed pass. While it's on, you hear just the number
  ("eighty five") every "Shortest interval", as long as you're
  above "Callouts start above". It takes over from the on/off switch and
  works without it. Below that speed it does nothing.
- **Warnings** (stall, overspeed, "airspeed alive") sound when either switch
  is on. With both off the app is silent, but the gauge keeps working.

| On/off switch | Continuous switch | What you hear |
| --- | --- | --- |
| off | off | Nothing; the gauge still works |
| on | off | Normal callouts and warnings |
| on or off | on, above "Callouts start above" | The number every shortest time, and warnings |
| on | on, below "Callouts start above" | Normal callouts and warnings |
| off | on, below "Callouts start above" | Warnings only |

A typical setup: the on/off switch on a two-position switch for the whole
flight, and the continuous switch on a spring-loaded switch held for a
burst of updates.

Callouts:

- In a clear voice ("eighty five miles per hour"). The interval runs from
  the **shortest** (default 2 s) to the **longest** time (default 40 s) and
  gets shorter the more the speed has changed since the last callout,
  relative to the **callout sensitivity** (default 10 mph): a steady speed
  is spoken every 40 s, a 10 mph change after about 20 s.
- Nothing is spoken until the model first passes **Callouts start above**
  (default 30 mph). After that callouts stay on for the session, so they
  continue on approach. No callout is ever spoken below 5 mph.
- **Landing speed callouts** (on by default): once the model has been above
  landing speed, slowing below it gives short number-only callouts every
  shortest time.
- **Max speed** ("max 201 miles per hour") is called about 1 s after each
  new peak, if it beats the last announced max by at least the callout
  sensitivity. The max resets at every start-up and with **Reset max
  speed**.
- **Speak number only** leaves the unit out of the speed and max callouts
  ("85", "max 201"). The startup announcement keeps it.
- A callout never starts while another is still playing.

Warnings, with stick vibration:

- **Stall** when the speed drops to the stall setting, but only after the
  model has first exceeded landing speed (so not on the ground). At most
  twice per slowdown; it re-arms above landing speed, e.g. after a
  go-around.
- **Overspeed** once each time the speed passes the overspeed setting.
- **"Airspeed alive"** once, when the model first passes "Callouts start
  above".

The gauge:

- **Single size:** current speed, max, and a speed bar with the overspeed
  zone. **Double size:** a small dial beside the speed and max. **Full
  screen** ("Speed Gauge XL"): a large dial with a numbered
  scale, max in the dial, and rows for stall, overspeed, air density,
  elevation, temperature and the uncorrected sensor speed.
- The dial's arc shows the current speed (overspeed color past the limit);
  a yellow marker stays at the session max. The colors can be changed.
- The gauge runs on the DS-24 II / DC-24 II and the original DS-24 /
  DC-24. On the II it draws in the screen's own pixels (since 0.5.0), so
  the full-screen dial uses most of the screen and every window is sharp
  and fills its tile. On other transmitters the callouts and warnings work,
  and the window shows a notice instead.

**Air density correction** (optional, airspeed sensors only). A pitot
reads low where the air is thin: about 8% at 5,000 ft on a standard day,
more when it's hot. With correction on, the shown and spoken speed, the max
and the overspeed check use true airspeed, from your **field elevation** and
the **temperature**:

- **Standard**: the standard temperature for that elevation;
- **Manual**: today's temperature, typed in;
- **Sensor**: read live from a telemetry temperature, such as the MSpeed's.
  If the reading is lost or out of range (e.g. a sensor heat-soaked in the
  sun), it falls back to standard and the gauge shows "SENSOR OUT"; it
  switches back about 10 s after a good reading returns. A sensor inside a
  warm fuselage can read higher than the outside air.

Stall, landing and "airspeed alive" keep using the sensor's own speed,
because those limits depend on air pressure, not true speed. Leave
correction off if your sensor already corrects for air density. The
formulas, a worked example and a table of corrections are in
[How air density correction works](docs/apps/speed-gauge-air-density.md).

**Voice.** Speed Gauge speaks in its own voice (Piper "Amy"), in
`src/Apps/AG-SpdGa/voice/`. Those files are licensed CC BY-SA 4.0, not MIT
(see [CREDITS.md](CREDITS.md)); [`tools/voice/`](tools/voice/README.md)
regenerates them. The **Voice** setting switches to the transmitter's own
voice, and without the voice files the app uses that automatically.

**Switching from DFM Speed Announcer?** Remove it (Applications → User
Applications) before flying with Speed Gauge. If both are installed, both
announce the speed, and DFM's callouts come in the transmitter's voice with
units, even when Speed Gauge's "Speak number only" is on. The same goes for
any other speed announcer app, and for a voice announcement of the speed
sensor set up in the transmitter's own menus.

Install = `AG-SpdGa.lua`, the `AG-SpdGa/` folder, and `lib/ag_dens.lua` and
`lib/ag_gauge.lua`. Details in [spec 001](specs/001-speed-gauge/spec.md) and
the [description page](docs/apps/speed-gauge.md).

### Flameout Alarm

Watches a turbine's RPM telemetry and sounds an urgent, repeating alarm
("Flameout! Flameout! Flameout!" and a lock tone every 5 seconds, with stick
vibration) when the engine spools down after it has been running. A
double-size window shows RPM as a segmented bar with an idle marker.

**It is advisory only.** It never controls the model or the engine. It does
not replace the ECU's own failsafe, shutdown or auto-restart logic, or the
pilot's own monitoring.

**It only works if the turbine's RPM reaches the transmitter as a normal
telemetry sensor**, i.e. you can pick it in the transmitter's sensor list.
What is known per ECU brand ([research](specs/003-flameout-alarm/research.md#r1-how-ecus-deliver-rpm-to-a-jeti-transmitter)):

| ECU | RPM as a telemetry sensor |
| --- | --- |
| JetCat | Yes, through JetCat's, VSpeak's, Digitech's or CB-Electroniks' Jeti converter |
| Xicoy (V6/V10, also JetsMunt) | Yes, through the Xicoy telemetry adapter (sensor group "Turbine") |
| KingTech | Yes, through the KingTech telemetry unit or a VSpeak/Digitech converter |
| Swiwin | Yes, through VSpeak's Swiwin converter. Direct connection: unconfirmed |
| JetCentral | Unconfirmed: the Telemetry Adapter V2 uses its own Lua app |
| Enjet Power | Unconfirmed |

RPM shown only on a JetiBox screen, or only inside another maker's Lua app,
can't be used. Swiwin users: set the receiver's output period to 11-13 ms,
not "Auto" (a known Swiwin ECU issue, unrelated to this app).

**Setup** (Applications → Flameout Alarm). Monitoring stays off until three
things are set:

- **RPM sensor.** If the ECU sends RPM in units other than RPM (e.g.
  thousands), set **Sensor scale** so **Live RPM** reads true engine RPM.
- **Idle RPM**, typed from the ECU's setup, in thousands (35.0 = 35,000
  RPM). Compare it with **Live RPM** at idle. Too high, and the app arms only
  on a run-up and a relight won't clear the alarm until you open the
  throttle. Too low, and the alarm comes later and a restart clears it
  sooner.
- **Cut switch**, assigned in its Cut (engine off) position. Moving it to Cut
  disarms the app silently and is the only way to silence an alarm.

How it decides:

- A turbine start overshoots idle and slowly settles back down, so the app
  arms on an **arming threshold** below idle (default 90%) held for the
  arming time (3 s). The arming threshold must stay above any RPM the engine
  reaches before it runs on its own; raise the percentage if your engine's
  start or auto-restart comes close to it.
- RPM below the **flameout threshold** (default 70% of idle) for the
  detection delay (1 s) starts the alarm. A throttle chop to idle stays
  above it.
- During an ECU auto-restart the alarm keeps going; it clears once RPM holds
  the arming threshold for the arming time.
- If telemetry stops for the telemetry-loss delay (2 s), the app says "Engine
  telemetry lost" instead of alarming.

A **Test alarm** switch plays the real alarm on the ground (not while armed).
The sounds in `src/Apps/AG-FlmOt/` are generated with
[`tools/voice/make_flameout.py`](tools/voice/README.md) and licensed CC BY-SA
4.0, not MIT. Install = `AG-FlmOt.lua` plus the `AG-FlmOt/` folder. Runs on the
DS/DC-24 II and, since 0.2.0, the first-version DS/DC-24 (still being tested
there).

### Throttle Setup Wizard

Sets up a turbine's throttle on **one two-position safety switch**: **CUT**
(Throttle Cut, engine off) or **RUN** (Throttle Idle, the engine may run).
It's simpler and safer than the old habit of clicking the throttle trim down
to stop and up to arm; Xicoy's manual warns that digital trims cause an
unstable idle and a slow emergency shutdown.

The app guides the transmitter's own setup and then **proves it** by
measuring the throttle signal:

- **One recommended setup:** Max negative/positive −80/80, Throttle-Idle
  offset 20%, Throttle-Cut output value **−100%** (**−125% for Xicoy**).
  Tested with KingTech, Swiwin and Xicoy ECUs; should work with most others.
- **Guided setup:** five steps with the exact values, each with an **Open**
  button that jumps to the transmitter menu.
- **Verify:** an output check, then the four switch/stick positions,
  including CUT with the stick at full. Each failure names the setting to
  fix.
- **Failsafe:** the receiver's throttle output on **Out OFF**, confirmed by a
  hand test before the setup counts as complete.
- **Optional voice callouts** "Turbine off" / "Turbine on", copied to the
  transmitter's voice folder for its Sounds on Event.

**It only reads and instructs.** It can't change any setting (constitution
I): the pilot makes each change. Use it on the bench with the engine unable
to start, remove it from the model once the setup passes, and **always
re-learn the ECU** (Teach RC) afterwards. Full guide, including the setup by
hand: [Throttle Setup Wizard](docs/apps/throttle-setup-wizard.md).

The voice files in `src/Apps/AG-TrbSt/` are generated with
[`tools/voice/make_turbine.py`](tools/voice/README.md) and licensed CC BY-SA
4.0, not MIT. Install = `AG-TrbSt.lua` plus the `AG-TrbSt/` folder. Tested on
the DS-24 II and listed for the first-version DS/DC-24 too (form screens only;
still being tested there); other older DC/DS transmitters should work but are
untested.

### Battery Capacity

Shows up to four battery packs per model (receiver, turbine ECU, landing
gear, brakes, lights, aux or flight packs) as solid battery gauges and
speaks when a pack needs attention, naming the pack every time:
"receiver two, 30 percent", "flight, low voltage, 3 point 5 8 volts per
cell".

- **Two windows:** a small one with one battery on its side, and a
  double-size one with up to four upright batteries. Each fills in green,
  yellow, orange or red by % remaining; current (or voltage) is shown under
  each. Both window titles can be renamed in the settings.
- **Any capacity sensor:** mAh consumed (e.g. MUI, Central Box), % remaining,
  or voltage alone (estimated from each chemistry's resting voltage curve).
- **Callouts:** up to four capacity levels per pack (the lowest repeats), a
  low-voltage alarm per cell or per pack with a flashing red outline, an
  optional current alarm, session max current (as in Speed Gauge) and an
  optional "pack not full" check when a pack is connected.
- **Smart defaults** from the pack's category and chemistry (LiPo, LiHV,
  Li-ion, LiFe, NiMH/NiCd); everything can be changed.

**It only listens and informs.** It never controls the model, and it doesn't
replace the transmitter's own receiver-voltage alarm.

**Give each pack a voltage sensor if you can.** When telemetry drops out and
comes back, the app has to tell a pack swap (reset the callouts) from a
brown-out (keep them); an mAh sensor that restarts at 0 looks like a full
pack either way, and the voltage settles it. A gauge driven by voltage alone
is a resting estimate: it reads low under load and is coarse in the flat
middle of LiFe and NiMH packs.

**Setup** (Applications → Battery Capacity): Add battery, pick the category,
chemistry, cell count, capacity (mAh) and the capacity sensor; the
thresholds fill in.

**Sensor behaviour worth knowing:**

- **Receiver voltages.** The transmitter doesn't list a receiver's own
  voltage as a sensor, so the capacity and voltage lists start with
  "Receiver 1 voltage", "Receiver 2 voltage" and "Backup Rx voltage" (read
  from the transmitter's receiver telemetry). They count as lost as soon as
  that receiver's signal quality drops to 0, because the transmitter keeps
  showing the last voltage after a link loss.
- **The voltage sensor fills in for the %.** With no capacity sensor, or an
  mAh sensor while the pack's capacity (mAh) is still 0, the % comes from
  the voltage sensor. A missing capacity flashes a "Capacity (mAh) not set"
  reminder on the battery's screen until you enter it.
- **Every battery needs a voltage sensor.** Without one (or a capacity
  sensor in V), the battery's screen flashes "Voltage sensor not set" and
  the main screen marks it "SETUP!". The same mark shows for a missing
  capacity (mAh).
- **mAh counters start from the voltage.** A Central Box keeps its mAh
  count across power-ups, so the app doesn't read the count as "used from
  full". At power-on it takes the pack's % from its resting voltage (100 %
  without a voltage sensor), then subtracts what the counter adds. A
  partly charged pack starts where it really is, and a counter reset
  doesn't make the % jump.
- **Central Box packs: use U Accu.** Behind a Central Box the receiver
  measures the box's regulated output, not the pack. Pick "U Accu 1" and
  "U Accu 2" as the voltage sensors, not the receiver voltages.
- **Current or voltage under each battery.** The four-battery window shows
  the current when a current sensor is set, otherwise the pack voltage.
  Leave the current sensor at (none) to see the voltage, e.g. for receiver
  packs on a Central Box.

"Show all settings" on a battery shows the colour bands, voltages, delays
and repeat limits. With the transmitter's voice (or without
the voice files), each battery can play its own name file before the number.

The gauges are shaded glass batteries with metal caps, drawn from images
in `src/Apps/AG-BatCp/img/` (original artwork, MIT, made by
[`tools/battery/make_battery.py`](tools/battery/make_battery.py); details in
[spec 007](specs/007-battery-gauge-images/spec.md)). Without the `img/`
folder the app draws plain outlined gauges instead.

The voice files in `src/Apps/AG-BatCp/voice/` are generated with
[`tools/voice/make_batcap.py`](tools/voice/README.md) (numbers shared with
Speed Gauge's set) and licensed CC BY-SA 4.0, not MIT. Install =
`AG-BatCp.lua`, the `AG-BatCp/` folder and `lib/ag_peak.lua`. The gauges
work on the DS/DC-24 II and the first-version DS/DC-24; the callouts work on
any DC/DS transmitter. Details
in [spec 005](specs/005-battery-capacity/spec.md).

## Install with JETI Studio

1. In JETI Studio open **File → Configuration**, and add this line to the
   list of Lua app sources:

   ```
   https://raw.githubusercontent.com/Flazzarious/jeti-lua-apps/main/Apps.json
   ```

2. Connect the transmitter by USB. The released apps appear in JETI
   Studio's Lua app list; select one and install it.

Each app installs exactly its released version (its files come from the
release tag). Descriptions: [Speed Gauge](docs/apps/speed-gauge.md),
[Flameout Alarm](docs/apps/flameout-alarm.md),
[Throttle Setup Wizard](docs/apps/throttle-setup-wizard.md),
[Battery Capacity](docs/apps/battery-capacity.md).

For maintainers: releasing and publishing follow
[RELEASING.md](RELEASING.md).

Apps here are for telemetry, timers, announcements and displays only. Nothing
in this repo may control surfaces, throttle or any flight function. See the
constitution: [`.specify/memory/constitution.md`](.specify/memory/constitution.md).

## Layout

```
.specify/memory/constitution.md   Rules every spec, plan and task inherits
.luarc.json                       LuaLS config (Lua 5.3, globals are errors)
.vscode/                          Editor settings, recommended extensions
types/jeti.lua                    LuaLS stubs for the Jeti API (v1.5 + notes)
docs/jeti-api-notes.md            The API facts that shape how apps are written
docs/examples/style/HELLO.lua     Style reference app (not deployed)
docs/examples/                    Other reference code, incl. official Jeti demos
docs/vendor/                      Generated full API text (gitignored)
specs/NNN-<feature>/              spec.md, plan.md, tasks.md per feature
RELEASING.md                      Release and publish checklist, every release
src/Apps/                         Mirrors /Apps on the transmitter SD card
  AG-xxxxx.lua                    One script per app
  AG-xxxxx/                       That app's sounds, images, language files
  lib/ag_xxxxx.lua                Shared modules, require("ag_xxxxx")
tools/check.py                    Syntax, forbidden-API, naming, encoding, SIM checks
tools/pdf2md.py                   Converts Jeti's API PDF for local reference
tests/test_ag_dens.lua            Optional desktop test for the density module (any Lua 5.3)
tests/test_ag_peak.lua            Optional desktop test for the spike-filtered max module
tools/probe/PROBE.lua             Dev tool: prints the screen/window sizes in the emulator
```

### Multiple apps, one repo

- **Names.** Every app script is `AG-` plus up to 5 letters or digits, so it
  fits the transmitter's 8.3 limit and stays grouped apart from other
  authors' apps (`DFM-*`, `RCT-*`). The menu name is separate and can be
  anything. A released filename is never changed, because the transmitter
  ties each model's settings for an app to its filename.
- **Shared code** goes in `src/Apps/lib/` as `ag_xxxxx.lua`. One copy is loaded
  and shared by every app, so modules hold no state of their own.
- **Specs are per feature, not per app.** A new app and a later change to an
  existing app each get the next number in `specs/`.
- **Deploying.** Copy the app's script, its `AG-xxxxx/` folder, and any `lib/`
  modules it uses.

## First-time setup

1. **VS Code extensions.** Open the folder and accept the recommended
   extensions (Lua by sumneko, EditorConfig). LuaLS reads `.luarc.json`, so
   diagnostics also work from the command line and for agents.
2. **Spec Kit.** This repo already contains the constitution. Install the
   Spec Kit version the repo's files were made with (`speckit_version` in
   `.specify/init-options.json`; the weekly update bumps both). An older
   `specify` can replace newer files with old ones. Commit before
   initializing, because `--force` may replace managed files:
   ```bash
   uv tool install specify-cli --force --from git+https://github.com/github/spec-kit.git@v1.5.1
   specify integration status                  # expect "Modified managed files: 0"
   specify init --here --force --integration claude --script ps
   git diff .specify/memory/constitution.md   # restore with git checkout if replaced
   ```
3. **Full API reference (optional, recommended for agents).**
   ```bash
   pip install pypdf
   python tools/pdf2md.py
   ```
   This writes `docs/vendor/jeti-api.md`. It's gitignored because the PDF is
   JETI's copyrighted document.
4. **Lua 5.3 compiler (recommended).** `tools/check.py` uses `luac5.3`,
   `luac53` or `luac` from PATH for syntax checks, only if it reports Lua 5.3,
   and skips that step with a warning otherwise. On Windows, from an admin
   PowerShell: `choco install lua53`. Don't use Lua 5.4 (e.g. winget's
   `DEVCOM.Lua`): it accepts syntax the transmitter's Lua 5.3 rejects.

## Workflow

1. `/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`
   for each feature under `specs/`.
2. Implement in `src/Apps/` following the naming rules above.
3. `python tools/check.py` must pass. LuaLS must show no errors.
4. Run in the JETI Studio DS-24 II emulator: copy the app into
   `%LOCALAPPDATA%\JETI-Studio\Emulator\Apps`. For sensors, use LeonAirRC's
   [Emulator Telemetry](https://github.com/LeonAirRC/Jeti-Lua-Apps) app.
   Remember the emulator has `os`, `debug` and `coroutine`; the radio does not.
5. Copy the app to `/Apps` on the transmitter's SD card (it mounts as USB mass
   storage). Optionally ship `.lc` bytecode compiled by the matching
   firmware/emulator version; `.lc` files are never committed.
6. First real run on a dedicated test model.

## Branching

| Branch | From | Merges into | Holds |
| --- | --- | --- | --- |
| `main` | | | Released versions only. Every commit is a release, tagged |
| `develop` | `main` | `main`, by pull request only | Finished features waiting for a release |
| `feature/NNN-name` | `develop` | `develop`, by pull request | One spec's work, e.g. `feature/001-speed-gauge` |

`main` is updated **only** by a pull request from `develop`; GitHub enforces
this (a ruleset on `main` and the `PR source is develop` check in
`.github/workflows/main-pr-source.yml`). Version bumps and last fixes happen
on the feature branch or on `develop` before that pull request; there are no
release or hotfix branches.

- A feature branch uses the same `NNN-name` as its `specs/` folder, and
  carries that spec from `/speckit-specify` through `/speckit-implement`.
- Merge a feature into `develop` only after `tools/check.py` passes and the
  quickstart's emulator scenarios have been run.
- Tag releases on `main` as `<script>-v<version>`, e.g. `AG-SpdGa-v1.0.0`,
  matching the app's `version` field. Each app has its own version.
  Follow [RELEASING.md](RELEASING.md) for every release.
- Never commit directly to `main` or `develop`.

## Style reference: HELLO.lua

`docs/examples/style/HELLO.lua` is a small flight timer started by a
user-assigned switch. It is not deployed, but `check.py` and LuaLS still check
it. It demonstrates the conventions every app follows: lifecycle, a settings
form, `pSave`/`pLoad`, a telemetry window, rate-limited `loop()` and cached
display strings.

## API coverage

`types/jeti.lua` follows the JETI DC/DS Lua API v1.5 (December 2019). DS-24 v2
firmware may add functions that aren't in it. Entries marked `UNVERIFIED` were
inferred where the PDF is silent. When a newer API document turns up, update
the stubs and `docs/jeti-api-notes.md` together.

## Contributing

Bug reports, test results from your transmitter and pull requests are
welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the
[Code of Conduct](CODE_OF_CONDUCT.md). Report anything that could affect
flight privately, as described in [SECURITY.md](SECURITY.md).

## Credits

Speed Gauge is based on **DFM Speed Announcer** by DFM (Dave McQueeney),
[github.com/davidmcq137/JetiLuaDFM](https://github.com/davidmcq137/JetiLuaDFM).
Much of its behavior comes from that app, and this rewrite wouldn't exist
without it. See [CREDITS.md](CREDITS.md) for all credits and license notices,
including JETI's demos.

## License

MIT. See [LICENSE](LICENSE). Anyone may use, modify and share these apps, as
long as they keep the copyright and license notice. Apps derived from other
people's work also carry those authors' notices, listed in
[CREDITS.md](CREDITS.md). Third-party code copied unmodified into
`docs/examples/` (JETI's demos, DFM Speed Announcer) keeps its own license,
stated in each file.

## References

- Official apps and demos: https://github.com/JETImodel/Lua-Apps
- Community apps and emulator telemetry: https://github.com/LeonAirRC/Jeti-Lua-Apps
- Best practices: https://www.rc-thoughts.com/2016/09/lua-for-jeti-considerations-and-best-practices/
- Lua 5.3 manual: https://www.lua.org/manual/5.3/
