#!/usr/bin/env python3
"""Build the ChimeraCraft user manual as a PDF.

Run from the app/ folder:  python docs/build_manual.py
Output:                    docs/ChimeraCraft-Manual.pdf

Needs reportlab (pip install reportlab). The manual is written for the
person using the app, not for programmers.
"""

import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, KeepTogether, ListFlowable, ListItem,
    NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table,
    TableStyle,
)
from reportlab.platypus.flowables import HRFlowable

VERSION = "0.5.0"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ChimeraCraft-Manual.pdf")
SHOT = os.path.join(HERE, "images", "main-window.png")

# ---- brand colours (the app's TARDIS blue family) -------------------------
NAVY = colors.HexColor("#0B2A4A")
DEEP = colors.HexColor("#061A2E")
BLUE = colors.HexColor("#1F5F9E")
ICE = colors.HexColor("#D2E5F5")
GOLD = colors.HexColor("#C8902A")
INK = colors.HexColor("#17293B")
MUTED = colors.HexColor("#5A7085")
LINE = colors.HexColor("#B9CFE2")
PALE = colors.HexColor("#F2F7FC")

PAGE_W, PAGE_H = A4
MARGIN = 19 * mm


def styles():
    s = {}
    s["cover_title"] = ParagraphStyle(
        "cover_title", fontName="Helvetica-Bold", fontSize=40, leading=46,
        textColor=colors.white)
    s["cover_sub"] = ParagraphStyle(
        "cover_sub", fontName="Helvetica", fontSize=17, leading=24,
        textColor=ICE)
    s["cover_small"] = ParagraphStyle(
        "cover_small", fontName="Helvetica", fontSize=10.5, leading=15,
        textColor=colors.HexColor("#9BB9D6"))
    s["h1"] = ParagraphStyle(
        "h1", fontName="Helvetica-Bold", fontSize=19, leading=24,
        textColor=NAVY, spaceBefore=4, spaceAfter=4)
    s["h2"] = ParagraphStyle(
        "h2", fontName="Helvetica-Bold", fontSize=12.5, leading=16,
        textColor=BLUE, spaceBefore=12, spaceAfter=3)
    s["body"] = ParagraphStyle(
        "body", fontName="Helvetica", fontSize=10, leading=14.5,
        textColor=INK, spaceAfter=6)
    s["bullet"] = ParagraphStyle(
        "bullet", parent=s["body"], leftIndent=4, spaceAfter=2)
    s["small"] = ParagraphStyle(
        "small", fontName="Helvetica", fontSize=8.5, leading=11,
        textColor=MUTED)
    s["caption"] = ParagraphStyle(
        "caption", fontName="Helvetica-Oblique", fontSize=8.5, leading=11,
        textColor=MUTED, alignment=1, spaceBefore=3)
    s["toc"] = ParagraphStyle(
        "toc", fontName="Helvetica", fontSize=11, leading=20, textColor=INK)
    s["toc_head"] = ParagraphStyle(
        "toc_head", fontName="Helvetica-Bold", fontSize=19, leading=24,
        textColor=NAVY, spaceAfter=10)
    s["cell"] = ParagraphStyle(
        "cell", fontName="Helvetica", fontSize=9, leading=12, textColor=INK)
    s["cell_b"] = ParagraphStyle(
        "cell_b", fontName="Helvetica-Bold", fontSize=9, leading=12,
        textColor=NAVY)
    s["callout"] = ParagraphStyle(
        "callout", fontName="Helvetica", fontSize=9.5, leading=13.5,
        textColor=INK)
    return s


S = styles()


def p(text, style="body"):
    return Paragraph(text, S[style])


def bullets(items):
    return ListFlowable(
        [ListItem(p(i, "bullet"), leftIndent=14, value="circle") for i in items],
        bulletType="bullet", start="circle", leftIndent=14, spaceAfter=6)


def callout(title, text):
    inner = [
        Paragraph("<b>%s</b>" % title, ParagraphStyle(
            "ct", parent=S["callout"], textColor=NAVY, spaceAfter=2)),
        Paragraph(text, S["callout"]),
    ]
    t = Table([[inner]], colWidths=[PAGE_W - 2 * MARGIN])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE),
        ("BOX", (0, 0), (-1, -1), 0.8, LINE),
        ("LINEBEFORE", (0, 0), (0, -1), 3, GOLD),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def table(rows, widths, header=True):
    data = []
    for r_i, row in enumerate(rows):
        data.append([
            Paragraph(c, S["cell_b"] if (header and r_i == 0) else S["cell"])
            for c in row
        ])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
    ]
    if header:
        style += [
            ("BACKGROUND", (0, 0), (-1, 0), ICE),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, BLUE),
        ]
    t.setStyle(TableStyle(style))
    return t


