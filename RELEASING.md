# Releasing an app

Follow every step, in order, each time an app is released. Each app has its
own version and tag, so do this once per app being released. The examples
use Speed Gauge (`AG-SpdGa`) 0.5.3.

Ask Aaron before each push, pull request, merge, tag or GitHub Release.

## 1. Prepare the release (feature branch)

On the feature branch, before its pull request into `develop`:

- [ ] Choose the version (`MAJOR.MINOR.PATCH`): PATCH for fixes, MINOR for
      new or changed behaviour.
- [ ] Set `local APP_VERSION = "0.5.3"` in `src/Apps/AG-SpdGa.lua`.
- [ ] Set `Version: <b>0.5.3</b>` in `docs/apps/speed-gauge.html`. Update the
      page and `docs/apps/speed-gauge.md` for anything the user sees
      differently.
- [ ] `local SIM = false` in the app (`check.py` fails on `SIM = true`).
      Bench and emulator copies may use `true`; the repo copy never does.
- [ ] If the change builds on someone else's work, credit it everywhere
      constitution VIII requires (header, settings screen, README,
      `CREDITS.md`).
- [ ] If the screens changed, replace the screenshots in `docs/apps/img/`
      and check their alt text and README captions.
- [ ] `python tools/check.py` passes and LuaLS shows no errors.
- [ ] Tick the spec's tasks in `specs/NNN-name/tasks.md`.
- [ ] Merge into `develop` by pull request.

## 2. Release (`develop` into `main`)

- [ ] Open a pull request from `develop` into `main`, wait for the
      `PR source is develop` check, and merge it.
- [ ] Tag the merge commit on `main` with an annotated tag named
      `<script>-v<version>`, its message the menu name and version:

      ```
      git fetch origin
      git tag -a AG-SpdGa-v0.5.3 -m "Speed Gauge 0.5.3" origin/main
      git push origin AG-SpdGa-v0.5.3
      ```

- [ ] Create the GitHub Release. Always `--latest=false`: the repo holds four
      apps, so the "Latest" badge must not jump to whichever app was
      released last. (GitHub can't clear the badge, only move it.)

      ```
      gh release create AG-SpdGa-v0.5.3 --verify-tag --latest=false \
        --title "Speed Gauge 0.5.3" --notes-file notes.md
      ```

      Notes, in the style of earlier releases: one line on what the app does;
      a **New in X.Y.Z:** paragraph for this version and for every version
      since the app's last GitHub Release; **What it does**; **Install**
      (JETI Studio, or the files to copy, with a link to the docs page); and
      the CC BY-SA 4.0 voice line if the app has Piper voice files.

## 3. Publish to JETI Studio (publish branch)

`make_apps_json.py` reads each app's files from its tag, so it runs only
after the tag exists.

- [ ] Branch `feature/NNN-name-publish` from `develop`.
- [ ] Set the app's `"tag"` in `tools/publish/make_apps_json.py`.
- [ ] Run `python tools/publish/make_apps_json.py` and commit `Apps.json`.
- [ ] Set the app's status in the README's app table to `Released (0.5.3)`.
- [ ] Tick the spec's publish task, if it has one.
- [ ] Merge by pull request into `develop`, then `develop` into `main`.
- [ ] Check that the live `Apps.json` on `main` shows the new version.
      Restart JETI Studio to see it there.

## 4. After the release

- [ ] Copy the tagged files to the transmitter's SD card (`/Apps`), with
      `SIM = false`, and check `APP_VERSION` in the copy.
- [ ] Note any transmitter tests still open in the spec's `tasks.md`.
- [ ] Confirm `main` and `develop` hold the same content
      (`git log origin/main..origin/develop` is empty).
