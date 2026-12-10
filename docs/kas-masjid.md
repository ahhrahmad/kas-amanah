# Kas Masjid — PRD

Program KKN 2026 · Versi 1.0 · 10 Desember 2026
Status: demo live. Nama masjid belum final (dokumen ini memakai "Kas Masjid").

**Satu kalimat:** bendahara mencatat kas di Google Sheets, jamaah melihat saldo dengan memindai QR.

---

## 1. Masalah dan tujuan

Kas masjid biasanya hanya dilaporkan lisan saat pengajian. Jamaah yang tidak hadir tidak tahu saldo, dan pengurus tidak punya rekap yang bisa dilihat kapan saja.

Tujuan:

1. Jamaah bisa melihat saldo, uang masuk, uang keluar, dan transaksi terbaru dari HP.
2. Bendahara tetap bekerja seperti biasa: mengetik di Google Sheets.
3. Tidak ada biaya operasional dan tidak ada server yang harus dijaga.

| Indikator | Target |
|---|---|
| Waktu dari scan sampai saldo terlihat | di bawah 5 detik di jaringan seluler |
| Biaya bulanan | Rp 0 |
| Bendahara bisa menambah transaksi tanpa bantuan mahasiswa | ya, setelah 10 menit pelatihan |
| Halaman tetap terbaca saat data bermasalah | ya, dengan peringatan, bukan angka salah |

---

## 2. Pengguna

| Pengguna | Kebutuhan |
|---|---|
| Jamaah | saldo dan transaksi terbaru, tanpa login |
| Bendahara | mencatat transaksi, tanpa aplikasi baru |
| Pengurus | memastikan laporan bisa dipertanggungjawabkan |
| Mahasiswa KKN | membangun, menguji, dan menyerahkan |

---

## 3. Ruang lingkup

**Termasuk**

- Kas masuk dan kas keluar.
- Saldo berjalan, total masuk, total keluar.
- Daftar 12 transaksi terbaru dan detail per transaksi.
- QR untuk membuka halaman.
- Panduan satu lembar untuk bendahara.

**Tidak termasuk**

- Wakaf, inventaris aset, dan zakat.
- Nama donatur dan bukti transfer.
- Login, hak akses berjenjang, dan panel admin sendiri.
- Lebih dari satu masjid.
- Rekap per bulan dan ekspor laporan.

---

## 4. Arsitektur

```
Bendahara                     Jamaah
    │ isi                        │ scan QR
    ▼                            ▼
Google Sheets  ──TSV──►  index.html (GitHub Pages)
 (database)    read-only    (frontend)
```

| Lapisan | Di proyek ini | Dikelola oleh |
|---|---|---|
| Frontend | `index.html`: tampilan, hitung, urut, format | mahasiswa |
| Database | Google Sheets, tab `Kas`, 1 tabel | bendahara |
| Backend / API | link publish TSV, hanya baca | Google |
| Hosting | GitHub Pages, branch `main` | mahasiswa |
| Autentikasi | akun Google untuk sheet; halaman publik tanpa login | Google |

Tidak ada backend buatan sendiri. Alasannya di bagian 9.

---

## 5. Data

Satu tabel, tanpa relasi. Header harus di baris 1.

| Kolom | Isi | Aturan |
|---|---|---|
| Tanggal | tanggal transaksi | format `yyyy-mm-dd` |
| Keterangan | nama transaksi | wajib, singkat dan beda tiap kegiatan |
| Masuk | nominal uang masuk | angka mentah, tanpa `Rp` |
| Keluar | nominal uang keluar | angka mentah, tanpa `Rp` |

Aturan data:

- **Satu** baris `Saldo awal` di paling atas. Baris ini menjadi titik mulai dan tidak dihitung sebagai transaksi.
- Satu transaksi satu baris. Tiga pengajian dalam seminggu berarti tiga baris dengan tanggal masing-masing.
- Tambah baris di bawah. Jangan menyisipkan baris di atas header.
- Jangan menaruh total atau catatan di dalam area data.

Contoh:

| Tanggal | Keterangan | Masuk | Keluar |
|---|---|---|---|
| 2026-11-01 | Saldo awal | 1600000 | |
| 2026-11-07 | Infaq Jumat | 1250000 | |
| 2026-11-10 | Bayar listrik | | 450000 |
| 2026-12-05 | Infaq Jumat | 1100000 | |
| 2026-12-05 | Alat kebersihan | | 250000 |

