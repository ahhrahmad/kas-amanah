# Kas Masjid — PRD

Dokumen kebutuhan program · KKN 2026 · Versi 2.0 · 10 Desember 2026
Status: demo live. Nama masjid belum final, dokumen ini memakai "Kas Masjid".

**Ringkasan:** bendahara tetap mencatat kas di Google Sheets, jamaah melihat saldo dengan memindai QR. Tidak ada aplikasi baru, tidak ada biaya bulanan, dan tidak ada server yang harus dijaga.

---

## 1. Latar belakang

Kas masjid biasanya dilaporkan lisan saat pengajian atau Jumatan. Cara ini punya tiga akibat:

- Jamaah yang tidak hadir tidak tahu saldo dan tidak punya cara mencarinya.
- Pengurus harus menjawab pertanyaan yang sama berulang kali.
- Transparansi bergantung pada siapa yang kebetulan hadir, bukan pada catatan yang terbuka.

Program ini memindahkan laporan kas ke tempat yang bisa dibuka kapan saja, tanpa mengubah cara bendahara bekerja.

---

## 2. Tujuan dan manfaat

| Pihak | Manfaat |
|---|---|
| Jamaah | tahu saldo dan transaksi terbaru tanpa harus hadir atau bertanya |
| Bendahara | tidak ada aplikasi baru; mencatat tetap di Google Sheets |
| Pengurus | laporan bisa ditunjukkan kapan saja, tidak perlu disiapkan ulang |
| Mahasiswa | belajar membangun, menguji, dan menyerahkan sistem ke pengguna non-teknis |

| Indikator keberhasilan | Target |
|---|---|
| Waktu dari scan sampai saldo terlihat | di bawah 5 detik di jaringan seluler |
| Biaya operasional | Rp 0 per bulan |
| Bendahara bisa menambah transaksi sendiri | setelah pelatihan sekitar 10 menit |
| Halaman tidak menampilkan angka salah | saat data bermasalah, muncul peringatan atau halaman gagal |

---

## 3. Posisi terhadap pembukuan masjid

Ini bagian yang perlu ditegaskan sejak awal.

| Bukan | Adalah |
|---|---|
| sistem akuntansi | lapisan publikasi di atas catatan bendahara |
| pengganti buku kas | tampilan ringkas untuk jamaah |
| bukti kuitansi atau audit | alat transparansi, bukan alat pembuktian |
| pencatat transaksi | pembaca data yang sudah dicatat |

Angka yang tampil berasal sepenuhnya dari Google Sheets. Kalau catatan bendahara salah, halaman ikut salah. Karena itu program ini tidak menghapus kewajiban pembukuan yang sudah ada; ia hanya membuat hasilnya bisa dilihat jamaah.

---

## 4. Pengguna

| Pengguna | Kebutuhan |
|---|---|
| Jamaah | saldo dan transaksi terbaru, tanpa login |
| Bendahara | mencatat transaksi tanpa aplikasi baru |
| Pengurus | memastikan laporan bisa dipertanggungjawabkan |
| Mahasiswa KKN | membangun, menguji, melatih, dan menyerahkan |

---

## 5. Ruang lingkup

| Termasuk | Tidak termasuk |
|---|---|
| kas masuk dan kas keluar | wakaf, zakat, inventaris aset |
| saldo berjalan | nama donatur dan bukti transfer |
| 12 transaksi terbaru | login dan hak akses berjenjang |
| detail per transaksi | panel admin sendiri |
| QR dan panduan satu lembar | rekap bulanan dan ekspor laporan |
| satu masjid | beberapa masjid sekaligus |

---

## 6. Cara kerja

```
Bendahara mencatat  →  Data di Google Sheets  →  Halaman kas  →  QR
    (Sheets)              (tab Kas)              (satu file)    (dipindai)
```

| Bagian | Fungsinya | Siapa yang mengurus |
|---|---|---|
| Tempat mencatat | Google Sheets, tab `Kas` | bendahara |
| Tautan baca | alamat khusus yang hanya bisa membaca isi sheet | Google, otomatis |
| Halaman kas | menampilkan saldo, total, dan daftar transaksi | mahasiswa |
| QR | membuka halaman kas | dicetak dan ditempel |

Kenapa tidak memakai aplikasi kas yang sudah jadi: aplikasi seperti itu menambah akun, biaya, dan pelatihan baru. Di sini bendahara tetap memakai Google Sheets yang sudah dikenal, dan tidak ada data yang perlu dipindahkan.

