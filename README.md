# ChimeraCraft

A desktop media encoder for converting audio and video: queue files, pick a
preset, set the output, and press start.

## What's new in 0.10.0

- **Arrange the window your way**: drag any panel by its tab (or the bar
  beside it) onto any side of another panel to split it, onto its middle or
  tab bar to group them as tabs, or to the window's outer edge for a full
  column or row. The outline shows where it will land; Esc cancels. Drag
  the dividers to resize, double-click a tab to collapse a stacked panel,
  and use the three lines (or right-click a tab) to move, group, collapse or
  close. Closed panels come back, where they were, from the **Window** menu.
  The arrangement is remembered; **Window > Reset Layout** restores the
  standard one. Path Mapping no longer needs Watch Folders open.
- **Headers and toolbars can't be covered or cut off**: every panel has a
  minimum size that dividers stop at, and everything a panel draws is kept
  inside its own frame. Tools that don't fit move, least important first,
  into a `»` menu; table text is shortened with `…`. If a window is too small
  for every panel, the workspace scrolls.
- **Choices are kept per person** (`%APPDATA%\ChimeraCraft`,
  `~/Library/Application Support/ChimeraCraft` or `~/.config/chimeracraft`),
  so language, size and layout are remembered when installed in Program Files.
- **Windows**: no longer needs the Visual C++ Redistributable.
- **macOS**: a real `ChimeraCraft.app`, plus one universal `.dmg` for Intel
  and Apple silicon; ffmpeg from Homebrew is found.
- **Smooth interface**: Export Settings inspected the video file with
  ffprobe on every frame (about 8 frames a second); it is now read once
  in the background. While encoding the window redrew about 11 times a
  second; it now keeps up with the screen, the progress bar glides, and the
  preview plays as moving video (24 frames a second) instead of one still
  every 1.5 s. Start-up and the Muxer no longer wait for other programs,
  and the Elapsed / Remaining clocks use real time. `--bench <seconds>`
  measures it.
- **The icon stays put**: ChimeraCraft was built as a console program, so
  Windows opened a terminal (with its own taskbar icon) beside it; it is now
  a normal window program. The installer's shortcuts used an icon copy that
  Windows deletes on every update; they now use the icon inside
  `ChimeraCraft.exe`, the list of installed apps shows it too, and Windows
  is asked to refresh its icons after an install or update. Linux packages
  install every icon size (16-512) and refresh the desktop's icon cache. A
  release build now stops if the icon can't be embedded.
- **Closing really stops an encode**: closing during a graphics-card encode
  could start a second, unseen encode on the processor.

## What's new in 0.9.0

- **New Muxer window, laid out like the tsMuxeR GUI** (Muxer button in
  the Queue toolbar), in ChimeraCraft's blue instead of grey. Tabs:
  **Input** (input files with add / add from queue / join / remove /
  scan, and a tracks table with tick boxes, source file, codec, language
  and track info, plus up / down / remove / remove all and per-track
  language and delay), **General** (Mux VBR / restricted VBR / CBR, VBV
  buffer), **Blu-ray** (chapters every N minutes or a custom list, first
  MPLS/M2TS number, start time, BD-ROM V3), **Split & cut** (split by
  duration or size, cut start/end), **Subtitles** (font, size, colour,
  border, line spacing, fade, bottom offset), **About** and **BDMV folder
  -> ISO** (prepares the disc image job and hands it to DiscCraft).
  Underneath: **Output** (TS / M2TS / MKV muxing, Blu-ray ISO, Blu-ray
  folder, AVCHD folder, Demux) with file name and Browse; the **Meta
  file** built live from the settings (or edited by hand); and Start
  muxing, Add to queue, Queue (n)..., Scan, Save meta file and Open meta
  file. Files dropped on the window become inputs.
- **Runs with tsMuxeR or ffmpeg**: when tsMuxeR is installed (next to
  ChimeraCraft, in Program Files, on PATH or via `TSMUXER_PATH`) the
  window runs it with the meta file, for every output including Blu-ray
  and AVCHD discs. Without it, TS/M2TS/MKV muxing, splitting, cutting,
  joining and demuxing run through ffmpeg (stream copy, nothing
  re-encoded); tracks keep their real PIDs / track numbers in the meta
  file.