---

## 6. Integrasi

- Sheet dipublikasikan lewat **File → Bagikan → Publikasikan ke web**, hanya tab `Kas`, format TSV.
- Halaman mengambil data dengan `fetch` dan `cache: "no-store"`. Tidak ada kunci API dan tidak ada token.
- Link publish bersifat **read-only**. Halaman tidak bisa menulis, mengubah, atau menghapus data.
- Akses umum sheet diatur **Dibatasi**; publikasi tetap berjalan dan hanya tab `Kas` yang terbuka.
- Perubahan di sheet butuh **1–5 menit** sampai terlihat di halaman karena cache publikasi Google.
- Link publish mati kalau publikasi dihentikan. Link baru berarti `URL_SCREEN` di halaman harus diganti.

---

## 7. Fitur

| Fitur | Perilaku |
|---|---|
| Saldo | dihitung dari semua baris: saldo awal + masuk − keluar |
| Ringkasan | total masuk dan total keluar dari semua baris |
| Daftar transaksi | 12 terbaru, urut tanggal turun; label berubah jadi `12 dari N catatan` |
| Detail | ketuk baris: keterangan, nominal bertanda, tanggal, jenis uang |
| Peringatan baris | baris rusak dilewati dan jumlahnya disebutkan |
| Keadaan gagal | saldo `—`, pesan gagal, tombol **Coba lagi** |
| Tampilan | mobile-first, angka saldo tidak pernah terpotong atau turun baris |
| Aksesibilitas | kontras teks minimal 4.5:1, hormati `prefers-reduced-motion` |
| QR | PNG dan SVG, isi `https://ahhrahmad.github.io/kas-amanah/` |

Frontend: satu file `index.html`, 660 baris, ±19 KB. Tanpa framework, tanpa build step. Satu-satunya aset luar adalah Google Fonts.

Fungsi utama di dalam file:

| Fungsi | Tugas |
|---|---|
| `urai(tsv)` | membaca TSV berdasarkan nama header, memisahkan saldo awal, menghitung baris rusak |
| `angka(sel)` | mengambil digit saja, jadi `1.250.000` dan `Rp 450.000` sama-sama terbaca |
| `tanggal(sel)` | menerima `2026-12-05` dan `5/12/2026` |
| `tampilkan(data)` | menghitung total, mengurutkan, memotong 12 baris, mengisi halaman |
| `hitungNaik()` | animasi angka saldo, dilewati kalau pengguna minta gerak dikurangi |
| `muat()` | mengambil TSV, menangani gagal, menyediakan tombol coba lagi |

---

## 8. Penanganan masalah

| Kondisi | Yang terjadi |
|---|---|
| Salah satu dari 4 header hilang | halaman menampilkan keadaan gagal, bukan angka salah |
| Baris tanpa tanggal, keterangan, atau nominal | baris dilewati, muncul `N baris di sheet tidak terbaca` |
| Nominal ditulis `Rp 1.250.000` | tetap terbaca 1250000 |
| Kolom tambahan di kanan | diabaikan, halaman tidak berubah |
| Urutan kolom diubah | tetap terbaca karena header dicari per nama |
| Internet mati atau link publish dicabut | keadaan gagal dan tombol **Coba lagi**; data tetap utuh di sheet |
| JavaScript mati | pesan `noscript` menjelaskan halaman butuh JavaScript |
| Lebar layar 320–1280 px | saldo satu baris, ukuran font menyesuaikan |

Yang tidak bisa dideteksi: header yang diganti nama tapi artinya sama, dan perbedaan antara internet mati dan link publish yang dicabut.

---

## 9. Keputusan desain

| Keputusan | Alasan |
|---|---|
| Tanpa backend sendiri | ±200 baris per tahun; server, login, dan backup hanya menambah beban tanpa manfaat |
| Tanpa framework dan build | satu file bisa di-host siapa saja, dibuka di mana saja, dan tidak perlu di-update |
| Baca header per nama | urutan kolom bebas dan kolom tambahan aman |
| Hanya 12 baris tampil | halaman pendek di HP; total tetap dihitung dari semua baris |
| QR hitam di atas putih, koreksi Q | tetap terbaca di kamera murah dan saat kertas sedikit kotor |
| Kolom Kategori dihapus | tidak pernah dipakai untuk menyaring atau menjumlah, hanya menambah isian |
| Tanpa rekap bulanan | bukan kebutuhan jamaah; filter tanggal di Sheets cukup untuk pengurus |