---

## 7. Alur kerja bendahara

1. Buka sheet **Kas Masjid**, tab `Kas`.
2. Tulis di baris kosong paling bawah.
3. Isi empat kolom: Tanggal, Keterangan, Masuk, Keluar.
4. Tunggu 1–5 menit, lalu buka halaman kas untuk memastikan angkanya masuk.
5. Selesai. Tidak ada tombol simpan atau unggah.

Yang tidak boleh:

- Menambah baris di atas header, atau mengubah nama header.
- Membuat baris `Saldo awal` baru di tengah data.
- Menaruh total atau catatan di dalam area data.

---

## 8. Data yang dicatat

Satu tabel, tanpa relasi antar tabel. Header harus di baris pertama.

| Kolom | Isi | Aturan |
|---|---|---|
| Tanggal | tanggal transaksi | format `yyyy-mm-dd` |
| Keterangan | nama transaksi | wajib, singkat, beda tiap kegiatan |
| Masuk | uang masuk | angka saja, tanpa `Rp` |
| Keluar | uang keluar | angka saja, tanpa `Rp` |

Aturan:

- **Satu** baris `Saldo awal` di paling atas sebagai titik mulai, dan tidak dihitung sebagai transaksi.
- Satu transaksi satu baris. Tiga pengajian dalam seminggu berarti tiga baris dengan tanggal masing-masing.
- Keterangan harus membedakan kegiatan: "Infaq pengajian Senin" lebih baik daripada "Infaq".

Contoh isi sheet:

| Tanggal | Keterangan | Masuk | Keluar |
|---|---|---|---|
| 2026-11-01 | Saldo awal | 1600000 | |
| 2026-11-07 | Infaq Jumat | 1250000 | |
| 2026-11-10 | Bayar listrik | | 450000 |
| 2026-12-05 | Infaq Jumat | 1100000 | |
| 2026-12-05 | Alat kebersihan | | 250000 |

---

## 9. Yang dilihat jamaah

| Tampilan | Perilaku |
|---|---|
| Saldo | saldo awal + semua uang masuk − semua uang keluar |
| Ringkasan | total uang masuk dan total uang keluar dari semua baris |
| Daftar | 12 transaksi terbaru; label berubah jadi `12 dari N catatan` kalau lebih |
| Detail | ketuk satu baris untuk melihat keterangan, nominal, dan tanggal |
| Peringatan | baris yang tidak terbaca disebutkan jumlahnya, tidak dihitung diam-diam |
| Gagal memuat | saldo ditandai `—`, muncul pesan dan tombol **Coba lagi** |

---

## 10. Pengendalian dan keterbatasan

| Sudah dijaga | Belum dijaga |
|---|---|
| halaman hanya bisa membaca, tidak bisa mengubah data | pencatatan masih satu orang, tanpa verifikasi kedua |
| baris bermasalah ditandai, bukan dihitung diam-diam | tidak ada kuitansi atau bukti fisik yang tersimpan |
| baris `Saldo awal` dipisahkan dari daftar transaksi | salah ketik yang tetap berupa angka tidak terdeteksi |
| riwayat revisi Google Sheets menyimpan jejak perubahan | tidak ada jejak audit khusus untuk halaman |
| tidak ada nama donatur yang ditampilkan | data pribadi tetap ada di sheet dan harus dijaga pengurus |

---

## 11. Biaya dan sumber daya

| Komponen | Biaya |
|---|---|
| Google Sheets | Rp 0 |
| Hosting halaman | Rp 0 |
| Lisensi perangkat lunak | Rp 0 |
| Server | tidak ada |
| Pelatihan bendahara | sekitar 10 menit |
| Perawatan rutin | tidak ada pembaruan berkala |

Yang tetap dibutuhkan: satu akun Google milik masjid, satu akun GitHub sebagai tempat halaman, dan koneksi internet saat halaman dibuka.

---

## 12. Bukti pengujian

