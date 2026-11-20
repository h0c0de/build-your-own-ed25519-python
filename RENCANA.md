# RENCANA — Build 28: Ed25519

Sumber: **RFC 8032** (Edwards-Curve Digital
Signature Algorithm) — spesifikasinya adalah
panduannya, **vektor uji resmi §7.1** adalah
jangkar emasnya, dan **PyNaCl** (libsodium)
adalah wasit diferensialnya. Pola build 20/26:
standar terbuka, vektor tercetak, wasit hidup.

Bukti emas pra-kode: titik basis B bila
dikompresi harus menghasilkan byte yang tercetak
di RFC §5 — `586666…66` (32 byte) — dan L·B
harus titik identitas. Keduanya bisa dicek
sebelum satu tanda tangan pun dibuat.

Catatan lingkup hash: Ed25519 memakai SHA-512
(FIPS 180-4) — di sini diambil dari `hashlib`
pustaka standar dan dinyatakan terbuka; subjek
build ini adalah kurva + protokol tanda
tangannya, bukan hash-nya (keluarga SHA-2 sudah
dibangun dari definisi di build 26).

## Lingkup

MASUK:
- Aritmetika medan GF(2^255-19), kurva twisted
  Edwards -x²+y² = 1+dx²y², titik basis,
  enkode/dekode titik (bit tanda x di bit 255).
- Pembuatan kunci dari benih 32 byte (SHA-512 +
  clamping), tanda tangan deterministik persis
  RFC §5.1.5–5.1.6, verifikasi §5.1.7.
- Penolakan: S di luar [0, L), titik tak sah /
  tak terdekode, tanda tangan yang diubah.

DILUAR (tercatat):
- Ed25519ph/ctx, Ed448. Kecepatan & ketahanan
  saluran-samping (implementasi edukasi; rumus
  titik afin dengan inversi modular — jelas,
  bukan cepat).

## Irisan

- [x] Irisan 1 — Medan + kurva: konstanta dari
  definisi (d dari rasio -121665/121666), titik
  basis terkompresi == jangkar RFC, L·B == O,
  enkode/dekode titik bolak-balik.
- [x] Irisan 2 — Kunci + tanda tangan: kelima
  vektor resmi §7.1 (pesan 0, 1, 2, 1023 byte,
  SHA(abc)) byte-exact.
- [x] Irisan 3 — Verifikasi + diferensial:
  PyNaCl menandatangani -> kita verifikasi dan
  sebaliknya (kunci/pesan acak), perusakan bit
  ditolak, S/titik liar ditolak.

## Pagar selesai

- [x] `uji_irisan1.py` … `uji_irisan3.py` hijau.
- [x] `CATATAN.md` satu halaman per irisan.
- [ ] Repo GitHub publik
  `build-your-own-ed25519-python` terbit dan
  terverifikasi (SHA blob lokal == remote, halaman
  publik terbaca).
