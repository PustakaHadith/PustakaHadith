#!/usr/bin/env python3
"""Diagnosis crash carian makna pada macOS (segfault semasa encode).

Menjalankan beberapa senario dalam proses berasingan supaya satu crash
tidak menghentikan yang lain. Cetak kod keluar + baris akhir stderr.

Guna: python scripts/macos/diagnosa_ai_macos.py
"""
import os
import subprocess
import sys
import textwrap

for _aliran in (sys.stdout, sys.stderr):
    try:
        _aliran.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001 - bukan konsol teks
        pass

AKAR = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

AWAL = """
import os, sys
sys.path.insert(0, {akar!r})
os.chdir({akar!r})
os.environ["TOKENIZERS_PARALLELISM"] = "false"
""".format(akar=AKAR)

MUAT_MODEL = """
from sentence_transformers import SentenceTransformer
import config
m = SentenceTransformer("intfloat/multilingual-e5-small", device="cpu",
                        cache_folder=config.MODEL_CACHE, local_files_only=True)
print("MODEL OK", flush=True)
v = m.encode(["query: hukum solat ketika musafir"], convert_to_numpy=True,
             normalize_embeddings=True)
print("ENCODE OK", v.shape, flush=True)
"""

MUAT_FAISS = """
import faiss, config
idx = faiss.read_index(config.FAISS_INDEX)
print("FAISS OK", idx.ntotal, flush=True)
"""

SENARIO = {
    "A_model_sahaja": AWAL + MUAT_MODEL,
    "B_faiss_kemudian_model": AWAL + MUAT_FAISS + MUAT_MODEL,
    "C_faiss_kemudian_model_OMP1": "import os\nos.environ['OMP_NUM_THREADS']='1'\n"
                                   + AWAL + MUAT_FAISS + MUAT_MODEL,
    "D_faiss_kemudian_model_KMP": "import os\n"
                                  "os.environ['KMP_DUPLICATE_LIB_OK']='TRUE'\n"
                                  + AWAL + MUAT_FAISS + MUAT_MODEL,
    "E_model_kemudian_faiss": AWAL + MUAT_MODEL + MUAT_FAISS,
    "F_app_dengan_set_num_threads": AWAL + """
import torch
torch.set_num_threads(1)
""" + MUAT_FAISS + MUAT_MODEL,
}


def jalankan(nama, kod):
    print(f"\n===== {nama} =====", flush=True)
    env = dict(os.environ)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        p = subprocess.run([sys.executable, "-c", textwrap.dedent(kod)],
                           cwd=AKAR, env=env, capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           timeout=420)
    except subprocess.TimeoutExpired:
        print("KEPUTUSAN: TIMEOUT (>420s)", flush=True)
        return "timeout"
    keluaran = (p.stdout or "").strip().splitlines()
    ralat = (p.stderr or "").strip().splitlines()
    for baris in keluaran[-6:]:
        print(f"  out: {baris}", flush=True)
    for baris in ralat[-12:]:
        print(f"  err: {baris}", flush=True)
    print(f"KEPUTUSAN: kod={p.returncode}", flush=True)
    return p.returncode


def main():
    print(f"Python {sys.version.split()[0]} | {sys.platform}", flush=True)
    import platform
    print(f"Mesin: {platform.machine()}", flush=True)
    hasil = {}
    for nama, kod in SENARIO.items():
        hasil[nama] = jalankan(nama, kod)
    print("\n===== RINGKASAN =====", flush=True)
    for nama, kod in hasil.items():
        status = "OK" if kod == 0 else ("CRASH" if kod not in (0, "timeout")
                                        else "TIMEOUT")
        print(f"  {nama}: {status} (kod {kod})", flush=True)
    gagal = [n for n, k in hasil.items() if k != 0]
    sys.exit(0 if not gagal else 1)


if __name__ == "__main__":
    main()