| Yang diuji | Hasil |
|---|---|
| Hitung saldo dari data uji 9 baris | Rp 4.250.000, cocok dengan hitung manual |
| Daftar lebih dari 12 baris | 12 tampil, label `12 dari 15 catatan` |
| Header wajib dihapus | halaman menolak menampilkan angka dan memberi tombol **Coba lagi** |
| Baris dengan nominal kosong | baris dilewati dan jumlahnya disebutkan |
| Koneksi data digagalkan | saldo `—`, pesan gagal, lalu pulih setelah **Coba lagi** |
| Layar HP 390 px | saldo satu baris, detail transaksi bisa dibuka dan ditutup |
| QR | hasil pembacaan ulang sama persis dengan alamat halaman |

Waktu muat: sekitar 1–1,7 detik di jaringan rumah. Pada jaringan lambat (1,6 Mbps) sekitar 1,3 detik. Angka pada tabel ini memakai data uji, bukan kas sebenarnya.

---

## 13. Risiko dan batasan

- Data di halaman bisa telat 1–5 menit dari sheet karena cache publikasi Google.
- Tidak ada validasi pihak kedua; kesalahan ketik hanya terdeteksi kalau bentuknya tidak masuk akal (misal nominal kosong).
- Kalau Google atau internet mati, halaman menampilkan keadaan gagal, bukan angka lama.
- QR hanya menunjuk ke satu alamat. Kalau repo dihapus atau di-rename, QR harus dicetak ulang.
- Keberlanjutan bergantung pada penyerahan akun Google dan GitHub, bukan hanya file.

---

## 14. Metode dan partisipasi

- **Observasi:** melihat cara bendahara mencatat dan cara jamaah bertanya soal kas.
- **Wawancara:** menentukan empat kolom yang benar-benar dipakai, dan menghapus kolom yang tidak dipakai.
- **Kesepakatan format:** header, penulisan tanggal, dan aturan satu saldo awal ditetapkan bersama bendahara.
- **Pelatihan:** bendahara menambah satu transaksi sendiri, lalu memeriksa hasilnya di halaman.
- **Evaluasi:** halaman diuji dengan data bermasalah untuk memastikan tidak menampilkan angka salah.

---

## 15. Keberlanjutan dan serah terima

1. Pastikan sheet sudah dipublikasikan dan halaman membaca data yang benar.
2. Transfer kepemilikan sheet ke akun masjid; penerima menekan **Terima kepemilikan**.
3. Cek tautan baca yang lama masih mengembalikan data.
4. Serahkan akses repo, akun GitHub, file QR, dan panduan bendahara.
5. Latih bendahara sekali lagi setelah serah terima.

Rencana: H-7 siapkan QR dan panduan, hari H demo dan pelatihan, pasca KKN pantau satu kali lalu serahkan penuh.

---

## 16. Istilah

| Istilah | Arti di proyek ini |
|---|---|
| Google Sheets | tempat bendahara mencatat, sekaligus sumber data halaman |
| Halaman kas | satu halaman web yang dibuka jamaah lewat QR |
| Tautan baca | alamat khusus dari Google yang hanya bisa membaca isi sheet |
| QR | gambar yang dipindai kamera HP untuk membuka halaman |

---

## Lampiran teknis

- Halaman berupa satu file `index.html` (±19 KB, 660 baris), tanpa framework dan tanpa proses build.
- Di-host di GitHub Pages dari repo `ahhrahmad/kas-amanah`, branch `main`.
- Data diambil dari tautan publikasi TSV tab `Kas` saat halaman dibuka, tanpa kunci API.
- Halaman hanya melakukan pembacaan; tidak ada operasi tulis ke sheet.
- Kolom dibaca berdasarkan nama header, sehingga urutan kolom bebas dan kolom tambahan diabaikan.
- Nominal menerima `1250000`, `1.250.000`, maupun `Rp 1.250.000`; tanggal menerima `2026-12-05` dan `5/12/2026`.
- Tampilan diuji pada lebar 320–1280 px; saldo tidak pernah terpotong atau turun baris.
- QR tersedia dalam PNG 1640 px dan SVG, koreksi galat level Q, hitam di atas putih, sudah diverifikasi dengan pembaca QR.
- Kode sumber: `https://github.com/ahhrahmad/kas-amanah`.

---

## Catatan status

- Sheet saat dokumen ini ditulis masih berisi data uji, termasuk satu baris `Infaq Jumat 5 Des` tanpa nominal. Isi atau hapus sebelum demo.
- Nama masjid di judul halaman masih generik dan perlu diganti setelah nama final.
- Angka pada bagian 12 adalah data uji, bukan kas sebenarnya.
