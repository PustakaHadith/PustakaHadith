# packaging/macos — arahan bina manual (untuk Mac sendiri, jika perlu)

Binaan rasmi guna **GitHub Actions** (KERANGKA §3) — tiada Apple PC diperlukan.
Fail di folder ini adalah salinan kerja dari `pustaka_macos\`; destinasi akhir:
repo app `PustakaHadith/packaging/macos/`.

## Bina lokal (pada Mac, jika ada)

```bash
# 1. Aset data: muat turun dari GitHub Release tag "build-assets"
gh release download build-assets -p build-assets.zip && unzip -q build-assets.zip -d build-assets

# 2. Bina .app (venv + pip + pyinstaller + ikon)
bash scripts/macos/bina.sh

# 3. Bungkus DMG
bash scripts/macos/bungkus_dmg.sh 1.2.0
# -> dist-macos/PustakaHadith-1.2.0-arm64.dmg

# 4. Uji lokal
bash scripts/macos/jalan.sh
```

## Bina melalui Actions (pilihan rasmi)

1. Pastikan Release `build-assets` wujud (zip: hadis.db, indeks, id_map, folder model).
2. `git tag v1.2.0 && git push origin v1.2.0`
3. Workflow `release-macos.yml` bina (~5–15 min) → DMG melekat pada Release v1.2.0.
4. Nota Release automatik = `teks_gatekeeper.md`.

## Keperluan

- Python 3.12 (`actions/setup-python` / `pyenv`)
- Tiada brew diperlukan (`hdiutil`, `sips`, `iconutil` = builtin macOS)
- Fail besar tak di-track (`.gitignore`) — baca dari `build-assets/`
