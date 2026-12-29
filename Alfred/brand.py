#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Writes a copy of the project branded as Alfred.

The upstream sources stay as they are, so upstream releases merge without
conflicts and the upstream tests keep checking the text they were written for.
Files that did not change are left alone in the copy, which keeps the Swift
compiler's incremental records valid.

Usage: brand.py <output folder>
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "Alfred" / "icon"
REPOSITORY = "https://github.com/ManolloGuedes/vorssaint-utils"

BUNDLE_ID = ("com.vorssaint.utils", "com.manolloguedes.alfred")
URL_SCHEMES = [("vorssaint-new-file", "alfred-new-file"),
               ("vorssaint-dev-new-file", "alfred-dev-new-file")]

# The name as a word of its own, also right after an escaped newline. Python's
# \b counts Chinese and Japanese characters as letters and would miss the name
# between them. Lowercase endings stay, for languages that inflect the name.
# "Vorssaint Utils" is a different, older app, and the copyright
# lines keep crediting the original author.
NAME = re.compile(r"(?:(?<![A-Za-z0-9_/])|(?<=\\n))(?<!2026 )Vorssaint(?![A-Z0-9_]| Utils)")

# Replacements in single files. Each must be found exactly once, so an
# upstream change that moves one stops the build instead of being skipped.
EXACT = {
    "build.sh": [
        ('APP_NAME="Vorssaint (Developer)"', 'APP_NAME="Alfred (Developer)"'),
        ('EXECUTABLE="VorssaintDeveloper"', 'EXECUTABLE="AlfredDeveloper"'),
        ('APP_NAME="Vorssaint"', 'APP_NAME="Alfred"'),
        ('EXECUTABLE="Vorssaint"', 'EXECUTABLE="Alfred"'),
        # Installing Alfred must not remove any Vorssaint app.
        ('for legacy in "Vorss:Vorss" "Vorssaint Utils:VorssaintUtils"; do', "for legacy in; do"),
    ],
    # AppIcon.icns is the fallback for builds without the adaptive catalog. Up
    # to 32 pixels the cuts around the bow tie blur, so those sizes use a
    # drawing without them.
    "Tools/MakeIcon.swift": [
        ("func renderAppIcon(px: Int) -> Data? {\n",
         "let smallAppIconMaster = NSImage(contentsOfFile: projectDir\n"
         '    .appendingPathComponent("Resources/Brand/AppIcon-Small.png").path)!\n\n'
         "func renderAppIcon(px: Int) -> Data? {\n"
         "    let master = px <= 32 ? smallAppIconMaster : appIconMaster\n"),
        ("appIconMaster.draw(", "master.draw("),
        ("size: appIconMaster.size)", "size: master.size)"),
        # The menu bar joins the bow tie to the A, since thin cuts blur there. Its
        # drawing is square and carries its own margins.
        ("    drawMark(into: CGRect(x: 0, y: y, width: CGFloat(width), height: ink))\n",
         "    let side = 19 * CGFloat(scale)\n"
         "    NSImage(contentsOfFile: projectDir\n"
         '        .appendingPathComponent("Resources/Brand/MenuBar.svg").path)!\n'
         "        .draw(in: CGRect(x: (CGFloat(menuBarCanvas.width * scale) - side) / 2,\n"
         "                         y: (CGFloat(menuBarCanvas.height * scale) - side) / 2,\n"
         "                         width: side, height: side))\n"),
        ("    let ink = menuBarGlyphHeight * CGFloat(scale)\n", ""),
        ("    let y = (CGFloat(height) - ink) / 2 - menuBarGlyphDrop * CGFloat(scale)\n", ""),
    ],
    "Sources/Vorssaint/Core/AppInfo.swift": [
        ("https://github.com/vorssaint/vorssaint-utils", REPOSITORY),
    ],
}

ARTWORK = {
    "Resources/Brand/AppIcon-Default.png": ICONS / "AppIcon.png",
    "Resources/Brand/logo.png": ICONS / "mark.png",
}

# Replaced as a whole, because its asset files have other names than upstream's.
ADAPTIVE_ICON = "Resources/Brand/AppIcon.icon/"

# Artwork with no upstream counterpart.
ADDED = {
    "Resources/Brand/MenuBar.svg": ICONS / "menubar.svg",
    "Resources/Brand/AppIcon-Small.png": ICONS / "AppIcon-Small.png",
    ADAPTIVE_ICON + "icon.json": ICONS / "AppIcon.icon/icon.json",
    ADAPTIVE_ICON + "Assets/glyph.svg": ICONS / "AppIcon.icon/Assets/glyph.svg",
}

TEXT_SUFFIXES = {".swift", ".sh", ".plist", ".strings", ".entitlements", ".pl"}


def source_files():
    for folder in ("Sources", "Resources", "Tools", "Tests"):
        for path in sorted((ROOT / folder).rglob("*")):
            if path.is_file() and path.name != ".DS_Store":
                yield path
    yield ROOT / "build.sh"
    yield ROOT / "CHANGELOG.md"


def branded(relative, data):
    if relative in ARTWORK:
        return ARTWORK[relative].read_bytes()
    if Path(relative).suffix not in TEXT_SUFFIXES or relative.startswith("Tests/"):
        return data
    text = data.decode("utf-8")
    for old, new in EXACT.get(relative, []):
        if text.count(old) != 1:
            sys.exit(f"{relative}: expected exactly one {old!r}, found {text.count(old)}")
        text = text.replace(old, new)
    for old, new in [BUNDLE_ID, *URL_SCHEMES]:
        text = text.replace(old, new)
    if relative != "build.sh":
        text = NAME.sub("Alfred", text)
    return text.encode("utf-8")


def main():
    output = Path(sys.argv[1]).resolve()
    written = set()
    sources = [(path.relative_to(ROOT).as_posix(), path) for path in source_files()
               if ADAPTIVE_ICON not in path.as_posix()]
    for relative, path in [*sources, *ADDED.items()]:
        target = output / relative.replace(*BUNDLE_ID)
        written.add(target)
        data = branded(relative, path.read_bytes())
        if not target.exists() or target.read_bytes() != data:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        target.chmod(path.stat().st_mode & 0o777)
    for folder in ("Sources", "Resources", "Tools", "Tests"):
        for stale in (output / folder).rglob("*"):
            if stale.is_file() and stale not in written:
                stale.unlink()


main()