- **Nothing crosses a panel frame**: every panel's toolbar, table and
  text now sits a few pixels inside its frame instead of touching or
  overlapping the frame and tab-strip lines.

## What's new in 0.8.0

- **Video preview while encoding**: the Encoding panel shows a live
  picture of the video at the point the encode has reached (refreshed
  every 1.5 s, with the position and length underneath). **Larger
  preview** opens it in its own resizable Encoding Preview window. Without
  ffmpeg (preview mode) a colour-bar test picture with a moving playhead
  is shown instead; audio-only files say so.
- **Closing the program stops its conversions**: an ffmpeg encode that
  was still running no longer carries on unseen after ChimeraCraft closes.
- **Sharper, sturdier icon file**: the Windows `.ico` now stores the small
  sizes (16-128, including 20/40/96 for display scaling) as classic bitmaps
  and only the 256 size as PNG, the layout Microsoft recommends. Some parts
  of Windows showed a blank or garbled icon for the old all-PNG file.
  Regenerate with `python packaging/make_icon.py`.

- **Send to DiscCraft**: ChimeraCraft makes Blu-ray-compatible files but
  does not burn discs. In the Blu-ray Authoring window's Output tab,
  **Send to DiscCraft** writes a `<name>.disccraft.json` sheet (every
  built file with its role) and opens DiscCraft with it, so DiscCraft can
  author and burn the disc. ChimeraCraft finds DiscCraft automatically (next
  to this program, in Program Files / Applications / PATH, or
  `DISCCRAFT_PATH`), or you can type its location. Tick "Send to DiscCraft
  automatically" to hand off after every successful build.
- **Exact Dolby TrueHD timing**: the TrueHD + AC-3 lacer now reads every
  access unit (not just major-sync blocks) and recognises the real
  `0xF8726FBA` major sync. Each unit lasts exactly 1/1200 s (40/80/160
  samples at 48/96/192 kHz; 40/44100 s in the 44.1 kHz family), i.e. 75
  ticks of the 90 kHz Blu-ray clock. Each 1536-sample AC-3 frame (2880
  ticks) is placed at the first TrueHD unit boundary at or after its start
  time, using exact integer sample positions, so the two realign exactly
  every 5 AC-3 frames (192 TrueHD units, 160 ms). The sync map CSV now lists
  both PTS values and which frames align exactly.
- **Preset groups start closed** in the Preset Browser.
- **The icon keeps its picture**: on Windows the window library only set
  the large (taskbar / Alt+Tab) icon if the window had focus at that
  moment, and the window class had no icon to fall back on, so the picture
  could turn into the blank default. ChimeraCraft now loads the icon built
  into the `.exe` at the right sizes, sets the large, small and
  window-class icons itself, and puts them back if anything resets them.
  On Linux the window id now matches its menu entry (`chimeracraft`), so
  docks and taskbars show the picture too.
- **Linux builds use glibc, with native installers**: the Linux downloads
  are now standard dynamically linked builds (`x86_64-unknown-linux-gnu`,
  `aarch64-unknown-linux-gnu`) packaged as `.tar.gz`, `.deb`, `.rpm` and a
  new **AppImage** (linuxdeploy), so graphics and windowing libraries load
  cleanly on Ubuntu, Fedora and similar. Windows builds officially target
  Windows 10 and 11.

## What's new in 0.7.3

- **Fully automatic releases**: pushing a version tag (for example
  `v1.0.0`) now compiles, packages and publishes everything in one
  GitHub Actions run (`.github/workflows/release.yml`) — no separate
  manual release script. The workflow first checks its own syntax,
  trigger, permissions and target list, then builds all seven targets
  (Windows `.zip` for `x86_64-`, `i686-` and `aarch64-pc-windows-msvc`;
  macOS `.tar.gz` for `x86_64-` and `aarch64-apple-darwin`; Linux
  `.tar.gz` for `x86_64-` and `aarch64-unknown-linux-musl`), writes
  `SHA256SUMS.txt`, and uploads every archive to the GitHub Release it
  creates (`gh release create` / `gh release upload` with
  `GITHUB_TOKEN`, `permissions: contents: write`).
- **Portable Linux builds**: the Linux downloads are now static musl
  binaries instead of distro-glibc builds, so they run on any mainstream
  distribution. Each build checks that the binary really is statically
  linked before packaging.