def h1(text, number=None):
    label = ("%s. %s" % (number, text)) if number else text
    return [Paragraph(label, S["h1"]),
            HRFlowable(width="100%", thickness=1.1, color=GOLD,
                       spaceBefore=1, spaceAfter=8)]


def h2(text):
    return Paragraph(text, S["h2"])


# ---------------------------------------------------------------------------
# Document template: records H1 headings with their page number for the
# table of contents, and draws the page furniture.
# ---------------------------------------------------------------------------
class ManualDoc(BaseDocTemplate):
    def __init__(self, filename, **kw):
        BaseDocTemplate.__init__(self, filename, **kw)
        self.headings = []

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == "h1":
            self.headings.append((flowable.getPlainText(), self.page))


def cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    # subtle panel bands
    canvas.setFillColor(colors.HexColor("#0E3358"))
    canvas.rect(0, PAGE_H * 0.30, PAGE_W, PAGE_H * 0.28, stroke=0, fill=1)
    # emblem: a gold ring with a play triangle and waveform bars
    cx, cy, r = PAGE_W / 2, PAGE_H * 0.66, 15 * mm
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(2.2)
    canvas.circle(cx, cy, r, stroke=1, fill=0)
    canvas.setFillColor(GOLD)
    tri = [cx - 2.2 * mm, cy - 4.2 * mm, cx - 2.2 * mm, cy + 4.2 * mm,
           cx + 4.6 * mm, cy]
    path = canvas.beginPath()
    path.moveTo(tri[0], tri[1])
    path.lineTo(tri[2], tri[3])
    path.lineTo(tri[4], tri[5])
    path.close()
    canvas.drawPath(path, stroke=0, fill=1)
    # waveform under the ring
    heights = [2, 4, 6, 3, 7, 5, 2, 5, 7, 3, 6, 4, 2]
    bw = 2.2 * mm
    x0 = cx - len(heights) * bw / 2 + bw / 2
    for i, hgt in enumerate(heights):
        canvas.rect(x0 + i * bw, cy - r - 9 * mm - hgt * mm / 2, 1.2 * mm,
                    hgt * mm, stroke=0, fill=1)
    canvas.restoreState()


def body_page(canvas, doc):
    canvas.saveState()
    # header
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, PAGE_H - 12 * mm, "ChimeraCraft - Media Encoder")
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 12 * mm, "User Manual")
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, PAGE_H - 13.5 * mm, PAGE_W - MARGIN, PAGE_H - 13.5 * mm)
    # footer
    canvas.line(MARGIN, 14 * mm, PAGE_W - MARGIN, 14 * mm)
    canvas.drawString(MARGIN, 9.5 * mm, "ChimeraCraft %s" % VERSION)
    canvas.drawRightString(PAGE_W - MARGIN, 9.5 * mm, "Page %d" % canvas.getPageNumber())
    canvas.restoreState()


def make_doc(path):
    doc = ManualDoc(
        path, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=20 * mm, bottomMargin=20 * mm,
        title="ChimeraCraft User Manual", author="ChimeraCraft",
        subject="Media Encoder user manual",
    )
    frame = Frame(MARGIN, 20 * mm, PAGE_W - 2 * MARGIN,
                  PAGE_H - 20 * mm - 22 * mm, id="body")
    cover_frame = Frame(MARGIN, MARGIN, PAGE_W - 2 * MARGIN,
                        PAGE_H - 2 * MARGIN, id="cover")
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame], onPage=cover_page),
        PageTemplate(id="body", frames=[frame], onPage=body_page),
    ])
    return doc


