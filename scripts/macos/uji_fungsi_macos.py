#!/usr/bin/env python3
"""Ujian fungsian PustakaHadith pada macOS (offscreen) + tangkapan skrin UI.

Dijalankan selepas aset data (`build-assets`) disalin ke root repo, jadi
`hadis.db`, indeks FAISS dan `.cache_models` berada di tempat yang sama
seperti mod pembangunan. Tidak memerlukan skrin fizikal atau Mac pengguna.

Guna: python scripts/macos/uji_fungsi_macos.py
Keluar 0 jika semua lulus, 1 jika ada kegagalan.
"""
import os
import sys
import traceback
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# Konsol Windows (cp1252) tidak boleh cetak Arab; CI macOS UTF-8. Paksa UTF-8
# supaya laporan seragam dan tidak ranap semasa mencetak.
for _aliran in (sys.stdout, sys.stderr):
    try:
        _aliran.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001 - bukan konsol teks
        pass

AKAR = Path(__file__).resolve().parents[2]
os.chdir(AKAR)
sys.path.insert(0, str(AKAR))

LAPORAN = AKAR / "laporan-ui"
LAPORAN.mkdir(exist_ok=True)

HASIL = []


def semak(nama, fn):
    try:
        nota = fn()
        HASIL.append((True, nama))
        print(f"  OK    {nama}" + (f" - {nota}" if nota else ""), flush=True)
        return True
    except Exception as e:  # noqa: BLE001 - laporan ujian
        HASIL.append((False, nama))
        print(f"  GAGAL {nama} - {e!r}", flush=True)
        traceback.print_exc()
        return False