## What's new in 0.7.2

- **The icon works everywhere**: the cat-and-dog picture was checked in
  every place an icon is used. The program file icon (File Explorer,
  taskbar) and the running window icon already used it, but the Windows
  installer shortcuts and the Linux menu/installer icon still showed an
  older placeholder picture. Those packaging icons are now regenerated
  from the same picture (`python packaging/make_icon.py`), so the
  installer, shortcuts and Linux packages match the program.

## What's new in 0.7.1

- **Browse no longer freezes the app**: folder listings now load in
  the background (the window shows "Opening folder..." and Cancel
  stays responsive), the drive list is read from Windows without
  touching each drive, and typing in the Browse filter no longer
  re-reads the folder. Very large folders open instantly with a
  note in the window.

## What's new in 0.7.0

- **Solid blue interface**: the deep navy-blue look is fully opaque
  again — nothing from behind the window shows through the panels —
  with the gold focus border and gold queue links.
- **Scalable interface**: Window menu (or the percentage button in the
  menu bar) scales the whole window — panels, buttons and fonts —
  from 75% to 200% (Ctrl `=` / `-` / `0` shortcuts too); the size you
  pick is remembered next time.
- **Dolby Atmos presets** in the preset browser, with height-object
  layouts (5.1.4 / 7.1.4 streaming MP4).

- **Graphics-card (GPU) encoding**: tick **Use GPU** in the queue
  toolbar (on by default) and H.264, HEVC and AV1 pictures encode on
  the graphics card instead of the regular processor — much faster.
  The app detects which hardware encoders the installed FFmpeg offers
  (NVIDIA NVENC, Intel Quick Sync, AMD AMF, Apple VideoToolbox or
  Linux VAAPI), shows the card it found (e.g. in the Encoding panel),
  and lets you pick a preferred card family per file in Export
  Settings. Constant-quality and target-bitrate choices map onto each
  card's own controls, two-pass quality choices run as a single
  graphics-card pass at the same bitrate, and if the card cannot
  encode a file for any reason the regular processor finishes it
  automatically (the Encoding panel says so). Stream copy, image
  sequences and formats without a hardware encoder always use the
  regular processor path, exactly as before.
- Queue with per-file format, preset, output file and status
- Preset browser (audio-only, broadcast, camera, devices, DVD & Blu-ray,
  image sequences, web video and more) with user presets you can save
- **Help > Install FFmpeg** menu link: shows whether ffmpeg is found,
  installs it in one click on Windows (`winget`) and macOS (Homebrew),
  links to the official ffmpeg.org download page, and copies the
  terminal install command for any system
- **M2V encoding**: a video-only MPEG-2 elementary-stream (`.m2v`)
  format and presets (DVD PAL/NTSC, broadcast SD/HD) for disc
  authoring, alongside the existing **MTS/AVCHD (`.mts`)** encoding
  presets with their spec limits — dropping a `.mts` or `.m2v` file
  onto the queue picks the matching format automatically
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
app finds automatically when installed (it is not bundled). The easiest
way to install it is **Help > Install FFmpeg** inside the app; or:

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
| `…-windows-x64.msi` / `…-windows-x86.msi` / `…-windows-arm64.msi` | Windows installer packages (WiX) for the same three builds — install into Program Files with Start-menu and desktop shortcuts, or `msiexec /i <file> /qn` for a silent install |
| `…-macos-universal.dmg` | Any Mac, Intel or Apple silicon (macOS 11+) — open it and drag ChimeraCraft into Applications |
| `…-macos-apple-silicon.app.tar.gz` / `…-macos-intel.app.tar.gz` | The same app for one kind of Mac only |
| `…-linux-x64.deb` / `…-linux-arm64.deb` | Linux installer for the Debian family (Debian 12+, Ubuntu 22.04+, Mint, Pop!_OS, Raspberry Pi OS) — pulls in the X11/Wayland/OpenGL libraries it needs |
| `…-linux-x64.rpm` / `…-linux-arm64.rpm` | Linux installer for the Fedora family (Fedora 36+, RHEL, Rocky, AlmaLinux, openSUSE) — as above |
| `…-linux-x64.AppImage` / `…-linux-arm64.AppImage` | Linux, any glibc 2.35+ desktop distro — make it executable and double-click, nothing to install |
| `…-linux-x64.tar.gz` / `…-linux-arm64.tar.gz` | Linux portable build (`x86_64-unknown-linux-gnu` / `aarch64-unknown-linux-gnu`, dynamically linked against glibc 2.35+) |

