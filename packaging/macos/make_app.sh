#!/bin/bash
# Wrap a built program into ChimeraCraft.app (run on a Mac):
#   packaging/macos/make_app.sh <program> <version, e.g. 1.2.3> <ChimeraCraft.app>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
program=$1 version=$2 app=$3
rm -rf "$app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
cp "$program" "$app/Contents/MacOS/ChimeraCraft"
chmod 755 "$app/Contents/MacOS/ChimeraCraft"
cp "$here/chimeracraft.icns" "$app/Contents/Resources/"
sed "s/@VERSION@/$version/g" "$here/Info.plist.in" > "$app/Contents/Info.plist"
plutil -lint "$app/Contents/Info.plist"
# Apple silicon refuses to run unsigned programs; this signs it "ad hoc"
# (no Apple developer account, so macOS still asks the first time).
codesign --force --sign - "$app"
codesign --verify --strict "$app"
