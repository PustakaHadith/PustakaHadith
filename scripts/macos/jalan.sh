#!/usr/bin/env bash
# jalan.sh — buka .app tempatan (untuk uji lokal di Mac / artifact).
set -euo pipefail
cd "$(dirname "$0")/../.."
APP="dist/PustakaHadith.app"
[ -d "$APP" ] || { echo "GAGAL: $APP tiada - jalankan bina.sh dahulu." >&2; exit 1; }
open "$APP"
