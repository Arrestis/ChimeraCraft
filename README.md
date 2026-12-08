# ChimeraCraft

A desktop media encoder for converting audio and video: queue files, pick a
preset, set the output, and press start.

- Queue with per-file format, preset, output file and status
- Preset browser (audio-only, broadcast, camera, devices, DVD & Blu-ray,
  image sequences, web video and more) with user presets you can save
- Export settings for format, frame size, quality/bitrate and audio
  (codec, channels, sample rate) — including Dolby Atmos layouts
- Watch folders that encode new files automatically
- Interface language: click the mouth icon in the top-right of the menu bar
  and pick from every ISO 639-1 language (184) in the drop-down — type to
  search the list. The menus, panels, headers and status words switch to
  the chosen language (full word lists for the most common languages;
  rarer languages fall back to English words). Your choice is remembered
  next time you open the program.
- Splitter/muxer: split by stream copy, join numbered parts, combine
  separate video+sound files, and demux individual tracks
- Path mapping rules that relink moved source/output folders
- Blu-ray authoring: multi-track audio with language tags and sync
  offsets, native TrueHD + AC-3 lacing (`.thd+ac3` or paired streams with
  a sync map), chapters aligned to IDR/keyframes, SRT/ASS to PGS subtitle
  conversion, and a serde manifest plus tsMuxeR `.meta` for disc
  authoring (see `MIGRATION.md`)

The Blu-ray engine loads libx264, libx265 and the FFmpeg libraries at
runtime when they are installed (nothing is linked at build time); without
them it writes a full encode plan and still produces the laced audio,
subtitles, chapters and authoring files.

Built with Rust and egui. Real conversions run through ffmpeg, which the
app finds automatically when installed (it is not bundled):

- Windows: `winget install Gyan.FFmpeg`
- macOS: `brew install ffmpeg`
- Linux: `sudo apt install ffmpeg` (Debian/Ubuntu), `sudo dnf install
  ffmpeg` (Fedora/RHEL), `sudo pacman -S ffmpeg` (Arch/Manjaro), or
  `sudo zypper install ffmpeg` (openSUSE)

Without ffmpeg the app still runs in a clearly labelled preview mode.

## User manual

A full illustrated manual ships with the project as a PDF:
[`docs/ChimeraCraft-Manual.pdf`](docs/ChimeraCraft-Manual.pdf). It walks
through the window, the queue, export settings, presets, watch folders, the
Muxer and Blu-ray authoring. Rebuild it with `python docs/build_manual.py`
(needs `reportlab`).

## Downloads

Ready-made builds for every platform are on the
[Releases page](https://github.com/Arrestis/ChimeraCraft/releases). New
versions are built automatically for every platform — see
`.github/workflows/release.yml`.

| Download | For |
|---|---|
| `…-windows-x64.zip` | Windows 11 / 10, 64-bit (Intel/AMD) |
| `…-windows-x86.zip` | Windows, 32-bit (also runs on 64-bit Windows) |
| `…-windows-arm64.zip` | Windows 11 on ARM (Snapdragon/Copilot+ PCs) |
| `…-macos-apple-silicon.tar.gz` | macOS on Apple silicon (M1–M4) |
| `…-macos-intel.tar.gz` | macOS on Intel Macs |
| `…-linux-x64.tar.gz` / `…-linux-arm64.tar.gz` | Linux portable build — unpack and run, on any mainstream distro (Ubuntu, Debian, Fedora, Arch, Mint, …) |
| `…-linux-x64.deb` / `…-linux-arm64.deb` | Linux installer package for the Debian family (Debian, Ubuntu, Mint, Pop!_OS, Raspberry Pi OS) |
| `…-linux-x64.rpm` / `…-linux-arm64.rpm` | Linux installer package for the Fedora family (Fedora, RHEL, Rocky, AlmaLinux) |

Linux distros without a `.deb`/`.rpm` package (Arch, Manjaro, openSUSE, …)
use the portable `.tar.gz` build. Builds are made for Windows 10/11, recent
macOS and current Linux distros; very old systems (Windows 7/8, pre-Catalina
macOS) are not guaranteed — the 32-bit Windows build is the best bet for
older 32-bit PCs. The PDF manual (`docs/ChimeraCraft-Manual.pdf`, included
in every download) has a "Which download should I pick?" table.

Unzip/extract the download for your system and run `ChimeraCraft`
(Windows: `ChimeraCraft.exe`); the `.deb`/`.rpm` packages install it into
your applications menu instead. On macOS the app is not notarised: right-click
it and choose **Open** the first time.

## Building from source

```sh
cargo build --release
```

The binary is `target/release/chimeracraft` (Windows: `chimeracraft.exe`).
Run it with `--screenshot <file.png>` to save a picture of the window and exit.

On Linux you may need the egui/winit development libraries first, e.g. on
Debian/Ubuntu:

```sh
sudo apt install libx11-dev libxcursor-dev libxrandr-dev libxi-dev \
  libxkbcommon-dev libwayland-dev libgl1-mesa-dev libegl1-mesa-dev
```

Pushing a tag such as `v0.1.0` (or running the "Release ChimeraCraft"
workflow manually) builds every platform version and publishes them as a
GitHub release.
