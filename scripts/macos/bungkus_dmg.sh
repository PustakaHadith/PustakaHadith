#!/usr/bin/env bash
# bungkus_dmg.sh — susun .app + symlink Applications -> DMG (hdiutil, tiada brew).
# Guna: bash scripts/macos/bungkus_dmg.sh [versi]   (contoh: v1.2.0)
set -euo pipefail
cd "$(dirname "$0")/../.."

VERSION="${1:-}"
if [ -z "$VERSION" ]; then
  VERSION="$(sed -n 's/^VERSI[[:space:]]*=[[:space:]]*"\([0-9.]*\)".*/\1/p' VERSI.py)"
fi
VERSION="${VERSION#v}"
[ -n "$VERSION" ] || { echo "GAGAL: versi tidak dijumpai." >&2; exit 1; }

APP="dist/PustakaHadith.app"
[ -d "$APP" ] || { echo "GAGAL: $APP tiada - jalankan bina.sh dahulu." >&2; exit 1; }

mkdir -p dist-macos
STAGE="dist-macos/.stage"
rm -rf "$STAGE"
mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"

OUT="dist-macos/PustakaHadith-${VERSION}-arm64.dmg"
rm -f "$OUT"
hdiutil create -volname "PustakaHadith" -srcfolder "$STAGE" -ov -format UDBZ "$OUT"
rm -rf "$STAGE"

echo "Siap: $OUT ($(du -h "$OUT" | cut -f1))"
