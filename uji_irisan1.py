"""Irisan 1 — medan + kurva: jangkar titik basis
RFC, identitas grup, bolak-balik enkode titik."""
import ed25519ku as e

JANGKAR_B = bytes.fromhex(
    "58666666666666666666666666666666"
    "66666666666666666666666666666666")

if __name__ == "__main__":
    cek = 0
    # d cocok nilai tercetak RFC 8032 bagian 5.1
    assert e.D == 37095705934669439343138083508754565189542113879843219016388785533085940283555
    cek += 1
    # titik basis terkompresi == jangkar RFC
    assert e.enkode_titik(e.B) == JANGKAR_B
    cek += 1
    # L * B == identitas; (L+1) * B == B
    assert e.enkode_titik(e.kali(e.B, e.L)) == \
        e.enkode_titik(e._IDENTITAS)
    assert e.enkode_titik(e.kali(e.B, e.L + 1)) == \
        JANGKAR_B
    cek += 2
    # titik basis memenuhi persamaan kurva
    x, y = e._ke_afin(e.B)
    assert (-x * x + y * y - 1
            - e.D * x * x * y * y) % e.P == 0
    cek += 1
    # dekode(enkode) bolak-balik utk kelipatan kecil
    for n in (1, 2, 3, 5, 8, 100, 12345):
        pt = e.kali(e.B, n)
        assert e.enkode_titik(
            e.dekode_titik(e.enkode_titik(pt))) == \
            e.enkode_titik(pt)
        cek += 1
    print("irisan 1: %d pemeriksaan LULUS" % cek)