**Windows** builds need Windows 10 or 11: current stable Rust's
`*-pc-windows-msvc` targets and the eframe 0.27 / winit 0.29 / glutin /
`windows-sys` stack require Windows 10+. The app's own Windows calls
(`GetLogicalDrives`, the registry theme lookup and the window-icon calls)
are ordinary Win32 APIs; the graphics-card name comes from PowerShell
`Get-CimInstance`.

**Linux** builds are standard dynamically linked glibc programs built on
Ubuntu 22.04, so they run on any distro with glibc 2.35 or newer. winit
and glutin load X11 / Wayland / xkbcommon and the OpenGL (EGL/GL) driver
from the system at runtime; the `.deb`/`.rpm` installers declare them as
dependencies and the AppImage deliberately leaves them (and the graphics
driver) to the host, so it starts cleanly on Ubuntu, Fedora and similar.
The interface uses OpenGL only, with no GTK or WebKit. The PDF manual
(`docs/ChimeraCraft-Manual.pdf`, included in every download) has a
"Which download should I pick?" table.

Unzip/extract the download for your system and run `ChimeraCraft`
(Windows: `ChimeraCraft.exe`); the `.deb`/`.rpm` packages install it into
your applications menu instead. On macOS the app is not notarised, so the
first time choose **Open Anyway** in System Settings > Privacy & Security
(before macOS 15: right-click it and choose **Open**).

## Building from source

```sh
cargo build --release
```

The binary is `target/release/chimeracraft` (Windows: `chimeracraft.exe`).
Run it with `--screenshot <file.png>` to save a picture of the window and exit.

On Windows you can also build an `.msi` installer with the [WiX
Toolset](https://wixtoolset.org/) v5 (`dotnet tool install --global wix`):
point `BinDir` at a folder holding `ChimeraCraft.exe`, the manual PDF,
`README.txt` and `LICENSE.txt` (a copy of `LICENSE`), then
`wix build packaging/windows/ChimeraCraft.wxs -arch x64 -d Version=0.7.3 -d BinDir=<folder> -o ChimeraCraft.msi`
(`-arch x86` / `-arch arm64` for the other Windows builds). The release
workflow builds all three `.msi` files automatically.

On Linux you may need the egui/winit development libraries first, e.g. on
Debian/Ubuntu:

```sh
sudo apt install libx11-dev libxcursor-dev libxrandr-dev libxi-dev \
  libxkbcommon-dev libwayland-dev libgl1-mesa-dev libegl1-mesa-dev
```

Pushing a tag such as `v1.0.0` (or running the "Release ChimeraCraft"
workflow manually) builds every platform version, packages the `.zip` /
`.tar.gz` downloads (plus `.msi` / `.deb` / `.rpm` / `.AppImage`
installers), writes `SHA256SUMS.txt` covering every file, and publishes
them all as a GitHub release — all inside the workflow run, with no
manual release script. Re-running the workflow or re-pushing a tag is
safe: the release is created if missing or updated if present, every file
is force-uploaded with `gh release upload --clobber` (same-named assets
are overwritten), files left by an earlier build of that tag are removed,
and a last step uploads once more and checks every release file against
`SHA256SUMS.txt`. Runs for the same tag queue instead of racing, and
re-run build jobs overwrite their earlier artifacts. For a local Linux build, install the GUI headers
(Debian/Ubuntu: `sudo apt install build-essential pkg-config libx11-dev
libx11-xcb-dev libxcursor-dev libxrandr-dev libxi-dev libxkbcommon-dev
libxkbcommon-x11-dev libwayland-dev libgl1-mesa-dev libegl1-mesa-dev`) and
run `cargo build --release --target x86_64-unknown-linux-gnu`.

## License

ChimeraCraft is free software: you can redistribute it and/or modify it
under the terms of the GNU General Public License as published by the Free
Software Foundation, either version 3 of the License, or (at your option)
any later version.

ChimeraCraft is distributed in the hope that it will be useful, but WITHOUT
ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
more details.

The full licence text is in [`LICENSE`](LICENSE) (GPL-3.0-or-later) and is
included in every download.
