# Speed Gauge

Spoken airspeed callouts, stall and overspeed warnings, and a speedometer
gauge for the JETI **DC/DS-24**, both the II and the original.

![Speed Gauge full screen](https://raw.githubusercontent.com/Flazzarious/jeti-lua-apps/main/docs/apps/img/speed-gauge.png)

## What it does

- **Speed callouts** in a clear voice ("eighty five miles per hour"). They
  come more often when the speed is changing and every few seconds below
  landing speed. A continuous switch gives fast number-only callouts.
- **Callouts wait for flight:** nothing is spoken until the model first
  passes "Callouts start above" (default 30 mph), and never below 5 mph.
- **Max speed callout:** "max 201 miles per hour" shortly after each new
  peak ("max 201" with *Speak number only*).
- **Warnings:** stall (at most twice per slowdown), overspeed and "airspeed
  alive", with stick vibration.
- **Gauge** for the main screen: a speed bar (single size), a small dial
  (double size) or a full-screen dial with stall, overspeed, air density,
  elevation, temperature and raw sensor speed.

  ![Speed Gauge single and double size, on the main screen](https://raw.githubusercontent.com/Flazzarious/jeti-lua-apps/main/docs/apps/img/speed-gauge-double.png)
- **Air density correction** (optional) shows true airspeed from your field
  elevation and the temperature: standard, entered by hand, or read live
  from a sensor such as the MSpeed's. See
  [how air density correction works](speed-gauge-air-density.md).
- Works with a pitot airspeed sensor (e.g. JETI MSpeed) or a GPS speed.

## Requirements

- JETI **DS-24 II / DC-24 II** (firmware 6.x; drawn in the screen's own
  pixels, so the full-screen dial uses most of the screen) or the original
  **DS-24 / DC-24** (tested with firmware 5.08).
- A telemetry sensor that reports speed. For the JETI MSpeed, there are
  [3D-printable pitot tube mounts](https://www.thingiverse.com/thing:7462814)
  on Thingiverse that the probe snaps into: a straight one for under a
  wing, and one that tilts the probe 3° nose-out for the side of a fuselage
  that curves in toward the nose.
- **Only one speed announcer.** If you used **DFM Speed Announcer**
  before, remove it in *Applications → User Applications*. With both
  installed, both speak the speed: you hear two voices, and DFM's callouts
  include the unit even when Speed Gauge's "Speak number only" is on. The
  same applies to any other speed announcer app, and to a voice
  announcement of the speed sensor set up in the transmitter's own menus.

## Installing

Installing takes a while: Speed Gauge brings its own voice, about 550
files (24 MB), mostly short audio clips, and copying them to the
transmitter is slow. Let JETI Studio finish before disconnecting.

## Setting up

1. Add **Speed Gauge** in *Applications → User Applications*.
2. Open its settings (*Applications → Speed Gauge*):
   - choose your **speed sensor** and the **units**;
   - assign a **callouts on/off switch** for normal callouts, and if you
     like a **continuous callouts switch** (spring-loaded is handy): while
     it's held you hear just the number every few seconds. Warnings sound
     when either switch is on;
   - set your model's **landing**, **stall** and **overspeed** speeds;
   - set **Gauge max** to your sensor's top speed to use its whole
     range (MSpeed: 350 km/h / 215 mph; MSpeed 450 EX: 450 km/h / 280 mph).
3. Put **Speed Gauge** (single or double size) or **Speed Gauge (full
   screen)** on a page in *Timers/Sensors → Displayed telemetry*.

Every setting has a short explanation on the settings screen. Settings are
saved per model; the max speed resets at each start-up.

## Credits and licenses

- Based on **DFM Speed Announcer** v2.1 by **DFM (Dave McQueeney)**, MIT
  license. Its warning recordings are included unmodified.
- Voice: **Piper** text-to-speech with the voice model **"Amy"** by
  Mycroft / Rhasspy. The voice files (in `/Apps/AG-SpdGa/voice/`) are
  licensed **CC BY-SA 4.0**.
- Speed Gauge itself: MIT license, Copyright (c) 2026 Aaron George.

Source, full credits and license texts:
[github.com/Flazzarious/jeti-lua-apps](https://github.com/Flazzarious/jeti-lua-apps)
