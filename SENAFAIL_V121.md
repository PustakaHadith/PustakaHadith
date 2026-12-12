# Senarai Fail - PustakaHadith v1.2.1

> **Tarikh:** 12 Disember 2026
> **Versi:** 1.2.1

---

## 📦 Fail Yang Dicipta

### 1. Dokumentasi

| Fail | Lokasi | Keterangan |
|---|---|---|
| **BUILD_MSIX.md** | `installer\BUILD_MSIX.md` | Dokumentasi lengkap pembuatan MSIX |
| **BUILD_ALL.bat** | `BUILD_ALL.bat` | Script build lengkap (EXE + ZIP + MSIX) |

### 2. EXE (PyInstaller)

| Item | Nilai |
|---|---|
| **Lokasi** | `D:\Pustaka Quran Hadis\Pustaka\PustakaHadith\dist\PustakaHadith\PustakaHadith.exe` |
| **Saiz** | 78.8 MB |
| **Tarikh** | 12 Disember 2026 |
| **Build dengan** | `BINA.bat` atau `_rebuild.bat` |

### 3. ZIP (Portable)

| Item | Nilai |
|---|---|
| **Lokasi** | `D:\Pustaka Quran Hadis\Pustaka\PustakaQH_dist\PustakaHadith-portable-1.2.1-x64.zip` |
| **Saiz** | 758.8 MB |
| **Tarikh** | 12 Disember 2026 |
| **Kandungan** | EXE + `_internal\` (hadis.db + semua dependencies) |

### 4. MSIX (Microsoft Store)

| Item | Nilai |
|---|---|
| **Lokasi** | `D:\Pustaka Quran Hadis\Pustaka\PustakaQH_dist\msix\PustakaHadith_1.2.1_x64.msix` |
| **Saiz** | 783.9 MB |
| **Tarikh** | 12 Disember 2026 |
| **Versi manifest** | `1.2.1.0` |

### 5. Setup (Inno Setup)

| Item | Nilai |
|---|---|
| **Lokasi** | `D:\Pustaka Quran Hadis\Pustaka\PustakaHadith\Output\PustakaHadith-Setup-1.2.1-x64.exe` |
| **Saiz** | 574.4 MB |
| **Tarikh** | 12 Disember 2026 |
| **Versi produk** | 1.2.1 |

---

## 📁 Struktur Folder

```
D:\Pustaka Quran Hadis\Pustaka\
├── PustakaHadith\                    # Source code
│   ├── VERSI.py                      # Cap versi tunggal (1.2.1)
│   ├── semak.py                      # Ujian (383/383)
│   ├── main.py                       # Entry point
│   ├── PustakaHadith.spec            # PyInstaller spec
│   ├── BINA.bat                      # Build EXE
│   ├── _rebuild.bat                  # Rebuild EXE
│   ├── BUILD_ALL.bat                 # Build semua (EXE+ZIP+MSIX) ★ BARU
│   ├── dist\PustakaHadith\           # Output EXE
│   │   ├── PustakaHadith.exe
│   │   └── _internal\
│   │       ├── hadis.db              # 62,169 hadis
│   │       ├── transformers\
│   │       ├── torch\
│   │       └── ...
│   ├── installer\
│   │   ├── build_msix.ps1            # Build MSIX
│   │   ├── BUILD_MSIX.md             # Dokumentasi MSIX ★ BARU
│   │   ├── msix_identity.txt         # Identity MSIX
│   │   ├── msix_temp.pfx             # Sertifikat self-signed
│   │   └── Assets\                   # Logo MSIX
│   └── dokumen\perubahan\
│       └── CHANGELOG.md              # Log perubahan versi
│
└── PustakaQH_dist\                   # Output final
    ├── msix\
    │   └── PustakaHadith_1.2.1_x64.msix    # MSIX untuk Store
    ├── PustakaHadith-portable-1.2.1-x64.zip # ZIP portable
    └── PustakaHadith\                # Copy EXE (untuk ujian)
        └── _internal\hadis.db
```

---

## 🔧 Cara Guna

### Build Semua Sekali Guna

```cmd
BUILD_ALL.bat
```

### Build Berasingan

```cmd
# 1. Build EXE sahaja
BINA.bat

# 2. Build MSIX sahaja
powershell -ExecutionPolicy Bypass -File "installer\build_msix.ps1"
```

---

## ⚠️ Penting

### Saiz Fail

| Jenis | Saiz | Catatan |
|---|---|---|
| **EXE sahaja** | ~74 MB | Tanpa dependencies |
| **ZIP lengkap** | ~758 MB | Dengan hadis.db + dependencies |
| **MSIX lengkap** | ~783 MB | Untuk Microsoft Store |

**Jangan keliru:** MSIX 74 MB adalah TIDAK LENGKAP (tiada hadis.db).

### Versi

- **Cap versi tunggal:** `VERSI.py`
- **Semua UI guna:** `from VERSI import VERSI`
- **Jangan hardcode versi** dalam mana-mana fail lain

---

## 📝 Sejarah Versi

| Versi | Tarikh | MSIX Size | Catatan |
|---|---|---|---|
| 1.0.2.0 | 18 Sep 2026 | 781.9 MB | MSIX asal (penuh) |
| 1.1.0 | 9 Okt 2026 | 73.8 MB | Certified & Published ke Store |
| 1.2.0 | 25 Nov 2026 | 783 MB | Buka max 85% + nav no. 2 |
| 1.2.1 | 12 Dis 2026 | 783.9 MB | Pembetulan skop carian kitab/bab + padanan tepat "zina" |