def _imej_bukan_kosong(imej):
    warna = set()
    langkah_y = max(1, imej.height() // 40)
    langkah_x = max(1, imej.width() // 40)
    for y in range(0, imej.height(), langkah_y):
        for x in range(0, imej.width(), langkah_x):
            warna.add(imej.pixel(x, y))
    return len(warna) > 10


def main():
    print("== 1/5 Persekitaran + aset ==", flush=True)

    def _persekitaran():
        import platform

        import config

        for nama in ("hadis.db", "hadis_faiss.index", "hadis_id_map.pkl"):
            p = AKAR / nama
            assert p.exists(), f"{nama} tiada"
        assert Path(config.DB_PATH).exists(), f"DB_PATH tiada: {config.DB_PATH}"
        assert (AKAR / ".cache_models").is_dir(), ".cache_models tiada"
        return (f"{platform.system()} {platform.machine()} | Python "
                f"{platform.python_version()} | DB {config.DB_PATH}")

    if not semak("Persekitaran + aset data lengkap", _persekitaran):
        return _tamat()

    print("== 2/5 Pangkalan data ==", flush=True)
    import db as dbmod

    conn = dbmod.connect()

    def _versi():
        v = dbmod.versi(conn)
        assert v and v >= 1, f"versi skema pelik: {v}"
        return f"skema v{v}"

    def _kitab():
        cols = dbmod.list_collections(conn)
        assert len(cols) == 9, f"kitab dijumpai {len(cols)}, dijangka 9"
        jumlah = sum(int(c["total_hadis"] or 0) for c in cols)
        assert jumlah > 60000, f"jumlah hadis {jumlah} terlalu kecil"
        return f"9 kitab, {jumlah} hadis"

    def _halaman():
        rows, total = dbmod.get_page(conn, "bukhari", 1, 5)
        assert len(rows) == 5, f"baris {len(rows)}"
        assert total > 1000, f"total bukhari {total}"
        assert (rows[0]["arab"] or "").strip(), "teks arab kosong"
        return f"bukhari {total} hadis, 5 baris pertama OK"

    def _carian_bm():
        rows, total = dbmod.search(conn, "solat")
        assert total > 0 and rows, "carian 'solat' tiada hasil"
        return f"{total} hasil untuk 'solat'"

    def _carian_arab():
        rows, total = dbmod.search(conn, "الصلاة")
        assert total > 0 and rows, "carian arab tiada hasil"
        return f"{total} hasil untuk 'الصلاة'"

    semak("Skema DB dibuka", _versi)
    semak("9 kitab + kiraan hadis", _kitab)
    semak("Baca halaman hadis (bukhari)", _halaman)
    semak("Carian kata kunci BM (FTS5)", _carian_bm)
    semak("Carian kata kunci Arab (FTS5)", _carian_arab)

    print("== 3/5 Carian makna AI (model + FAISS) ==", flush=True)
    from core import semantic_search as ss

    def _indeks():
        assert ss.faiss_available(), "faiss tidak dapat dimuat"
        assert ss.is_index_ready(), "indeks/peta FAISS tiada"
        st = ss.get_index_stats()
        assert st.get("ready"), st
        assert st.get("total_vectors", 0) > 60000, st
        return f"{st['total_vectors']} vektor, dim {st.get('dimension')}"

    def _makna():
        assert ss.torch_available(), "torch/sentence-transformers tiada"
        hasil = ss.semantic_search("hukum solat ketika musafir", top_k=5,
                                   min_score=0.25)
        assert hasil, "carian makna tiada hasil"
        teratas = max(h["score"] for h in hasil)
        return f"{len(hasil)} hasil, skor tertinggi {teratas:.3f}"

    semak("Indeks FAISS + peta ID", _indeks)
    semak("Carian makna (model AI)", _makna)

    print("== 4/5 UI (offscreen) + tangkapan skrin ==", flush=True)
    from PyQt5.QtWidgets import QApplication

    from ui.app_qt import PustakaApp
    from ui.helpers import PAGES

    app = QApplication([])
    app.setApplicationName("PustakaHadith")
    w = PustakaApp()
    w.show()

    def _pam(saat=2.0):
        import time

        akhir = time.time() + saat
        while time.time() < akhir:
            app.processEvents()
            time.sleep(0.02)

    tangkapan = []

    def _tangkapan(nama_fail, label, indeks=None):
        _pam(2.0)
        if indeks is not None:
            assert w.stack.currentIndex() == indeks, (
                f"halaman {w.stack.currentIndex()} != {indeks}")
        # Offscreen: backing store kadangkala ketinggalan satu bingkai;
        # repaint + pam kedua memastikan bingkai halaman semasa dirender.
        w.repaint()
        _pam(0.5)
        w.repaint()
        imej = w.grab().toImage()
        assert not imej.isNull(), "grab() pulang imej kosong"
        assert _imej_bukan_kosong(imej), "tetingkap dirender kosong"
        fail = LAPORAN / nama_fail
        assert imej.save(str(fail), "PNG"), f"gagal simpan {fail}"
        saiz = fail.stat().st_size
        assert saiz > 10000, f"PNG terlalu kecil ({saiz} bait)"
        tangkapan.append((label, fail.name, imej.width(), imej.height(), saiz))
        return f"{label} {imej.width()}x{imej.height()}, {saiz} bait"

    def _tetingkap():
        _pam(1.0)
        assert w.windowTitle() == "PustakaHadith", w.windowTitle()
        assert w.stack.count() >= 6, f"halaman {w.stack.count()}"
        return f"{w.stack.count()} halaman, saiz {w.width()}x{w.height()}"

    def _ui_utama():
        w.go("home")
        return _tangkapan("ui-1-utama.png", "Utama", PAGES["home"])

    def _ui_kitab():
        # Render senarai hadis sebenar dari hadis.db (fallback offline).
        w.go("kitab")
        w.open_kitab("bukhari")
        return _tangkapan("ui-2-kitab.png", "Jelajah Kitab (Bukhari)",
                          PAGES["kitab"])

    def _ui_carian():
        w.go("search")
        return _tangkapan("ui-3-carian.png", "Pencarian", PAGES["search"])

    def _ui_detail():
        # Buka hadis sebenar (Bukhari No. 1) dari DB setempat.
        w.open_by_ref("bukhari", 1, "kitab")
        _pam(3.0)
        return _tangkapan("ui-4-detail.png", "Detail Bukhari No. 1",
                          PAGES["detail"])

    def _tutup():
        w.close()
        _pam(0.3)
        return f"{len(tangkapan)} tangkapan skrin"

    semak("Tetingkap utama dibina", _tetingkap)
    semak("Render halaman Utama", _ui_utama)
    semak("Render senarai hadis Bukhari", _ui_kitab)
    semak("Render halaman Pencarian", _ui_carian)
    semak("Render detail hadis Bukhari No. 1", _ui_detail)
    semak("Tutup tetingkap", _tutup)

    print("== 5/5 Ringkasan ==", flush=True)
    gagal = [n for ok, n in HASIL if not ok]
    print(f"  Lulus: {len(HASIL) - len(gagal)}/{len(HASIL)}", flush=True)
    for label, nama, lebar, tinggi, saiz in tangkapan:
        print(f"  Imej: laporan-ui/{nama} ({label} {lebar}x{tinggi}, "
              f"{saiz} bait)", flush=True)
    if gagal:
        print("  GAGAL:", ", ".join(gagal), flush=True)
    return _tamat(0 if not gagal else 1)


def _tamat(kod=1):
    sys.stdout.flush()
    sys.stderr.flush()
    # Elak amaran/ranap QThread semasa keluar; laporan sudah dicetak.
    os._exit(kod)


if __name__ == "__main__":
    main()
