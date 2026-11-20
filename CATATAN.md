# CATATAN — Build 28: Ed25519

Satu halaman per irisan: konsep inti + temuan.
Panduan: RFC 8032. Jangkar: vektor resmi §7.1.
Wasit: PyNaCl (libsodium).

## Irisan 1 — Medan + kurva (12)

**Konsep.** Kurva -x² + y² = 1 + dx²y² di
GF(2²⁵⁵−19), dengan d bukan konstanta ajaib:
d = −121665/121666 mod p, dihitung dari rasio
definisinya dan dicocokkan ke nilai tercetak
RFC. Titik memakai koordinat extended
(X, Y, Z, T) sehingga penjumlahan tidak butuh
inversi modular sama sekali — inversi hanya
muncul sekali, saat titik dienkode.

**Temuan.** Bukti emas pra-kode lulus sebelum
tanda tangan apa pun dibuat: enkode titik basis
menghasilkan persis `586666…66` (jangkar RFC
§5), L·B adalah identitas, dan (L+1)·B kembali
ke B. Tiga cek itu membuktikan medan, rumus
tambah, dan enkode sekaligus — separuh sistem
terverifikasi sebelum separuh sisanya ditulis.

## Irisan 2 — Kunci + tanda tangan (10)

**Konsep.** Benih 32 byte di-hash SHA-512:
paruh bawah dijepit menjadi skalar a, paruh
atas menjadi awalan nonce. Tanda tangan:
r = H(awalan ‖ pesan) mod L, R = rB,
S = (r + H(R ‖ A ‖ pesan)·a) mod L.

**Temuan.** Hambatannya bukan matematika
melainkan dokumen: ekstraktor vektor pertamaku
menemukan 0 vektor karena potongan teksnya
mendarat di *daftar isi* RFC, lalu 192 dari
1023 byte karena blok hex vektor 1024 terbelah
jeda halaman dan baris kosong kukira akhir
medan. Dua-duanya diperbaiki di harness, bukan
di kode — dan panjang setiap medan diassert,
jadi ekstraksi yang kurang akan selalu berisik,
tidak pernah diam-diam lolos.

## Irisan 3 — Verifikasi + diferensial (91)

**Konsep.** Verifikasi adalah satu persamaan:
[S]B == R + [H(R ‖ A ‖ pesan)]A, ditambah pagar
S < L dan kedua titik harus terdekode sah.
Persamaan saja tidak cukup — tanpa pagar S,
tanda tangan bisa digeser sebesar L.

**Temuan.** Diferensial dua arah melawan
libsodium bersih pada kunci/pesan acak:
tanda tangan build ini diterima PyNaCl dan
sebaliknya. Perusakan satu bit di empat posisi
sampel selalu ditolak. Titik liar dengan
y ≥ p ditolak sebagai nilai kembalian False,
bukan pengecualian — API verifikasi yang melempar
pada masukan musuh adalah API yang akan crash
di tempat yang paling tidak diinginkan.
