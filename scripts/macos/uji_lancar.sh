#!/usr/bin/env bash
# uji_lancar.sh — jalankan .app (offscreen) N saat; gagal jika proses mati awal.
# Mengesan crash import/pemuatan Qt tanpa perlu skrin fizikal.
# Guna: bash scripts/macos/uji_lancar.sh <binari> [saat]
set -euo pipefail

BIN="${1:-}"
SAAT="${2:-25}"

[ -n "$BIN" ] || { echo "Guna: uji_lancar.sh <binari> [saat]" >&2; exit 1; }
[ -x "$BIN" ] || { echo "GAGAL: binari tidak dijumpai/tidak boleh laku: $BIN" >&2; exit 1; }

# Proses zombie (sudah keluar) masih menjawab `kill -0`, jadi semak keadaan
# melalui ps: state "Z" (atau tiada) bermaksud app sudah mati.
hidup() {
  local state
  state="$(ps -p "$PID" -o state= 2>/dev/null | tr -d '[:space:]')" || true
  [ -n "$state" ] && [ "$state" != "Z" ]
}

LOG="$(mktemp -t pustaka_lancar)"
QT_QPA_PLATFORM=offscreen "$BIN" > "$LOG" 2>&1 &
PID=$!

berhenti() {
  kill "$PID" 2>/dev/null || true
  wait "$PID" 2>/dev/null || true
}
trap berhenti EXIT

echo "PID=$PID, tunggu ${SAAT}s..."
sleep "$SAAT"

if ! hidup; then
  echo "GAGAL: app terhenti dalam ${SAAT}s (crash semasa import/mula)" >&2
  echo "--- 60 baris log terakhir ---" >&2
  tail -60 "$LOG" >&2 || true
  exit 1
fi

berhenti
trap - EXIT
echo "OK: app kekal hidup ${SAAT}s (tiada crash import)"
echo "--- 40 baris log terakhir ---"
tail -40 "$LOG" || true
rm -f "$LOG"
