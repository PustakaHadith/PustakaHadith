#!/usr/bin/env bash
# bina.sh — bina PustakaHadith.app (venv -> pip -> pyinstaller) untuk macOS.
# Rujuk: KERANGKA_MACOS.md §3. Jalankan dari mana-mana kedudukan.
set -euo pipefail
cd "$(dirname "$0")/../.."

echo "== 1/4 Aset data =="
if [ ! -f hadis.db ]; then
  if [ -d build-assets ]; then
    echo "Menyalin build-assets/ ke root repo..."
    cp -R build-assets/. .
  else
    echo "GAGAL: hadis.db tiada. Muat turun Release 'build-assets' dahulu (lihat release-macos.yml)." >&2
    exit 1
  fi
fi

echo "== 2/4 Venv + dependensi =="
if [ ! -d .venv-mac ]; then
  python -m venv .venv-mac
fi
# shellcheck disable=SC1091
source .venv-mac/bin/activate
python -m pip install --upgrade pip
# pyinstaller tidak ada dalam requirements.txt (binaan Windows guna venv berasingan).
pip install -r requirements.txt "pyinstaller>=6.10"

echo "== 3/4 Ikon .icns =="
if [ ! -f app.icns ]; then
  bash scripts/macos/jana_icns.sh
fi

echo "== 4/4 PyInstaller =="
pyinstaller PustakaHadith-macos.spec --clean --noconfirm

echo "Siap: dist/PustakaHadith.app"
