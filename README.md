# Build Your Own — Ed25519

Tanda tangan digital **Ed25519** dalam Python
murni, dibangun dari **RFC 8032** dan dibuktikan
dengan **kelima vektor uji resmi §7.1** — kunci
publik dan tanda tangan byte-exact, termasuk
vektor pesan 1023 byte — lalu dikunci dua arah
melawan **PyNaCl/libsodium**: tanda tangan build
ini lolos verifikasi libsodium, dan sebaliknya.

Ini kaki ketiga trilogi kripto seri ini:
AES-128 (build 20), SHA-256 (build 26), kini
tanda tangan kurva eliptik.

## Isi

| Berkas | Isi |
| --- | --- |
| `ed25519ku.py` | Medan GF(2²⁵⁵−19), kurva twisted Edwards, enkode/dekode titik, kunci, tanda tangan, verifikasi |
| `uji_bersama.py` | Ekstraktor vektor §7.1 dari teks RFC (di `../ed25519-ref`) |
| `uji_irisan1.py` … `uji_irisan3.py` | Uji per irisan (irisan 3 perlu PyNaCl) |

## Memakai

```python
from ed25519ku import kunci_publik, tanda_tangan, \
    verifikasi

benih = bytes(range(32))          # 32 byte rahasia
publik, _, _ = kunci_publik(benih)
tanda = tanda_tangan(benih, b"pesan penting")
assert verifikasi(publik, b"pesan penting", tanda)
```

## Tiga hal yang menentukan

1. **Titik dikompresi jadi 32 byte**: koordinat
   y little-endian, dengan bit tanda x diselipkan
   di bit 255. Mendekode berarti memulihkan x
   dari y — akar kuadrat modular dengan trik
   p ≡ 5 (mod 8) dan koreksi √−1.

2. **Tanda tangannya deterministik**: nonce r
   bukan angka acak melainkan hash dari awalan
   rahasia + pesan. Implementasi yang mengambil
   r dari RNG menghasilkan tanda tangan yang
   tetap sah tetapi *tidak akan pernah* cocok
   dengan vektor RFC — dan membocorkan kunci
   bila RNG-nya lemah.

3. **Skalar rahasia dijepit (clamping)**: byte
   hash pertama dibersihkan tiga bit bawahnya
   dan dipasang bit 254-nya. Lewatkan langkah
   ini dan kunci publikmu berbeda dari semua
   implementasi lain di dunia.

## Kejujuran lingkup

SHA-512 diambil dari `hashlib` dan dinyatakan
terbuka — subjek build ini kurva + protokol
tanda tangannya; keluarga SHA-2 sudah dibangun
dari definisinya di build 26. Ini kode edukasi:
rumusnya jelas, tetapi tidak konstan-waktu —
jangan pakai untuk rahasia sungguhan.

## Lisensi

Kode: MIT. RFC 8032 © IETF Trust. PyNaCl hanya
wasit uji, tidak disertakan.
