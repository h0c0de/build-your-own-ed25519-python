"""Irisan 2 — kunci + tanda tangan: kelima vektor
resmi RFC 8032 7.1 byte-exact (kunci publik dari
benih dan tanda tangan atas pesannya)."""
import ed25519ku as e
from uji_bersama import vektor_71

if __name__ == "__main__":
    cek = 0
    v = vektor_71()
    assert len(v) == 5, len(v)
    for nama, rahasia, publik, pesan, tanda in v:
        pub, _, _ = e.kunci_publik(rahasia)
        assert pub == publik, (nama, "publik")
        got = e.tanda_tangan(rahasia, pesan)
        assert got == tanda, (nama, "tanda tangan")
        cek += 2
    print("irisan 2: %d pemeriksaan LULUS" % cek)
