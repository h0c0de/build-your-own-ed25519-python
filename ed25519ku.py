"""Ed25519 menurut RFC 8032.

Matematika kurva twisted Edwards di GF(2^255-19)
dengan koordinat extended (tanpa inversi per
penjumlahan; satu inversi saat enkode titik).
SHA-512 diambil dari hashlib dan dinyatakan
terbuka — subjek build ini kurva + protokolnya.
"""

import hashlib

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493


def _inv(x):
    return pow(x, P - 2, P)


D = (-121665 * _inv(121666)) % P
_I = pow(2, (P - 1) // 4, P)  # akar dari -1

# titik: (X, Y, Z, T) extended, x = X/Z, y = Y/Z
_IDENTITAS = (0, 1, 1, 0)


def _dari_afin(x, y):
    return (x % P, y % P, 1, (x * y) % P)


def _ke_afin(pt):
    X, Y, Z, _ = pt
    zi = _inv(Z)
    return (X * zi % P, Y * zi % P)


def tambah(p1, p2):
    X1, Y1, Z1, T1 = p1
    X2, Y2, Z2, T2 = p2
    A = (Y1 - X1) * (Y2 - X2) % P
    B = (Y1 + X1) * (Y2 + X2) % P
    C = 2 * D * T1 * T2 % P
    Dd = 2 * Z1 * Z2 % P
    E = (B - A) % P
    F = (Dd - C) % P
    G = (Dd + C) % P
    H = (B + A) % P
    return (E * F % P, G * H % P, F * G % P,
            E * H % P)


def kali(pt, n):
    hasil = _IDENTITAS
    while n > 0:
        if n & 1:
            hasil = tambah(hasil, pt)
        pt = tambah(pt, pt)
        n >>= 1
    return hasil


def _x_dari_y(y, tanda):
    """Pulihkan x dari y dan bit tanda (RFC 5.1.3)."""
    u = (y * y - 1) % P
    v = (D * y * y + 1) % P
    x = (u * pow(v, 3, P)) % P
    x = x * pow(u * pow(v, 7, P) % P,
                (P - 5) // 8, P) % P
    vx2 = v * x * x % P
    if vx2 == (-u) % P:
        x = x * _I % P
        vx2 = v * x * x % P
    if vx2 != u:
        raise ValueError("titik tidak terdekode")
    if x == 0 and tanda == 1:
        raise ValueError("x nol bertanda negatif")
    if (x & 1) != tanda:
        x = P - x
    return x


def _buat_basis():
    y = 4 * _inv(5) % P
    x = _x_dari_y(y, 0)
    return _dari_afin(x, y)


B = _buat_basis()


def enkode_titik(pt):
    x, y = _ke_afin(pt)
    data = bytearray(y.to_bytes(32, "little"))
    if x & 1:
        data[31] |= 0x80
    return bytes(data)


def dekode_titik(data):
    if len(data) != 32:
        raise ValueError("panjang titik salah")
    y = int.from_bytes(data, "little") & (2 ** 255 - 1)
    tanda = data[31] >> 7
    if y >= P:
        raise ValueError("y di luar medan")
    x = _x_dari_y(y, tanda)
    return _dari_afin(x, y)


def _h(data):
    return hashlib.sha512(data).digest()


def _hint(data):
    return int.from_bytes(_h(data), "little") % L


def kunci_publik(benih):
    """benih 32 byte -> (kunci publik 32 byte,
    awalan hash rahasia, skalar terjepit a)."""
    if len(benih) != 32:
        raise ValueError("benih harus 32 byte")
    h = _h(benih)
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    publik = enkode_titik(kali(B, a))
    return publik, h[32:], a


def tanda_tangan(benih, pesan):
    publik, awalan, a = kunci_publik(benih)
    r = _hint(awalan + pesan)
    R = enkode_titik(kali(B, r))
    k = _hint(R + publik + pesan)
    S = (r + k * a) % L
    return R + S.to_bytes(32, "little")


def verifikasi(publik, pesan, tanda):
    if len(publik) != 32 or len(tanda) != 64:
        return False
    R_data, S_data = tanda[:32], tanda[32:]
    S = int.from_bytes(S_data, "little")
    if S >= L:
        return False
    try:
        A = dekode_titik(publik)
        R = dekode_titik(R_data)
    except ValueError:
        return False
    k = _hint(R_data + publik + pesan)
    # [S]B == R + [k]A  (RFC 5.1.7, tanpa kofaktor)
    return enkode_titik(kali(B, S)) == \
        enkode_titik(tambah(R, kali(A, k)))
