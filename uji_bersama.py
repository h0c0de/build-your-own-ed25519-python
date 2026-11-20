"""Ekstraktor vektor uji RFC 8032 bagian 7.1 dari
teks RFC di ../ed25519-ref/rfc8032.txt.

Baris perabot halaman RFC (header/footer/nomor
halaman) dibuang dulu; blok hex tiap medan lalu
digabung dan panjangnya diassert sebagai bukti
ekstraksi utuh.
"""
import os
import re

SUMBER = os.path.join(os.path.dirname(__file__),
                      "..", "ed25519-ref",
                      "rfc8032.txt")


def _medan(blok, label):
    i = blok.index(label) + len(label)
    kumpul = []
    for baris in blok[i:].split("\n")[1:]:
        s = baris.strip()
        if s and re.fullmatch(r"[0-9a-f ]+", s):
            kumpul.append(s.replace(" ", ""))
        elif s == "":
            # baris kosong bisa berarti jeda halaman
            # di tengah medan — lewati, jangan putus
            continue
        else:
            break
    return bytes.fromhex("".join(kumpul))


def vektor_71():
    teks = open(SUMBER).read()
    awal = teks.index("\n7.1.  Test Vectors for "
                      "Ed25519\n")
    akhir = teks.index("\n7.2.  Test Vectors for "
                       "Ed25519ctx", awal)
    bersih = []
    for baris in teks[awal:akhir].split("\n"):
        if "Josefsson" in baris or "[Page" in baris \
                or "RFC 8032" in baris or \
                "January 2017" in baris:
            continue
        bersih.append(baris.replace("\f", ""))
    gabung = "\n".join(bersih)
    hasil = []
    for b in gabung.split("-----TEST ")[1:]:
        nama = b.split("\n", 1)[0].strip()
        rahasia = _medan(b, "SECRET KEY:")
        publik = _medan(b, "PUBLIC KEY:")
        m = re.search(r"MESSAGE \(length (\d+) "
                      r"bytes?\):", b)
        pesan = _medan(b, m.group(0))
        tanda = _medan(b, "SIGNATURE:")
        assert len(rahasia) == 32, (nama, "rahasia")
        assert len(publik) == 32, (nama, "publik")
        assert len(pesan) == int(m.group(1)), \
            (nama, "pesan", len(pesan))
        assert len(tanda) == 64, (nama, "tanda")
        hasil.append((nama, rahasia, publik, pesan,
                      tanda))
    return hasil
