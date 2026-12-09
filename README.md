# ChimeraCraft

A desktop media encoder for converting audio and video: queue files, pick a
preset, set the output, and press start.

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
| `…-macos-apple-silicon.tar.gz` | macOS on Apple silicon (M1–M4) |
| `…-macos-intel.tar.gz` | macOS on Intel Macs |
| `…-linux-x64.tar.gz` / `…-linux-arm64.tar.gz` | Linux portable build (static musl binary, `x86_64-unknown-linux-musl` / `aarch64-unknown-linux-musl`) — unpack and run, on any mainstream distro (Ubuntu, Debian, Fedora, Arch, Mint, …) |
| `…-linux-x64.deb` / `…-linux-arm64.deb` | Linux installer package for the Debian family (Debian, Ubuntu, Mint, Pop!_OS, Raspberry Pi OS) |
| `…-linux-x64.rpm` / `…-linux-arm64.rpm` | Linux installer package for the Fedora family (Fedora, RHEL, Rocky, AlmaLinux) |

Linux distros without a `.deb`/`.rpm` package (Arch, Manjaro, openSUSE, …)
use the portable `.tar.gz` build. That binary is statically linked (musl),
so it does not depend on the distro's libc — but winit/glutin still load
the distro's X11/Wayland and OpenGL (EGL/GL) libraries at runtime, so a
normal desktop session is required. Builds are made for Windows 10/11,
recent macOS and current Linux distros; very old systems (Windows 7/8,
pre-Catalina macOS) are not guaranteed — the 32-bit Windows build is the
best bet for older 32-bit PCs. The Windows 7 limit comes from the
toolchain and libraries, not from this app's own code (which uses no
Windows-only APIs): the current stable Rust `windows-msvc` standard
library and the eframe 0.27 / winit 0.29 / glutin stack (via
`windows-sys`) are built against a modern Windows SDK, so Windows 10 is
the practical minimum and Windows 7/8 are not tested. The PDF manual
(`docs/ChimeraCraft-Manual.pdf`, included in every download) has a
"Which download should I pick?" table.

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
`.tar.gz` downloads (plus `.msi` / `.deb` / `.rpm` installers), writes
`SHA256SUMS.txt`, and publishes them all as a GitHub release — all inside
the workflow run, with no manual release script. For a local Linux musl
build: `cargo build --release --target x86_64-unknown-linux-musl` (the
current Rust x86_64 musl target links itself; for
`aarch64-unknown-linux-musl` set
`CARGO_TARGET_AARCH64_UNKNOWN_LINUX_MUSL_LINKER=musl-gcc` with
`musl-tools` installed, as the workflow does).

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
