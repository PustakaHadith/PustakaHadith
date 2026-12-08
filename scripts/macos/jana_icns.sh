#!/usr/bin/env bash
# jana_icns.sh — jana app.icns dari app.ico (sips + iconutil; tiada Pillow).
# Output: app.icns di root repo (ikut .gitignore — tidak di-track).
set -euo pipefail
cd "$(dirname "$0")/../.."

SRC_PNG="packaging/macos/app_icon_1024.png"

rm -rf build/icon.iconset
mkdir -p build/icon.iconset

# Master 1024px. Sumber utama = PNG pra-jana (sips TIDAK boleh baca .ico).
if [ -f "$SRC_PNG" ]; then
  cp "$SRC_PNG" build/icon_master.png
elif [ -f "app.ico" ]; then
  echo "AMARAN: $SRC_PNG tiada; cuba app.ico (sips mungkin gagal - .ico tidak disokong)." >&2
  sips -z 1024 1024 "app.ico" --out build/icon_master.png >/dev/null
else
  echo "GAGAL: tiada sumber ikon ($SRC_PNG atau app.ico)." >&2
  exit 1
fi

gen() { # gen <saiz>
  sips -z "$1" "$1" build/icon_master.png --out "build/icon.iconset/icon_${1}x${1}.png" >/dev/null
}
gen 16; gen 32; gen 64; gen 128; gen 256; gen 512
# Nama @2x = dua kali saiz asas (16@2x=32, 32@2x=64, 128@2x=256, 256@2x=512, 512@2x=1024)
cp build/icon.iconset/icon_32x32.png   build/icon.iconset/icon_16x16@2x.png
cp build/icon.iconset/icon_64x64.png   build/icon.iconset/icon_32x32@2x.png
cp build/icon.iconset/icon_256x256.png build/icon.iconset/icon_128x128@2x.png
cp build/icon.iconset/icon_512x512.png build/icon.iconset/icon_256x256@2x.png
cp build/icon_master.png               build/icon.iconset/icon_512x512@2x.png
# icon_64x64 bukan nama rasmi iconset — keluarkan selepas disalin
mv build/icon.iconset/icon_64x64.png build/icon_64x64.png

iconutil -c icns build/icon.iconset -o app.icns
echo "Siap: app.icns"