---

## 10. Pengujian

| Yang diuji | Hasil |
|---|---|
| Saldo dari data uji 9 baris | Rp 4.250.000, cocok dengan hitung manual |
| Daftar lebih dari 12 baris | 12 tampil, label `12 dari 15 catatan` |
| Header wajib dihapus | keadaan gagal, tombol **Coba lagi** muncul |
| Baris nominal kosong | baris dilewati, peringatan 1 baris tampil |
| Permintaan data digagalkan | saldo `—`, keadaan gagal; **Coba lagi** memulihkan |
| Layar 390 px dan dialog | saldo satu baris, dialog terbuka dan tertutup |
| Deploy GitHub Pages | 404 sesaat, lalu 200; isi halaman diverifikasi |
| QR | hasil decode `zbarimg` sama persis dengan URL live |

Hasil terukur: halaman ±0.4 detik, data TSV 1.0–1.7 detik, total ±1–1.7 detik di jaringan rumah. Pada throttle 1.6 Mbps/150 ms sekitar 1.3 detik.

---

## 11. Batasan dan risiko

- Data di halaman bisa telat 1–5 menit dari sheet.
- Tidak ada validasi di server; kesalahan ketik hanya terdeteksi sebagai baris tidak terbaca.
- Kalau Google atau internet mati, halaman menampilkan keadaan gagal.
- QR hanya menunjuk ke URL GitHub. Kalau repo dihapus atau di-rename, QR mati dan harus dicetak ulang.
- Akun GitHub dan Google adalah jalur serah-terima; keduanya harus diserahkan, bukan hanya filenya.

---

## 12. Serah terima

1. Pastikan sheet sudah dipublikasikan dan halaman membaca data yang benar.
2. Transfer kepemilikan sheet ke akun masjid; penerima menekan **Terima kepemilikan**.
3. Cek link publish lama masih mengembalikan TSV.
4. Serahkan: akses repo, akun GitHub Pages, file QR, dan panduan bendahara.
5. Latih bendahara: tambah satu transaksi, lihat hasilnya di halaman.

Rencana: H-7 siapkan QR dan panduan, hari H demo dan pelatihan, pasca KKN pantau satu kali lalu serahkan penuh.

---

## 13. Istilah

| Istilah | Arti di proyek ini |
|---|---|
| Frontend | halaman yang dilihat jamaah (`index.html`) |
| Database | Google Sheets tab `Kas` |
| Backend | tidak ada kode sendiri; yang dipakai link publish read-only dari Google |
| API | link TSV yang dibaca halaman |
| Static site | halaman tanpa server aplikasi, hanya file yang di-host |
| Cache | salinan sementara; penyebab data telat 1–5 menit |

---

## 14. Pertanyaan yang sering muncul

| Pertanyaan | Jawaban |
|---|---|
| Ini full-stack? | Bukan. Frontend sendiri, database dan API memakai layanan Google. Ini keputusan desain, bukan kekurangan. |
| Data masuk bagaimana? | Bendahara mengetik di Google Sheets. Itu panel admin-nya. |
| Kalau data salah? | Halaman menandai baris yang tidak terbaca, tidak menghitung diam-diam. |
| Keamanannya? | Sheet dibatasi, yang publik hanya tab `Kas` read-only. Tidak ada nama donatur dan halaman tidak bisa menulis. |
| Kalau Google mati? | Muncul keadaan gagal dan tombol coba lagi; data tetap di sheet. |
| Bagian mana yang dikerjakan? | Frontend, kontrak data, integrasi, penanganan gagal, QR, pengujian, dan serah-terima. |
| Kenapa tidak pakai aplikasi kas yang sudah ada? | Aplikasi itu menambah akun dan pelatihan baru; di sini bendahara tetap di Sheets yang sudah dikenal. |

---

## Catatan status

- Sheet saat dokumen ini ditulis masih berisi **data uji**, termasuk satu baris `Infaq Jumat 5 Des` tanpa nominal. Isi atau hapus sebelum demo.
- Nama masjid di `<title>` dan `<h1>` masih generik.
- Angka pada bagian 10 adalah data uji, bukan data kas sebenarnya.
