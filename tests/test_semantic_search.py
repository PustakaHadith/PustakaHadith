"""Ujian Fasa 2: core.semantic_search (model & FAISS di-mock).

Tidak muat turun model ~1GB atau index sebenar. Hanya sahkan:
  - query dihantar ke encoder dengan awalan _QUERY_PREFIX (wajib e5-small)
  - hasil dipetakan dari id_map mengikut indeks FAISS.
"""
import numpy as np
import core.semantic_search as ss


def test_semantic_search_guna_prefix_dan_pulang_hasil(monkeypatch):
    dipanggil = {}

    class FakeModel:
        def encode(self, texts, convert_to_numpy=True, normalize_embeddings=True):
            dipanggil["teks"] = texts[0]
            return np.array([[0.1] * 384], dtype=np.float32)

    class FakeIndex:
        def search(self, vec, k):
            return np.array([[0.95]]), np.array([[0]])

    monkeypatch.setattr(ss, "_load_model", lambda *a, **k: FakeModel())
    monkeypatch.setattr(ss, "_load_index", lambda *a, **k: FakeIndex())
    monkeypatch.setattr(ss, "_load_id_map", lambda *a, **k: [(1, "bukhari")])
    monkeypatch.setattr(ss, "_FAISS_READY", True, raising=False)

    res = ss.semantic_search("solat", top_k=5)
    assert res
    assert res[0]["hadis_id"] == 1
    assert res[0]["collection"] == "bukhari"
    assert dipanggil["teks"].startswith(ss._QUERY_PREFIX)


def test_semantic_search_query_kosong(monkeypatch):
    monkeypatch.setattr(ss, "_FAISS_READY", True, raising=False)
    assert ss.semantic_search("   ") == []


def test_semantic_search_tapis_koleksi(monkeypatch):
    """Chip kitab mesti menapis hasil makna; calon diambil lebih banyak.

    Regresi pengguna: pilih "Bukhari" + carian "riba" masih memapar
    Malik/Ahmad/Tirmidzi kerana hasil semantik tidak ditapis.
    """
    dipanggil = {}

    class FakeModel:
        def encode(self, texts, convert_to_numpy=True, normalize_embeddings=True):
            dipanggil["teks"] = texts[0]
            return np.array([[0.1] * 384], dtype=np.float32)

    class FakeIndex:
        ntotal = 1000

        def search(self, vec, k):
            dipanggil["k"] = k
            return (np.array([[0.9, 0.8, 0.7]]),
                    np.array([[0, 1, 2]]))

    monkeypatch.setattr(ss, "_load_model", lambda *a, **k: FakeModel())
    monkeypatch.setattr(ss, "_load_index", lambda *a, **k: FakeIndex())
    monkeypatch.setattr(ss, "_load_id_map", lambda *a, **k: [
        (1, "ahmad"), (2, "malik"), (3, "bukhari")])
    monkeypatch.setattr(ss, "_FAISS_READY", True, raising=False)

    res = ss.semantic_search("riba", top_k=5, collection="bukhari")
    assert [r["hadis_id"] for r in res] == [3]
    assert all(r["collection"] == "bukhari" for r in res)
    # Calon mesti lebih banyak daripada top_k supaya penapisan kitab
    # tidak menghabiskan hasil.
    assert dipanggil["k"] > 5
