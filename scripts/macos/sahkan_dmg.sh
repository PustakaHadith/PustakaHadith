#!/usr/bin/env bash
# sahk_dmg.sh — sahkan DMG macOS: integriti, saiz, struktur, seni bina, versi,
# aset data dan tandatangan ad-hoc. Pilihan: ujian lancar .app (offscreen).
# Guna: bash scripts/macos/sahkan_dmg.sh <dmg> <versi> [--lancar]
set -euo pipefail

AKAR="$(cd "$(dirname "$0")/../.." && pwd)"
DMG="${1:-}"
VERSI="${2:-}"
LANCAR="${3:-}"

if [ -z "$DMG" ] || [ -z "$VERSI" ]; then
  echo "Guna: sahk_dmg.sh <dmg> <versi> [--lancar]" >&2
  exit 1
fi

case "$DMG" in
  /*) ;;
  *) DMG="$(pwd)/$DMG" ;;
esac
[ -f "$DMG" ] || { echo "GAGAL: DMG tidak dijumpai: $DMG" >&2; exit 1; }
cd "$AKAR"

echo "== 1/6 Integriti imej =="
echo "DMG: $DMG"
ls -lh "$DMG"
shasum -a 256 "$DMG"
hdiutil verify "$DMG"

echo "== 2/6 Saiz + nama fail =="
SAIZ="$(stat -f%z "$DMG")"
echo "Saiz: $SAIZ bait"
[ "$SAIZ" -gt 400000000 ] || { echo "GAGAL: DMG terlalu kecil (<400 MB)" >&2; exit 1; }
case "$(basename "$DMG")" in
  *"-${VERSI}-arm64.dmg") echo "Nama fail: padan versi $VERSI + arm64" ;;
  *) echo "GAGAL: nama DMG tidak sepadan versi/arm64" >&2; exit 1 ;;
esac

echo "== 3/6 Mount + struktur =="
MNT="$(mktemp -d)"
lepas() { hdiutil detach "$MNT" >/dev/null 2>&1 || true; rm -rf "$MNT"; }
trap lepas EXIT
hdiutil attach -nobrowse -readonly -mountpoint "$MNT" "$DMG" >/dev/null

APP="$MNT/PustakaHadith.app"
[ -d "$APP" ] || { echo "GAGAL: PustakaHadith.app tiada dalam DMG" >&2; exit 1; }
[ -L "$MNT/Applications" ] || { echo "GAGAL: symlink Applications tiada" >&2; exit 1; }
BIN="$APP/Contents/MacOS/PustakaHadith"
[ -x "$BIN" ] || { echo "GAGAL: binari tiada/tidak boleh laku" >&2; exit 1; }
echo "Struktur: .app + symlink Applications + binari OK"

echo "== 4/6 Seni bina arm64 =="
file "$BIN"
file "$BIN" | grep -q "arm64" || { echo "GAGAL: binari bukan arm64" >&2; exit 1; }

echo "== 5/6 Versi + aset data =="
V="$(plutil -extract CFBundleShortVersionString raw "$APP/Contents/Info.plist")"
echo "Versi Info.plist: $V"
[ "$V" = "$VERSI" ] || { echo "GAGAL: versi $V tidak sepadan $VERSI" >&2; exit 1; }

for f in hadis.db hadis_faiss.index hadis_id_map.pkl profil_model.json; do
  P="$(find "$APP" -name "$f" -print -quit)"
  [ -n "$P" ] || { echo "GAGAL: $f tiada dalam .app" >&2; exit 1; }
  echo "  $f: $(stat -f%z "$P") bait"
done
for d in .cache_models data fonts sunnah_map; do
  find "$APP" -type d -name "$d" -print -quit | grep -q . \
    || { echo "GAGAL: folder $d tiada dalam .app" >&2; exit 1; }
done

DBSAIZ="$(stat -f%z "$(find "$APP" -name hadis.db -print -quit)")"
[ "$DBSAIZ" -gt 300000000 ] || { echo "GAGAL: hadis.db terlalu kecil ($DBSAIZ bait)" >&2; exit 1; }

echo "== 6/6 Tandatangan ad-hoc =="
if codesign --verify --strict "$APP" 2>/dev/null; then
  echo "codesign: sah"
else
  echo "AMARAN: codesign ad-hoc tidak lulus (Gatekeeper 'Open Anyway' dijangka)"
fi
codesign -dv "$APP" 2>&1 | grep -E "Identifier|Signature|TeamIdentifier" || true

if [ "$LANCAR" = "--lancar" ]; then
  echo "== Ujian lancar (offscreen) =="
  bash "$AKAR/scripts/macos/uji_lancar.sh" "$BIN"
fi

lepas
trap - EXIT
echo "SAHKAN DMG: OK ($(basename "$DMG"))"
