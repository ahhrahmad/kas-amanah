# Kartu tanya-jawab — presentasi 10 menit

Buka `slides/kas-masjid.html` di browser. Tombol: **← →** pindah slide, **N** catatan pembicara, **F** layar penuh, **Ctrl+P** jadi PDF.

Jawab satu kalimat, lalu tunjuk slide-nya. Jangan menjelaskan lebih dari yang ditanya.

| # | Pertanyaan | Jawaban singkat | Rujukan |
|---|---|---|---|
| 1 | Ini sistem akuntansi? | Bukan. Ini lapisan publikasi di atas catatan bendahara; tidak ada jurnal, kuitansi, atau audit. | Slide 4 |
| 2 | Kenapa tidak pakai backend sendiri? | Sekitar 200 baris per tahun. Server, login, dan backup hanya menambah beban; biayanya nol dengan layanan Google dan GitHub Pages. | Slide 10, Lampiran C |
| 3 | Kalau data di sheet salah? | Halaman tidak memvalidasi isi. Baris yang bentuknya rusak ditandai dan dilewati; salah ketik yang tetap berupa angka tidak terdeteksi. | Slide 9 |
| 4 | Keamanannya bagaimana? | Akses sheet dibatasi. Yang publik hanya tab Kas, hanya bisa dibaca. Tidak ada nama donatur dan halaman tidak bisa menulis. | Slide 9, 11 |
| 5 | Kalau internet atau Google mati? | Halaman menampilkan keadaan gagal dan tombol Coba lagi. Data tetap utuh di sheet. | Lampiran B |
| 6 | Bagian mana yang kamu kerjakan? | Frontend, kontrak data, integrasi tautan baca, penanganan gagal, QR, pengujian, dan serah terima. | Slide 5, Lampiran C |
| 7 | Berapa biayanya? | Rp 0 per bulan. Yang dibutuhkan hanya akun Google masjid dan akun GitHub. | Slide 10 |
| 8 | Setelah KKN siapa yang merawat? | Bendahara mengisi sheet seperti biasa; pengurus memegang akun Google dan GitHub. Tidak ada pembaruan berkala. | Slide 11 |
| 9 | Kenapa kolom kategori dihapus? | Tidak pernah dipakai untuk menyaring atau menjumlah, jadi hanya menambah isian. | — |
| 10 | Kenapa cuma 12 transaksi yang tampil? | Supaya halaman pendek di HP. Saldo dan total tetap dihitung dari semua baris. | — |

## Kalau ditanya angka

- Saldo, total masuk, dan total keluar dihitung dari **semua** baris, bukan 12 yang tampil.
- Data di sheet saat ini masih **data uji**. Jangan sebut sebagai kas sebenarnya.
- Muat halaman sekitar **1–1,7 detik** di jaringan rumah.

## Tiga kalimat yang jangan diucapkan

- "Sistem informasi akuntansi" — bukan.
- "Real-time" — ada jeda 1–5 menit.
- "Aman" — lebih tepat: halaman hanya membaca dan sheet dibatasi.