# ---------------------------------------------------------------------------
# The manual's story
# ---------------------------------------------------------------------------
def story(toc_entries):
    st = []
    # ---------------- cover ----------------
    st += [Spacer(1, PAGE_H * 0.52)]
    st.append(Paragraph("ChimeraCraft", S["cover_title"]))
    st.append(Spacer(1, 4))
    st.append(Paragraph("Media Encoder", S["cover_sub"]))
    st.append(Spacer(1, 10))
    st.append(Paragraph("User Manual", ParagraphStyle(
        "cs2", parent=S["cover_sub"], fontSize=13, textColor=GOLD)))
    st.append(Spacer(1, 26))
    st.append(Paragraph("Version %s" % VERSION, S["cover_small"]))
    st.append(Paragraph(
        "For Windows (32-bit and 64-bit), macOS (Intel and Apple silicon) "
        "and Linux (all major distros)", S["cover_small"]))
    st.append(NextPageTemplate("body"))
    st.append(PageBreak())

    # ---------------- contents ----------------
    st.append(Paragraph("Contents", S["toc_head"]))
    if toc_entries:
        rows = []
        for title, page in toc_entries:
            rows.append([Paragraph(title, S["toc"]),
                         Paragraph(str(page), ParagraphStyle(
                             "tocp", parent=S["toc"], alignment=2))])
        t = Table(rows, colWidths=[PAGE_W - 2 * MARGIN - 18 * mm, 18 * mm])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
            ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#DCE8F2")),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))
        st.append(t)
    else:
        st.append(Paragraph(
            "The contents list is written on the second build pass.", S["body"]))
    st.append(Spacer(1, 14))
    st.append(callout(
        "How to read this manual",
        "Every chapter is a task, in the order you would normally do it: add "
        "files, choose settings, start the queue. Words in <b>bold</b> are "
        "buttons or labels exactly as they appear in the program. You do not "
        "need to know anything about programming to use ChimeraCraft."))
    st.append(PageBreak())

    # ================= 1. Welcome =================
    st += h1("Welcome to ChimeraCraft", 1)
    st.append(p(
        "ChimeraCraft is a desktop program that turns media files into other "
        "media files: it converts video and audio from one format to another, "
        "resizes and re-encodes them, extracts sound, makes files small enough "
        "for a disc, and prepares Blu-ray authoring material. It works the way "
        "a professional encoder does - you put files in a queue, choose a "
        "preset for each one, and press start - but everything is described in "
        "plain language."))
    st.append(p(
        "The window has four working areas, like the encoder it rebuilds: the "
        "<b>Queue</b> at the top left, the <b>Encoding</b> progress under it, "
        "the <b>Preset Browser</b> at the right, and <b>Watch Folders</b> (with "
        "<b>Path Mapping</b>) in the bottom right corner."))
    st.append(h2("What you can do"))
    st.append(bullets([
        "<b>Convert</b> video and audio to more than thirty formats, from "
        "H.264 and H.265 to ProRes, MP3, FLAC and Blu-ray streams.",
        "<b>Queue</b> as many files as you like and let them encode one "
        "after another, with a progress bar and a status for each.",
        "<b>Resize</b> picture and sound: frame size, frame rate, bitrate, "
        "audio codec, channels and sample rate.",
        "<b>Fit a disc</b>: split an encode into parts that fit a DVD or Blu-ray, "
        "or into equal parts.",
        "<b>Author</b>: export separate picture and sound files plus a notes "
        "sheet for Adobe Encore or DiscCraft.",
        "<b>Watch folders</b>: anything dropped into a folder is encoded "
        "automatically.",
        "<b>Mux, split, join and demux</b> existing files without re-encoding.",
        "<b>Blu-ray authoring</b>: several audio tracks with languages and sync "
        "offsets, TrueHD + AC-3 lacing, chapters on keyframes, subtitles "
        "converted to PGS, and a manifest for disc authoring.",
        "<b>Path mapping</b>: keep a queue working after files move to another "
        "drive or folder.",
    ]))
    st.append(h2("What it looks like"))
    if os.path.exists(SHOT):
        img = Image(SHOT, width=PAGE_W - 2 * MARGIN,
                    height=(PAGE_W - 2 * MARGIN) * 799 / 1510)
        st.append(img)
        st.append(Paragraph(
            "The main window: Queue and Encoding on the left, Preset Browser "
            "and Watch Folders on the right. The colours follow your "
            "computer's light or dark setting.", S["caption"]))
    st.append(PageBreak())

    # ================= 2. Getting started =================
    st += h1("Getting started", 2)
    st.append(h2("What you need"))
    st.append(bullets([
        "A Windows, macOS or Linux computer with a normal desktop.",
        "<b>ffmpeg</b> (free) for real conversions. The program also starts "
        "without it - see below - but it cannot encode without it.",
    ]))
    st.append(h2("Starting the program"))
    st.append(p(
        "Unzip the download for your system (or, on Windows, double-click "
        "the .msi installer to install properly), then start the program: "
        "<b>ChimeraCraft.exe</b> on Windows, <b>ChimeraCraft</b> on macOS and "
        "Linux. On macOS the app is not notarised: right-click it and choose "
        "<b>Open</b> the first time. If you use one of the Linux installer "
        "packages (.deb or .rpm), ChimeraCraft instead appears in your "
        "applications menu after installing, like any other program."))
    st.append(p(
        "A short splash animation shows the ChimeraCraft emblem while the "
        "program loads; click anywhere (or press a key) to skip it. The main "
        "window then appears."))
    st.append(h2("Which download should I pick?"))
    st.append(p(
        "Every release offers a build for each kind of computer. Pick the row "
        "that matches yours - the filenames all start with "
        "<b>ChimeraCraft-&lt;version&gt;</b>:"))
    st.append(table([
        ["Your computer", "Download", "Runs on"],
        ["Windows, 64-bit (most PCs today)",
         "windows-x64.zip",
         "Windows 11 and 10, 64-bit, Intel or AMD processor."],
        ["Windows, 32-bit",
         "windows-x86.zip",
         "Older 32-bit Windows, and any 64-bit Windows too. When in "
         "doubt on an older PC, this is the safe choice."],
        ["Windows on ARM (Copilot+ PCs, Snapdragon laptops)",
         "windows-arm64.zip",
         "Windows 11 on an ARM processor."],
        ["Windows installers (.msi packages)",
         "windows-x64.msi, windows-x86.msi or windows-arm64.msi",
         "The same three Windows builds as a proper installer: "
         "double-click to install into Program Files, with Start-menu "
         "and desktop shortcuts. Pick the row for your processor, just "
         "like the .zip files - or run msiexec /i with the file's name "
         "for a silent install."],
        ["Mac with Apple silicon (M1, M2, M3, M4)",
         "macos-apple-silicon.tar.gz",
         "macOS on Apple silicon."],
        ["Mac with an Intel processor",
         "macos-intel.tar.gz",
         "macOS on Intel Macs."],
        ["Linux, any distribution (portable)",
         "linux-x64.tar.gz or linux-arm64.tar.gz",
         "No installation needed: unpack and run. Works on Ubuntu, "
         "Debian, Fedora, Arch, Mint, Pop!_OS and other mainstream "
         "distros - pick x64 for a normal PC, arm64 for a Raspberry "
         "Pi 5 or ARM laptop/server."],
        ["Linux, Debian family (installable .deb package)",
         "linux-x64.deb or linux-arm64.deb",
         "Debian, Ubuntu, Linux Mint, Pop!_OS, Raspberry Pi OS."],
        ["Linux, Fedora family (installable .rpm package)",
         "linux-x64.rpm or linux-arm64.rpm",
         "Fedora, RHEL, Rocky Linux, AlmaLinux, CentOS Stream."],
    ], [44 * mm, 43 * mm, PAGE_W - 2 * MARGIN - 87 * mm]))
    st.append(Spacer(1, 4))
    st.append(p(
        "Not sure which chip you have? On Windows open <b>Settings &gt; "
        "System &gt; About</b> and look at <b>System type</b>. On a Mac "
        "choose <b>About This Mac</b> from the Apple menu - it names the "
        "chip. On Linux type <b>uname -m</b> in a terminal: "
        "<b>x86_64</b> means the x64 build and <b>aarch64</b> means the "
        "arm64 build."))
    st.append(callout(
        "Older systems",
        "The builds are made for Windows 10 and 11, recent macOS versions "
        "and current Linux distros. Very old systems (Windows 7 or 8, or a "
        "Mac from before Catalina) are not guaranteed to run the program - "
        "the 32-bit Windows build gives the best chance on an older 32-bit "
        "PC."))
    st.append(h2("Installing ffmpeg (recommended)"))
    st.append(p(
        "ffmpeg is the free engine that does the actual encoding. ChimeraCraft "
        "finds it automatically once it is installed - nothing to configure. "
        "The quickest way is built into the program: choose <b>Help &gt; "
        "Install FFmpeg</b>. That window tells you whether ffmpeg is already "
        "found, installs it for you in one click on Windows (using winget) "
        "and macOS (using Homebrew), links to the official download page at "
        "ffmpeg.org, and can copy the terminal command for your system. "
        "After installing, click <b>Re-check for FFmpeg</b> - no restart is "
        "needed. You can also install it yourself:"))

    st.append(table([
        ["System", "How to install ffmpeg"],
        ["Windows 10 / 11", "Open a terminal and run: winget install Gyan.FFmpeg"],
        ["macOS", "brew install ffmpeg"],
        ["Linux (Debian / Ubuntu family)",
         "sudo apt install ffmpeg"],
        ["Linux (Fedora / RHEL family)",
         "sudo dnf install ffmpeg"],
        ["Linux (Arch family)",
         "sudo pacman -S ffmpeg (Arch, Manjaro, EndeavourOS)"],
        ["Linux (openSUSE)",
         "sudo zypper install ffmpeg"],
    ], [32 * mm, PAGE_W - 2 * MARGIN - 32 * mm]))
    st.append(Spacer(1, 6))
    st.append(callout(
        "Without ffmpeg",
        "ChimeraCraft still opens, but it runs in a clearly labelled preview "
        "mode: it writes a complete encode plan instead of a finished file. "
        "Install ffmpeg, restart the program, and the same job produces a real "
        "file."))
    st.append(h2("Your first conversion"))
    st.append(bullets([
        "Click <b>+</b> in the Queue toolbar (or drag a file onto the window).",
        "Pick the source file in the <b>Add Source</b> dialog.",
        "Choose an output name (or keep the suggested one) and a format.",
        "Double-click the queued row to open <b>Export Settings</b> if you "
        "want to change quality, size or sound.",
        "Press the green <b>play</b> button (or File &gt; Start Queue).",
        "Follow the progress in the <b>Encoding</b> panel below the queue.",
    ]))
    st.append(PageBreak())

    # ================= 3. Main window =================
    st += h1("The main window", 3)
    st.append(p(
        "Everything is arranged in resizable panels inside one window. Each "
        "panel has a tab with its name at the top left; clicking the small "
        "close box on the tab hides it, and the <b>Window</b> menu shows it "
        "again."))
    st.append(h2("The menu bar"))
    st.append(table([
        ["Menu", "What it holds"],
        ["File", "Add Source, Browse for Files to Encode, Search for Files to "
         "Encode, Add Watch Folder, Path Mapping, Muxer, Disc / Authoring "
         "Export Settings, Blu-ray Authoring, Start Queue, Pause Encoding, "
         "Stop Encoding, Exit"],
        ["Edit", "Remove from Queue, Duplicate Selected, Clear Queue"],
        ["Preset", "Apply Selected Preset, Add Custom Preset, Remove Preset"],
        ["Window", "Show or hide the Queue, Encoding, Preset Browser, Watch "
         "Folders and Path Mapping panels"],
        ["Help", "About ChimeraCraft - the version and credits"],
    ], [22 * mm, PAGE_W - 2 * MARGIN - 22 * mm]))
    st.append(Spacer(1, 4))
    st.append(h2("The four panels"))
    st.append(table([
        ["Panel", "Where", "What it is for"],
        ["Queue", "Top left", "The list of files waiting to be encoded, with "
         "their format, preset, output file and status."],
        ["Encoding", "Bottom left", "The file being encoded right now: its "
         "details, a progress bar and the time remaining."],
        ["Preset Browser", "Top right", "Ready-made and your own presets, "
         "grouped by kind (Camera, Broadcast, DVD &amp; Blu-ray, Web Video...)."],
        ["Watch Folders", "Bottom right", "Folders that encode new files "
         "automatically."],
        ["Path Mapping", "Bottom right", "Rules that relink source and output "
         "folders when files move to another drive."],
    ], [27 * mm, 21 * mm, PAGE_W - 2 * MARGIN - 48 * mm]))
    st.append(Spacer(1, 4))
    st.append(callout(
        "Colours and theme",
        "ChimeraCraft follows your computer's light or dark setting and uses "
        "its own TARDIS-blue palette. The panels are slightly see-through, so "
        "your desktop shows gently behind the window. Text stays fully solid "
        "and readable."))
    st.append(PageBreak())

    # ================= 4. Queue =================
    st += h1("The queue", 4)
    st.append(p(
        "The queue is the list of work: every file you add becomes a row with "
        "its <b>Format</b>, <b>Preset</b>, <b>Output File</b> and <b>Status</b>. "
        "Rows encode from top to bottom."))
    st.append(h2("Adding files"))
    st.append(bullets([
        "<b>+</b> - add a source file (opens the Add Source dialog).",
        "<b>...</b> - the same dialog from a small menu.",
        "<b>Browse Files...</b> - open a folder and click files to add them, "
        "the traditional way.",
        "<b>Search Files</b> (or Ctrl+F) - search the computer for media files "
        "and tick the ones you want.",
        "Drag and drop - drop files or whole folders straight onto the window.",
    ]))
    st.append(h2("Working with rows"))
    st.append(bullets([
        "Click a row to select it (it turns brighter).",
        "Double-click a row, or click its Format, Preset or Output File text, "
        "to open <b>Export Settings</b> for that file.",
        "<b>Duplicate</b> copies the selected row with a new output name.",
        "<b>-</b> (or the Delete key) removes the selected row.",
        "<b>Filter queue</b> hides rows that do not match what you type.",
    ]))
    st.append(h2("The toolbar"))
    st.append(table([
        ["Control", "What it does"],
        ["+ / ... / - / Duplicate", "Add, add from menu, remove and copy queue rows."],
        ["Browse Files... / Search Files", "Two ways to find files to add."],
        ["Muxer", "Opens the Muxer window (mux, split, join, demux)."],
        ["Blu-ray", "Opens the Blu-ray Authoring window."],
        ["Filter queue", "Shows only rows matching the text."],
        ["Auto-Encode Watch Folders", "Encodes new files in watched folders automatically."],
        ["Stop (red square) / Start (green play)", "Stops or starts the queue."],
    ], [46 * mm, PAGE_W - 2 * MARGIN - 46 * mm]))
    st.append(Spacer(1, 4))
    st.append(callout(
        "Queue status",
        "A row starts as <b>Ready</b>. While it runs its status changes to "
        "Encoding, and when it finishes it says Done - or Failed with the "
        "reason, which you can read in the Encoding panel."))
    st.append(PageBreak())

    # ================= 5. Export settings =================
    st += h1("Export settings", 5)
    st.append(p(
        "Export Settings decides what comes out: the file type, the picture, "
        "the sound and any splitting. It opens by double-clicking a queue row. "
        "The window shows the <b>Preset name</b>, the <b>Format</b> and the "
        "<b>Output file</b> at the top."))
    st.append(h2("Video"))
    st.append(table([
        ["Setting", "What it means"],
        ["Export Video", "Include a picture in the output."],
        ["Quality", "Highest / High / Medium / Low Quality (VBR) keep a "
         "constant visual quality; Match Source follows the source; Target "
         "Bitrate (1-Pass) and (2-Pass) aim at an exact size; Stream Copy "
         "(No Re-encode) keeps the picture and sound untouched and only "
         "changes the container."],
        ["Frame size", "Quick choices from 4K down to 640x360, or type Width "
         "and Height yourself."],
        ["Frame rate", "23.976 to 60 fps, or keep the variable source rate."],
        ["Target bitrate", "How much data per second the picture may use - "
         "higher is better looking and bigger."],
    ], [30 * mm, PAGE_W - 2 * MARGIN - 30 * mm]))
    st.append(Spacer(1, 4))
    st.append(p(
        "Under the settings ChimeraCraft estimates the size of the finished "
        "file for the source you queued, so you can see what a 4K choice does "
        "before you start."))
    st.append(h2("Quick limit buttons"))
    st.append(p(
        "<b>Use DVD limits</b>, <b>Use Blu-ray limits</b>, <b>Use UHD Blu-ray "
        "limits</b> and <b>Use MTS (AVCHD) limits</b> fill in the standard "
        "picture size, bitrate, frame rate and sound settings for that kind of "
        "disc in one click."))
    st.append(h2("Disc splitting and authoring"))
    st.append(table([
        ["Setting", "What it means"],
        ["Split", "Single file (no split), Split to fit disc size, or Split "
         "into equal parts."],
        ["One part per disc", "The disc size used when splitting to fit: "
         "DVD-5, DVD-9, BD-25, BD-50, UHD BD-50 / 66 / 100."],
        ["Number of parts", "How many pieces when splitting into equal parts."],
        ["Authoring export", "None, Adobe Encore or DiscCraft: also writes "
         "separate picture and sound files plus a notes sheet to import into "
         "those disc programs."],
        ["Fit video bitrate to disc", "Lowers the bitrate so the queued title "
         "fits the chosen disc."],
    ], [36 * mm, PAGE_W - 2 * MARGIN - 36 * mm]))
    st.append(Spacer(1, 4))
    st.append(h2("Audio"))
    st.append(bullets([
        "<b>Export Audio</b> - include sound in the output.",
        "<b>Audio codec</b> - 18 choices: copy from source, AAC, MP3, AC-3, "
        "DTS, TrueHD, LPCM, FLAC, WAV, AIFF, Ogg Vorbis, Opus, MP2 and the "
        "Dolby Atmos variants.",
        "<b>Channels</b> - Mono, Stereo, 5.1, 7.1 or an Atmos layout "
        "(5.1.2, 5.1.4, 7.1.4, 9.1.6).",
        "<b>Sample rate</b> - 44,100, 48,000, 96,000 or 192,000 Hz.",
        "<b>Audio bitrate</b> - from 32 to 1536 kbps; lossless codecs do not "
        "need one.",
    ]))
    st.append(h2("Dolby Atmos shortcuts"))
    st.append(p(
        "Buttons such as <b>Atmos streaming</b> and <b>Atmos 7.1.4 (MP4)</b> "
        "fill in a matching format, codec, channels and bitrate; the height "
        "channels ride on the bed layout in <b>Channels</b>."))
    st.append(PageBreak())

    # ================= 6. Presets =================
    st += h1("Presets", 6)
    st.append(p(
        "A preset is a saved group of settings. The Preset Browser on the "
        "right lists the ready-made ones, grouped by what they are for:"))
    st.append(table([
        ["Group", "Examples of use"],
        ["Audio Only", "Extracting or converting sound."],
        ["Broadcast", "Delivery formats for TV."],
        ["Camera", "Footage from cameras and phones."],
        ["Devices", "Phones, tablets and players."],
        ["DVD & Blu-ray", "Disc-ready picture and sound."],
        ["Image Sequence", "PNG, JPEG, TIFF and DPX frames."],
        ["Web Video", "Upload-friendly files."],
        ["Flash", "Legacy web formats."],
    ], [32 * mm, PAGE_W - 2 * MARGIN - 32 * mm]))
    st.append(Spacer(1, 4))
    st.append(bullets([
        "Click a preset to select it.",
        "Use <b>Preset &gt; Apply Selected Preset</b> to copy it onto the "
        "selected queue row.",
        "<b>Preset &gt; Add Custom Preset</b> saves the current settings under your own name.",
        "<b>Preset &gt; Remove Preset</b> deletes the selected one.",
    ]))
    st.append(callout(
        "Good to know",
        "Presets fill in settings - they never touch your source files. You "
        "can always open Export Settings afterwards and change anything."))
    st.append(PageBreak())

    # ================= 7. Watch folders =================
    st += h1("Watch folders and path mapping", 7)
    st.append(h2("Watch folders"))
    st.append(p(
        "A watch folder is a folder ChimeraCraft keeps an eye on. Any new media "
        "file that appears there is added to the queue and encoded with the "
        "format and preset you chose for that folder - handy for long jobs or "
        "for a shared folder."))
    st.append(bullets([
        "File &gt; <b>Add Watch Folder...</b> (or the Watch Folders panel).",
        "Pick the folder to watch and the folder for finished files.",
        "Choose the format and preset new files use.",
        "Tick <b>Auto-Encode Watch Folders</b> in the queue toolbar to start "
        "encoding them automatically.",
    ]))
    st.append(h2("Path mapping"))
    st.append(p(
        "Path mapping relinks a queue that was built somewhere else. If a "
        "project's files lived on <b>D:\\Media</b> and now sit on "
        "<b>E:\\Archive</b>, a mapping rule rewrites the old path to the new "
        "one - for source files and output files alike - instead of you "
        "editing every row by hand."))
    st.append(bullets([
        "Open it from File &gt; <b>Path Mapping...</b> or the bottom-right panel.",
        "Each rule has a <b>from</b> (old) prefix and a <b>to</b> (new) prefix.",
        "The longest matching prefix wins, and a rule only applies inside its folder.",
    ]))
    st.append(PageBreak())

    # ================= 8. Muxer =================
    st += h1("The Muxer", 8)
    st.append(p(
        "The Muxer works on files you already have. Everything here is "
        "<b>stream copy</b>: the picture and sound are not re-encoded, so "
        "quality is unchanged and even long files finish quickly. Open it from "
        "the <b>Muxer</b> toolbar button or File &gt; Muxer."))
    st.append(h2("The four modes"))
    st.append(table([
        ["Mode", "What it does"],
        ["Mux", "Combines tracks from several files into one file, tsMuxer "
         "style: for example a video file and a separate sound file, or the "
         "picture, sound and subtitles from different sources. You choose "
         "which track goes where and in what order."],
        ["Split", "Cuts one file into numbered parts - by time, by disc size, "
         "or into equal parts - without re-encoding."],
        ["Join", "Puts numbered parts back together into one file."],
        ["Demux", "Takes a file apart into its picture, sound and subtitle "
         "tracks, each as its own file."],
    ], [20 * mm, PAGE_W - 2 * MARGIN - 20 * mm]))
    st.append(Spacer(1, 4))
    st.append(callout(
        "Why stream copy matters",
        "Re-encoding loses a little quality every time. Because the Muxer only "
        "rewraps the existing streams, a muxed or split file contains exactly "
        "the same picture and sound as the original - and the work takes "
        "seconds instead of hours."))
    st.append(PageBreak())

    # ================= 9. Blu-ray authoring =================
    st += h1("Blu-ray authoring", 9)
    st.append(p(
        "File &gt; <b>Blu-ray Authoring...</b> (or the <b>Blu-ray</b> button) opens "
        "a separate window that prepares material for a Blu-ray disc. It has "
        "four tabs: <b>Video</b>, <b>Audio</b>, <b>Subtitles &amp; Chapters</b> "
        "and <b>Output</b>."))
    st.append(h2("Video tab"))
    st.append(p(
        "Choose the engine (H.264/x264 for regular Blu-ray, H.265/x265 for UHD), "
        "the bitrate, level, frame rate, GOP and rate-control settings. "
        "ChimeraCraft checks the values against the Blu-ray limits and shows a "
        "warning when something is out of range."))
    st.append(h2("Audio tab"))
    st.append(bullets([
        "Several audio tracks, each with its own source file, language tag "
        "and sync offset.",
        "<b>TrueHD with its AC-3 core</b> can be laced into one stream "
        "(<b>.thd+ac3</b>) or kept as paired streams with a sync map - the "
        "AC-3 track is the clock.",
        "Track roles (main audio, commentary...) and bitrates are written into "
        "the manifest.",
    ]))
    st.append(h2("Subtitles & chapters"))
    st.append(bullets([
        "Import <b>SRT</b> or <b>ASS</b> subtitles; ChimeraCraft can shift them "
        "in time and turns them into Blu-ray <b>PGS</b> graphics.",
        "Chapters can come from several formats (OGM/tsMuxer, ffmetadata, "
        "plain text) and are snapped to the nearest keyframe so a disc player "
        "can seek to them exactly.",
        "Chapters that land too close together are moved forward and flagged.",
    ]))
    st.append(h2("Output tab"))
    st.append(bullets([
        "Pick the output folder and the disc name.",
        "Build writes the elementary streams, laced audio, subtitle file, a "
        "chapter list, a <b>manifest.json</b> and a <b>tsMuxeR .meta</b> file "
        "ready for disc authoring.",
        "Every file written, warning and error is listed when it finishes.",
    ]))
    st.append(callout(
        "About the codec libraries",
        "The Blu-ray engine uses libx264, libx265 and the FFmpeg libraries when they are installed, and never needs them just to open. Without them it writes a complete encode plan and still produces the laced audio, subtitles, chapters and authoring files."))
    st.append(PageBreak())

    # ================= 10. Shortcuts and command line =================
    st += h1("Shortcuts and command line", 10)
    st.append(h2("Keyboard shortcuts"))
    st.append(table([
        ["Keys", "What they do"],
        ["Ctrl+F", "Open the file search."],
        ["Delete", "Remove the selected queue row."],
        ["Enter", "Confirm a dialog's text field (for example a folder path)."],
        ["Double-click", "Open Export Settings for a queue row."],
    ], [28 * mm, PAGE_W - 2 * MARGIN - 28 * mm]))
    st.append(Spacer(1, 6))
    st.append(h2("Command line"))
    st.append(p(
        "ChimeraCraft can also be started from a terminal. The normal start "
        "takes no arguments and opens the window; one option is useful for "
        "scripts and for checking the build:"))
    st.append(table([
        ["Option", "What it does"],
        ["--screenshot FILE.png", "Starts normally, draws about 120 frames, "
         "saves a picture of the window as a PNG to that file and exits. The "
         "window opens without taking focus (and on Windows behind other "
         "windows) so it never interrupts you."],
    ], [42 * mm, PAGE_W - 2 * MARGIN - 42 * mm]))
    st.append(Spacer(1, 4))
    st.append(p("For example, on Windows:", "body"))
    st.append(Paragraph(
        "ChimeraCraft.exe --screenshot picture.png",
        ParagraphStyle("mono", fontName="Courier", fontSize=9.5, leading=13,
                       textColor=NAVY, leftIndent=8, spaceAfter=6)))
    st.append(PageBreak())

    # ================= 11. Troubleshooting =================
    st += h1("Troubleshooting", 11)
    st.append(h2("It says preview mode"))
    st.append(p(
        "ffmpeg was not found. Install it (see Getting started), close and "
        "reopen ChimeraCraft. On Windows, if you have just installed it, a new "
        "terminal or a sign-out may be needed so the program is on the path."))
    st.append(h2("Nothing happens when I press start"))
    st.append(p(
        "The start button only lights up when at least one row is "
        "<b>Ready</b>. Check that the queue has a row, that its output folder "
        "exists, and that the row is not already finished or failed."))
    st.append(h2("The output is much bigger or smaller than expected"))
    st.append(p(
        "Quality modes that keep a visual quality (Highest to Low) produce "
        "different sizes from Target Bitrate modes, which aim at an exact "
        "size. The estimate under the settings shows what the current choice "
        "will produce for this source."))
    st.append(h2("A file will not open"))
    st.append(p(
        "Some files need a specific decoder. Try ffmpeg first, and check that "
        "the file is not still being copied or downloaded. The Encoding panel "
        "shows the reason when a job fails."))
    st.append(h2("The window looks see-through"))
    st.append(p(
        "That is on purpose: the panels are drawn at 70% opacity so your "
        "desktop shows gently behind them. Text and borders stay solid."))
    st.append(h2("Nothing happens when I start the program"))
    st.append(p(
        "You most likely picked a build for a different kind of computer. "
        "Download the matching one from the table in <b>Getting started</b> "
        "above: on Windows the <b>windows-x86</b> (32-bit) build runs on "
        "almost any Windows PC, while the <b>windows-x64</b> build needs a "
        "64-bit Windows. On a Mac, Apple-silicon and Intel builds are not "
        "interchangeable. On Linux, use <b>uname -m</b> to check whether "
        "you need the x64 or the arm64 build."))
    st.append(h2("Where can I find the manual again?"))
    st.append(p(
        "It ships with the program as <b>ChimeraCraft-Manual.pdf</b> in the "
        "docs folder of the download or of the project."))
    st.append(Spacer(1, 12))
    st.append(HRFlowable(width="100%", thickness=0.6, color=LINE,
                         spaceBefore=4, spaceAfter=10))
    st.append(Paragraph(
        "ChimeraCraft %s - made with Rust and egui. "
        "Thank you for using it." % VERSION, S["small"]))
    return st


def build():
    # pass 1: no page numbers, learn where every chapter lands
    doc = make_doc(OUT)
    doc.build(story([]))
    headings = doc.headings
    # pass 2: with the real page numbers
    doc = make_doc(OUT)
    doc.build(story(headings))
    print("wrote", OUT)
    print("chapters:", len(doc.headings))


if __name__ == "__main__":
    build()
