"""Irisan 3 — verifikasi + diferensial PyNaCl:
dua arah antar-implementasi, perusakan ditolak,
S liar dan titik liar ditolak."""
import os
import random

import nacl.signing

import ed25519ku as e
from uji_bersama import vektor_71

if __name__ == "__main__":
    cek = 0
    # vektor resmi terverifikasi oleh build ini
    for nama, rahasia, publik, pesan, tanda in \
            vektor_71():
        assert e.verifikasi(publik, pesan, tanda), \
            nama
        cek += 1
    acak = random.Random(28)
    for _ in range(12):
        benih = bytes(acak.randrange(256)
                      for _ in range(32))
        pesan = bytes(acak.randrange(256)
                      for _ in range(
                          acak.randrange(0, 200)))
        # kita -> PyNaCl
        pub, _, _ = e.kunci_publik(benih)
        tanda = e.tanda_tangan(benih, pesan)
        vk = nacl.signing.VerifyKey(pub)
        vk.verify(pesan, tanda)
        cek += 1
        # PyNaCl -> kita
        sk = nacl.signing.SigningKey(benih)
        tanda2 = sk.sign(pesan).signature
        assert e.verifikasi(
            bytes(sk.verify_key), pesan, tanda2)
        cek += 1
        # perusakan 1 bit di mana pun -> ditolak
        for pos in (0, 20, 40, 63):
            rusak = bytearray(tanda)
            rusak[pos] ^= 1
            assert not e.verifikasi(
                pub, pesan, bytes(rusak))
            cek += 1
        # pesan berubah -> ditolak
        assert not e.verifikasi(
            pub, pesan + b"x", tanda)
        cek += 1
    # S == L (di luar rentang) -> ditolak
    pub, _, _ = e.kunci_publik(bytes(32))
    tanda_palsu = bytes(32) + e.L.to_bytes(
        32, "little")
    assert not e.verifikasi(pub, b"", tanda_palsu)
    cek += 1
    # titik liar: y >= p -> ditolak, bukan crash
    liar = (2 ** 255 - 1).to_bytes(32, "little")
    assert not e.verifikasi(liar, b"", bytes(64))
    cek += 1
    print("irisan 3: %d pemeriksaan LULUS" % cek)
