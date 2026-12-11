#!/usr/bin/env python3
"""Deck Kas Masjid: satu sumber isi, dua keluaran (HTML dan PPTX).

Jalankan:  python3 slides/buat.py
Hasil:     slides/kas-masjid.html, slides/kas-masjid.pptx
"""

import html
import math
import random
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parent
ASET = ROOT / "aset"
PNG = ASET / "png"
FONT = ROOT / "fonts"

# ---------------------------------------------------------------- warna & ukuran

SERAMBI = "F1F4EE"
KERTAS = "FFFFFF"
TINTA = "11261D"
ABU = "5D6F66"
HIJAU = "0D6B4B"
HIJAU_TUA = "0B3A2B"
KUNINGAN = "B58A3C"
KUNINGAN_TUA = "8A6526"
BATA = "B0412E"
KREM = "FBF3DC"
PITA = "E6D9BE"

W, H = 1280, 720
EMU_PX = 9525  # 96 dpi


def emu(px):
    return Emu(int(px * EMU_PX))


def rgb(hexstr):
    return RGBColor.from_string(hexstr)


# ---------------------------------------------------------------- aset

def _path(points, close=False):
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in points)
    return d + (" Z" if close else "")


def _kotak_gores(w, h, seed, langkah=13, jitter=1.5):
    rng = random.Random(seed)
    pts = []

    def sisi(x0, y0, x1, y1):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / langkah))
        for i in range(n):
            t = i / n
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))

    sisi(10, 12, w - 8, 8)
    sisi(w - 8, 8, w - 5, h - 10)
    sisi(w - 5, h - 10, 12, h - 6)
    sisi(12, h - 6, 8, 9)
    pts.append((9, 6))  # lewat sedikit dari titik awal
    out = [(x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter)) for x, y in pts]
    return out


def _svg(w, h, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'fill="none" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    )


def tulis_aset():
    ASET.mkdir(parents=True, exist_ok=True)
    PNG.mkdir(parents=True, exist_ok=True)

    # kertas: warna serambi + butiran halus + serat pendek
    rng = np.random.default_rng(11)
    dasar = np.array([241, 244, 238], dtype=np.float32)
    noise = rng.normal(0, 2.6, (720, 1280, 1))
    img = np.clip(dasar + noise, 0, 255).astype(np.uint8)
    gambar = Image.fromarray(img, "RGB")
    d = ImageDraw.Draw(gambar)
    for _ in range(240):
        x, y = rng.integers(0, 1280), rng.integers(0, 720)
        p = rng.integers(4, 26)
        warna = (232, 236, 228) if rng.random() < 0.5 else (246, 248, 242)
        d.line([(int(x), int(y)), (int(x + p), int(y))], fill=warna, width=1)
    gambar.save(ASET / "kertas.jpg", quality=88)

    for nama, w, h, seed in (("kotak-1", 420, 300, 3), ("kotak-2", 420, 300, 8)):
        p = _kotak_gores(w, h, seed)
        p2 = [(x + 1.1, y + 1.5) for x, y in p]
        body = (
            f'<path d="{_path(p, True)}" stroke="#11261D" stroke-width="2.1" opacity=".62"/>'
            f'<path d="{_path(p2, True)}" stroke="#11261D" stroke-width="1.3" opacity=".28"/>'
        )
        (ASET / f"coretan-{nama}.svg").write_text(_svg(w, h, body))

    # garis bawah
    rng = random.Random(21)
    a = [(8 + i * 12, 14 + rng.uniform(-3, 3) + 6 * math.sin(i / 5)) for i in range(33)]
    b = [(8 + i * 11, 24 + rng.uniform(-2, 2) + 4 * math.sin(i / 4 + 1)) for i in range(34)]
    body = (
        f'<path d="{_path(a)}" stroke="#11261D" stroke-width="2.4" opacity=".6"/>'
        f'<path d="{_path(b)}" stroke="#11261D" stroke-width="1.4" opacity=".3"/>'
    )
    (ASET / "coretan-garis.svg").write_text(_svg(420, 40, body))

    # panah melengkung
    body = (
        '<path d="M 8 48 C 74 8, 150 62, 226 20" stroke="#11261D" stroke-width="2.4" opacity=".62"/>'
        '<path d="M 204 8 L 228 20 L 206 34" stroke="#11261D" stroke-width="2.4" opacity=".62"/>'
    )
    (ASET / "coretan-panah.svg").write_text(_svg(240, 70, body))

    # lingkaran coretan
    rng = random.Random(5)
    pts = []
    for i in range(46):
        t = (i / 44) * 2 * math.pi * 1.06
        rx, ry = 168, 92
        pts.append((176 + rx * math.cos(t) + rng.uniform(-3, 3), 108 + ry * math.sin(t) + rng.uniform(-3, 3)))
    (ASET / "coretan-lingkar.svg").write_text(
        _svg(360, 220, f'<path d="{_path(pts, True)}" stroke="#11261D" stroke-width="2" opacity=".5"/>')
    )

    # centang & silang
    (ASET / "centang.svg").write_text(
        _svg(60, 60, '<path d="M 9 32 L 23 47 L 51 9" stroke="#0D6B4B" stroke-width="4.4"/>')
    )
    (ASET / "silang.svg").write_text(
        _svg(60, 60, '<path d="M 10 10 L 50 50" stroke="#B0412E" stroke-width="4.2"/>'
                     '<path d="M 50 11 L 11 49" stroke="#B0412E" stroke-width="4.2"/>')
    )

    # PNG untuk PPTX
    for svg in ASET.glob("*.svg"):
        tujuan = PNG / (svg.stem + ".png")
        subprocess.run(
            ["rsvg-convert", "-z", "3", "-o", str(tujuan), str(svg)],
            check=True,
        )


# ---------------------------------------------------------------- isi slide

def teks(x, y, w, isi, size=20, warna=TINTA, font="sans", bold=False,
         lh=1.35, align="left", rot=0):
    return {"t": "teks", "x": x, "y": y, "w": w, "isi": isi, "size": size,
            "warna": warna, "font": font, "bold": bold, "lh": lh,
            "align": align, "rot": rot}


def judul(x, y, w, isi, size=46):
    return teks(x, y, w, isi, size=size, font="serif", lh=1.14)


def tangan(x, y, w, isi, size=26, warna=ABU, rot=0, align="left"):
    return teks(x, y, w, isi, size=size, warna=warna, font="tangan",
                lh=1.12, rot=rot, align=align)


def kartu(x, y, w, h, fill=KERTAS, garis=None, rot=0, radius=3):
    return {"t": "kartu", "x": x, "y": y, "w": w, "h": h, "fill": fill,
            "garis": garis, "rot": rot, "radius": radius}


def sticky(x, y, w, h, isi="", angka="", rot=0, size=20, warna=KREM, warna_teks=TINTA):
    return {"t": "sticky", "x": x, "y": y, "w": w, "h": h, "isi": isi,
            "angka": angka, "rot": rot, "size": size, "warna": warna,
            "warna_teks": warna_teks}


def gores(nama, x, y, w, h, rot=0, flip=False, jaga=True):
    return {"t": "gores", "aset": nama, "x": x, "y": y, "w": w, "h": h,
            "rot": rot, "flip": flip, "jaga": jaga}


def pita(x, y, w, h, rot=0):
    return {"t": "pita", "x": x, "y": y, "w": w, "h": h, "rot": rot}


def garis(x, y, w, warna="D8E0D5", tebal=1):
    return {"t": "garis", "x": x, "y": y, "w": w, "warna": warna, "tebal": tebal}


def tabel(x, y, kolom, header, baris, size=15, tinggi=44, header_fill=HIJAU_TUA,
          angka_kanan=True, x_teks=None):
    return {"t": "tabel", "x": x, "y": y, "kolom": kolom, "header": header,
            "baris": baris, "size": size, "tinggi": tinggi,
            "header_fill": header_fill, "angka_kanan": angka_kanan}


def qr(x, y, w, rot=0):
    return {"t": "gambar", "aset": "qr", "x": x, "y": y, "w": w, "h": w, "rot": rot}


CATATAN = {
    "judul": "Assalamualaikum. Saya mau menunjukkan satu hal kecil yang kami buat untuk masjid: "
             "halaman kas yang bisa dibuka jamaah lewat QR. Tiga menit pertama saya tunjukkan hasilnya, "
             "sisanya saya jelaskan cara kerjanya.",
    "masalah": "Waktu observasi, laporan kas disampaikan lisan saat pengajian. Yang tidak hadir tidak tahu, "
               "dan pengurus menjawab pertanyaan yang sama berulang kali.",
    "ide": "Kami tidak membuat aplikasi baru. Bendahara tetap mencatat di Google Sheets. "
           "Yang kami tambah hanya halaman untuk membaca.",
    "bukan": "Saya perlu tegaskan: ini bukan sistem akuntansi. Tidak ada jurnal, kuitansi, atau audit. "
             "Ini lapisan publikasi di atas catatan bendahara.",
    "cara": "Alurnya empat kotak: bendahara mencatat, data tersimpan di Sheets, halaman membaca lewat "
            "tautan khusus, jamaah membuka lewat QR.",
    "demo": "Silakan scan QR ini. Saya diam sebentar. Yang perlu diperhatikan: saldo, total masuk dan keluar, "
            "dan dua belas transaksi terbaru.",
    "alur": "Bagi bendahara, pekerjaannya tetap sama: buka tab Kas, tulis di baris paling bawah, isi empat kolom, "
            "tunggu satu sampai lima menit.",
    "data": "Datanya satu tabel, empat kolom. Satu baris untuk satu transaksi. Saldo awal hanya satu, di paling atas.",
    "kendali": "Yang bisa kami jamin: halaman hanya membaca, baris rusak ditandai. Yang belum: pencatatan masih "
               "satu orang, tanpa kuitansi, dan salah ketik yang tetap berupa angka tidak terdeteksi.",
    "biaya": "Biayanya nol: hosting nol, lisensi nol, tidak ada server. Pengujiannya sudah kami lakukan dengan "
             "data uji dan data yang sengaja dirusak.",
    "risiko": "Risikonya jujur: data telat satu sampai lima menit, internet mati berarti halaman gagal, dan QR mati "
              "kalau alamat halaman berubah. Karena itu serah terima harus akun, bukan file.",
    "tutup": "Satu kalimat penutup: yang dibutuhkan masjid bukan server baru, tapi data yang bisa dilihat jamaah "
             "tanpa menambah pekerjaan pengurus. Terima kasih.",
    "lampiran-a": "Lampiran ini untuk pertanyaan soal struktur data.",
    "lampiran-b": "Lampiran ini untuk pertanyaan soal penanganan kesalahan.",
    "lampiran-c": "Lampiran ini untuk pertanyaan soal backend dan serah terima.",
}


def slide_judul():
    e = [
        gores("coretan-garis", 96, 300, 380, 34, rot=-1),
        tangan(96, 92, 700, "PROGRAM KKN 2026", size=24, warna=KUNINGAN_TUA),
        judul(96, 132, 760, "Kas masjid yang bisa\ndilihat kapan saja", size=58),
        teks(96, 350, 640, "Satu halaman. Satu QR.\nTanpa aplikasi baru.", size=21, warna=ABU, lh=1.45),
        teks(96, 470, 520, "12 Desember 2026", size=15, warna=ABU),
        kartu(872, 132, 320, 438, rot=-2.4),
        pita(986, 116, 108, 34, rot=-4),
        qr(944, 178, 176),
        tangan(908, 386, 260, "Scan untuk lihat\nkas masjid", size=27, warna=HIJAU_TUA, align="center"),
        teks(908, 478, 260, "ahhrahmad.github.io/\nkas-amanah", size=13, warna=ABU, align="center", lh=1.4),
    ]
    return e, CATATAN["judul"], False


def slide_masalah():
    e = [
        tangan(80, 54, 600, "MASALAH", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 900, "Laporan kas cuma\nterdengar di pengajian", size=46),
        gores("coretan-garis", 80, 240, 430, 34, rot=-0.6),
        sticky(80, 300, 348, 232, isi="Jamaah yang tidak hadir\ntidak tahu saldo", angka="01", rot=-2.2),
        sticky(466, 288, 348, 232, isi="Pertanyaan yang sama\ndijawab berulang kali", angka="02", rot=1.6),
        sticky(852, 302, 348, 232, isi="Transparansi tergantung\nsiapa yang hadir", angka="03", rot=-1.1),
        tangan(86, 570, 700, "dicatat rapi, tapi belum bisa dibaca kapan saja", size=25, warna=ABU, rot=-1),
    ]
    return e, CATATAN["masalah"], True


def slide_ide():
    e = [
        tangan(80, 54, 600, "IDE", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 1000, "Bendahara tetap di Sheets.\nJamaah dapat halaman.", size=48),
        gores("coretan-garis", 84, 250, 470, 34, rot=-0.8),
        kartu(80, 330, 470, 148, rot=-1.6),
        pita(120, 314, 96, 30, rot=-3),
        teks(112, 368, 406, "Tidak ada aplikasi baru", size=24, bold=True),
        teks(112, 412, 406, "bendahara tidak perlu belajar alat lain", size=18, warna=ABU),
        kartu(600, 330, 470, 148, rot=1.4),
        pita(640, 314, 96, 30, rot=2),
        teks(632, 368, 406, "Tidak ada data dipindah", size=24, bold=True),
        teks(632, 412, 406, "angka tetap di Drive masjid", size=18, warna=ABU),
        tangan(80, 556, 760, "satu kebiasaan lama, satu halaman baru", size=25, rot=-0.8),
    ]
    return e, CATATAN["ide"], True


def slide_bukan():
    e = [
        tangan(80, 54, 600, "POSISI", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 900, "Ini bukan\nsistem akuntansi", size=48),
        tangan(720, 96, 420, "penting untuk dijelaskan", size=24, warna=BATA, rot=2),
        kartu(80, 300, 520, 300, fill="F7E9E4", rot=-1.2),
        teks(112, 330, 450, "BUKAN", size=15, warna=BATA, bold=True),
        gores("silang", 112, 378, 26, 26, jaga=False),
        teks(152, 368, 410, "jurnal", size=26),
        gores("silang", 112, 430, 26, 26, jaga=False),
        teks(152, 420, 410, "kuitansi", size=26),
        gores("silang", 112, 482, 26, 26, jaga=False),
        teks(152, 472, 410, "audit", size=26),
        kartu(636, 300, 520, 300, fill=KERTAS, rot=1.1),
        gores("coretan-kotak-1", 628, 290, 536, 322, rot=1, jaga=False),
        teks(668, 330, 450, "ADALAH", size=15, warna=HIJAU, bold=True),
        teks(668, 372, 450, "lapisan publikasi", size=26),
        teks(668, 424, 450, "tampilan untuk jamaah", size=26),
        teks(668, 476, 450, "pembaca data", size=26),
        tangan(80, 620, 1000, "angka tetap tanggung jawab bendahara", size=25, rot=-0.7),
    ]
    return e, CATATAN["bukan"], True


def slide_cara():
    e = [
        tangan(80, 54, 600, "CARA KERJA", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 900, "Empat kotak,\ntanpa server", size=46),
        gores("coretan-garis", 80, 204, 380, 32, rot=-0.7),
    ]
    isi = [
        ("01", "Bendahara\nmencatat"),
        ("02", "Data di\nGoogle Sheets"),
        ("03", "Halaman\nkas"),
        ("04", "QR\ndibagikan"),
    ]
    for i, (nomor, label) in enumerate(isi):
        x = 80 + i * 292
        e.append(gores("coretan-kotak-2" if i % 2 else "coretan-kotak-1", x - 12, 292, 268, 206,
                       rot=-1.4 if i % 2 else 1.2, jaga=False))
        e.append(tangan(x, 318, 244, nomor, size=34, warna=KUNINGAN, align="center"))
        e.append(teks(x + 26, 372, 220, label, size=21, bold=True, align="center", lh=1.3))
        if i < 3:
            e.append(gores("coretan-panah", x + 248, 372, 66, 26, jaga=True))
    e.append(tangan(80, 556, 760, "tautan baca hanya bisa membaca, tidak bisa menulis", size=24, rot=-0.8))
    return e, CATATAN["cara"], True


def slide_demo():
    e = [
        tangan(80, 54, 600, "DEMO", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 700, "Scan,\nlalu lihat", size=50),
        kartu(96, 246, 360, 410, rot=-1.8),
        pita(214, 228, 120, 32, rot=-4),
        qr(148, 292, 256),
        tangan(120, 566, 320, "coba di HP sekarang", size=26, warna=HIJAU_TUA, align="center"),
        teks(560, 236, 620, "Yang perlu diperhatikan", size=16, warna=ABU, bold=True),
    ]
    baris = [("01", "Saldo kas hari ini"),
             ("02", "Uang masuk dan uang keluar"),
             ("03", "Dua belas transaksi terbaru")]
    for i, (n, t) in enumerate(baris):
        y = 300 + i * 104
        e.append(tangan(560, y, 70, n, size=30, warna=KUNINGAN))
        e.append(teks(620, y + 4, 560, t, size=25, bold=True))
        e.append(garis(560, y + 62, 620))
    e.append(tangan(880, 636, 340, "tanpa login, tanpa aplikasi", size=24, rot=-1.2))
    return e, CATATAN["demo"], True


def slide_alur():
    e = [
        tangan(80, 54, 600, "UNTUK BENDAHARA", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 900, "Empat langkah,\ntanpa tombol simpan", size=46),
    ]
    langkah = [
        "Buka tab Kas",
        "Tulis di baris paling bawah",
        "Isi empat kolom",
        "Tunggu 1–5 menit, lalu cek halaman",
    ]
    for i, t in enumerate(langkah):
        y = 268 + i * 88
        e.append(tangan(80, y - 6, 80, f"0{i+1}", size=34, warna=KUNINGAN))
        e.append(teks(166, y, 760, t, size=26, bold=True))
        e.append(garis(80, y + 54, 900))
    e.append(tangan(880, 486, 340, "tanpa pelatihan\naplikasi baru", size=27, warna=HIJAU, rot=-2))
    return e, CATATAN["alur"], True


def slide_data():
    e = [
        tangan(80, 54, 600, "DATA", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 900, "Satu tabel,\nempat kolom", size=46),
        tabel(80, 246, [180, 280, 150, 150],
              ["Tanggal", "Keterangan", "Masuk", "Keluar"],
              [["2026-11-01", "Saldo awal", "1.600.000", ""],
               ["2026-11-07", "Infaq Jumat", "1.250.000", ""],
               ["2026-12-05", "Alat kebersihan", "", "250.000"]],
              size=16, tinggi=46),
        sticky(880, 232, 320, 214, isi="Satu baris “Saldo awal”\ndi paling atas", rot=2.2, size=24),
        pita(1008, 218, 92, 28, rot=-4),
        tangan(80, 470, 700, "tambah baris di bawah, jangan di atas header", size=24, rot=-0.6),
        teks(80, 540, 760, "Format tanggal 2026-12-05. Nominal angka saja, tanpa Rp.", size=17, warna=ABU),
        teks(80, 574, 760, "Keterangan harus membedakan kegiatan: “Infaq pengajian Senin”.", size=17, warna=ABU),
    ]
    return e, CATATAN["data"], True


def slide_kendali():
    e = [
        tangan(80, 54, 600, "PENGENDALIAN", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 1000, "Apa yang bisa dan\ntidak bisa dijamin", size=46),
        kartu(80, 260, 540, 340, fill=KERTAS, rot=-1),
        teks(112, 288, 440, "SUDAH DIJAGA", size=14, warna=HIJAU, bold=True),
    ]
    jaga = ["Halaman hanya bisa membaca", "Baris rusak ditandai, bukan dihitung", "Saldo awal dipisah dari transaksi"]
    for i, t in enumerate(jaga):
        y = 336 + i * 82
        e.append(gores("centang", 112, y, 34, 34, jaga=False))
        e.append(teks(160, y - 4, 420, t, size=20))
    e.append(kartu(660, 260, 540, 340, fill="F7E9E4", rot=1))
    e.append(teks(692, 288, 440, "BELUM DIJAGA", size=14, warna=BATA, bold=True))
    belum = ["Pencatatan masih satu orang", "Tidak ada kuitansi fisik", "Salah ketik angka bisa lolos"]
    for i, t in enumerate(belum):
        y = 336 + i * 82
        e.append(gores("silang", 692, y, 30, 30, jaga=False))
        e.append(teks(738, y - 4, 430, t, size=20))
    e.append(tangan(80, 632, 900, "jujur soal batas lebih meyakinkan", size=24, rot=-0.7))
    return e, CATATAN["kendali"], True


def slide_biaya():
    e = [
        tangan(80, 54, 600, "BIAYA & BUKTI", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 900, "Rp 0 per bulan,\ndan sudah diuji", size=46),
        teks(80, 262, 420, "Rp 0", size=112, font="serif", warna=HIJAU),
        teks(84, 394, 420, "biaya operasional", size=19, warna=ABU),
        teks(84, 426, 420, "hosting, lisensi, server", size=16, warna=ABU),
    ]
    kotak = [("Cocok", "saldo uji sama dengan\nhitung manual"),
             ("1–1,7 dtk", "waktu muat\ndi jaringan rumah"),
             ("12 baris", "batas daftar di halaman,\ntotal tetap penuh"),
             ("100%", "QR terbaca ulang\nsama persis")]
    for i, (angka, ket) in enumerate(kotak):
        x = 560 + (i % 2) * 320
        y = 250 + (i // 2) * 190
        e.append(kartu(x, y, 288, 160, rot=-1.4 if i % 2 == 0 else 1.2))
        e.append(tangan(x + 20, y + 14, 250, angka, size=32, warna=HIJAU_TUA))
        e.append(teks(x + 20, y + 70, 250, ket, size=16, warna=ABU, lh=1.35))
    e.append(tangan(80, 540, 430, "memakai data uji,\nbukan kas asli", size=22, warna=BATA, rot=-1.4))
    return e, CATATAN["biaya"], True


def slide_risiko():
    e = [
        tangan(80, 54, 600, "RISIKO & SERAH TERIMA", size=23, warna=KUNINGAN_TUA),
        judul(80, 92, 900, "Yang bisa gagal\nsetelah KKN", size=46),
        kartu(80, 260, 560, 330, fill="F7E9E4", rot=-1),
        teks(112, 286, 460, "RISIKO", size=14, warna=BATA, bold=True),
    ]
    risiko = ["Data telat 1–5 menit dari sheet", "Internet mati berarti halaman gagal", "QR mati kalau alamat halaman berubah"]
    for i, t in enumerate(risiko):
        y = 334 + i * 80
        e.append(teks(112, y, 500, t, size=20))
        e.append(garis(112, y + 54, 490, warna="E4C9C0"))
    e.append(kartu(680, 260, 520, 330, rot=1.2))
    e.append(gores("coretan-kotak-1", 672, 250, 536, 350, jaga=False))
    e.append(teks(712, 286, 420, "SERAH TERIMA", size=14, warna=HIJAU, bold=True))
    serah = ["Akun Google masjid", "Akun GitHub halaman", "QR dan panduan bendahara"]
    for i, t in enumerate(serah):
        y = 334 + i * 80
        e.append(teks(712, y, 440, t, size=20))
        e.append(garis(712, y + 54, 430))
    e.append(tangan(80, 628, 900, "yang diserahkan akun, bukan cuma file", size=24, rot=-0.6))
    return e, CATATAN["risiko"], True


def slide_tutup():
    e = [
        {"t": "latar", "warna": HIJAU_TUA},
        tangan(80, 54, 600, "PENUTUP", size=23, warna="C9B583"),
        teks(80, 120, 800, "Yang dibutuhkan masjid\nbukan server baru,", size=44, font="serif", warna=KERTAS, lh=1.16),
        teks(80, 240, 800, "tapi data yang bisa dilihat jamaah\ntanpa menambah pekerjaan pengurus.", size=26, warna="D9E3D9", lh=1.4),
        tangan(80, 390, 500, "Terima kasih", size=34, warna="C9B583", rot=-1.2),
        kartu(880, 120, 320, 430, rot=-2),
        pita(994, 104, 108, 32, rot=-4),
        qr(950, 168, 180),
        tangan(912, 372, 264, "Scan untuk lihat\nkas masjid", size=26, warna=HIJAU_TUA, align="center"),
        teks(912, 470, 264, "ahhrahmad.github.io/\nkas-amanah", size=13, warna=ABU, align="center", lh=1.4),
    ]
    return e, CATATAN["tutup"], False


def slide_lampiran_a():
    e = [
        tangan(80, 50, 600, "LAMPIRAN A", size=22, warna=KUNINGAN_TUA),
        judul(80, 82, 900, "Skema data", size=38),
        tabel(80, 170, [150, 230, 120, 110],
              ["Tanggal", "Keterangan", "Masuk", "Keluar"],
              [["2026-11-01", "Saldo awal", "1.600.000", ""],
               ["2026-11-07", "Infaq Jumat", "1.250.000", ""],
               ["2026-11-10", "Bayar listrik", "", "450.000"],
               ["2026-11-15", "Honor marbot", "", "600.000"],
               ["2026-12-05", "Infaq Jumat", "1.100.000", ""]],
              size=14, tinggi=38),
        kartu(820, 170, 380, 330, rot=1),
        teks(852, 196, 320, "ATURAN", size=13, warna=HIJAU, bold=True),
        teks(852, 236, 320, "Satu saldo awal, di paling atas.\n\nTanggal yyyy-mm-dd.\n\nSatu baris satu transaksi.\n\nTambah baris di bawah.", size=16, lh=1.5),
        teks(80, 520, 700, "Header harus di baris 1. Nama kolom wajib: Tanggal, Keterangan, Masuk, Keluar.", size=15, warna=ABU),
        teks(80, 552, 700, "Nominal menerima 1250000, 1.250.000, atau Rp 1.250.000.", size=15, warna=ABU),
    ]
    return e, CATATAN["lampiran-a"], True


def slide_lampiran_b():
    e = [
        tangan(80, 50, 600, "LAMPIRAN B", size=22, warna=KUNINGAN_TUA),
        judul(80, 82, 900, "Kalau data bermasalah", size=38),
        tabel(80, 170, [320, 620],
              ["Kondisi", "Yang terjadi"],
              [["Salah satu header hilang", "Halaman menolak menampilkan angka, muncul tombol Coba lagi"],
               ["Baris tanpa nominal atau tanggal", "Baris dilewati, jumlahnya disebutkan di halaman"],
               ["Internet mati atau tautan dicabut", "Saldo ditandai — dan muncul tombol Coba lagi"],
               ["Nominal ditulis Rp 1.250.000", "Tetap terbaca 1250000"],
               ["Kolom tambahan di kanan", "Diabaikan, halaman tidak berubah"]],
              size=14, tinggi=62, angka_kanan=False),
        tangan(80, 560, 900, "halaman tidak pernah menghitung diam-diam", size=24, rot=-0.6),
    ]
    return e, CATATAN["lampiran-b"], True


def slide_lampiran_c():
    e = [
        tangan(80, 50, 600, "LAMPIRAN C", size=22, warna=KUNINGAN_TUA),
        judul(80, 82, 900, "Kenapa tanpa backend", size=38),
        teks(80, 176, 640, "Sekitar 200 baris per tahun.", size=26, bold=True),
        teks(80, 220, 660, "Kalau membuat backend sendiri, yang harus ada: server, login, basis data, "
                           "backup, dan orang yang menjaga kalau mati.", size=18, warna=ABU, lh=1.45),
        teks(80, 310, 660, "Untuk kas masjid, itu semua beban tanpa manfaat. Yang dipakai: layanan Google "
                           "untuk baca data dan GitHub Pages untuk hosting. Biayanya nol.", size=18, warna=ABU, lh=1.45),
        kartu(800, 176, 400, 330, rot=1.2),
        teks(832, 202, 340, "SERAH TERIMA", size=13, warna=HIJAU, bold=True),
        teks(832, 244, 340, "1. Publikasikan sheet\n\n2. Transfer kepemilikan sheet\n\n3. Cek tautan baca lama\n\n4. Serahkan akun GitHub dan panduan", size=16, lh=1.5),
        tangan(80, 548, 900, "tanpa server, tanpa langganan, tanpa jadwal pembaruan", size=24, rot=-0.5),
    ]
    return e, CATATAN["lampiran-c"], True


SLIDES = [slide_judul, slide_masalah, slide_ide, slide_bukan, slide_cara, slide_demo,
          slide_alur, slide_data, slide_kendali, slide_biaya, slide_risiko, slide_tutup,
          slide_lampiran_a, slide_lampiran_b, slide_lampiran_c]


# ---------------------------------------------------------------- renderer HTML

CSS = """
@font-face{font-family:'Young Serif';src:url(fonts/YoungSerif-Regular.ttf) format('truetype');font-weight:400;font-display:swap}
@font-face{font-family:'Plus Jakarta Sans';src:url(fonts/PlusJakartaSans-Regular.ttf) format('truetype');font-weight:400;font-display:swap}
@font-face{font-family:'Plus Jakarta Sans';src:url(fonts/PlusJakartaSans-SemiBold.ttf) format('truetype');font-weight:600;font-display:swap}
@font-face{font-family:'Plus Jakarta Sans';src:url(fonts/PlusJakartaSans-ExtraBold.ttf) format('truetype');font-weight:800;font-display:swap}
@font-face{font-family:'Caveat';src:url(fonts/Caveat-Regular.ttf) format('truetype');font-weight:400;font-display:swap}
@font-face{font-family:'Caveat';src:url(fonts/Caveat-Bold.ttf) format('truetype');font-weight:700;font-display:swap}
:root{--serambi:#F1F4EE;--tinta:#11261D;--abu:#5D6F66;--hijau:#0D6B4B;--hijau-tua:#0B3A2B;
--kuningan:#B58A3C;--kuningan-tua:#8A6526;--bata:#B0412E;--garis:#D8E0D5}
*{box-sizing:border-box}
html,body{margin:0;height:100%;overflow:hidden;background:#08120E;font-family:'Plus Jakarta Sans',system-ui,sans-serif;color:var(--tinta)}
#bingkai{position:fixed;inset:0;display:flex;align-items:center;justify-content:center}
#panggung{position:relative;width:1280px;height:720px;flex:0 0 auto;transform-origin:center center;
box-shadow:0 30px 80px rgba(0,0,0,.45);background:var(--serambi)}
.slide{position:absolute;inset:0;overflow:hidden;background:#F1F4EE url(aset/kertas.jpg) center/cover;
opacity:0;transform:translateY(10px) scale(.997);transition:opacity .3s ease,transform .3s ease;
pointer-events:none}
.slide.aktif{opacity:1;transform:none;pointer-events:auto}
.slide.terang{background:#0B3A2B}
.el{position:absolute}
.kicker{font-family:'Caveat',cursive;letter-spacing:.02em}
.tangan{font-family:'Caveat',cursive}
.serif{font-family:'Young Serif',Georgia,serif}
.sans{font-family:'Plus Jakarta Sans',system-ui,sans-serif}
.judul{text-wrap:balance}
.kartu,.sticky{border-radius:3px}
.kartu{box-shadow:0 12px 22px rgba(17,38,29,.10), 0 2px 5px rgba(17,38,29,.06)}
.sticky{box-shadow:0 10px 18px rgba(17,38,29,.13), 0 2px 4px rgba(17,38,29,.08)}
.gambar img{width:100%;height:100%;display:block}
.gores svg{width:100%;height:100%;display:block;overflow:visible}
.gores path{stroke-dasharray:1;stroke-dashoffset:1}
.slide.aktif .gores path{animation:tarik .75s ease forwards}
.slide.aktif .gores path:nth-child(2){animation-delay:.1s}
@keyframes tarik{to{stroke-dashoffset:0}}
.masuk{opacity:0;transform:translateY(10px)}
.slide.aktif .masuk{animation:naik .5s cubic-bezier(.2,.7,.3,1) forwards}
@keyframes naik{to{opacity:1;transform:none}}
#bar{position:fixed;left:0;bottom:0;height:4px;background:var(--hijau);width:0;transition:width .3s ease;z-index:20}
#catatan{position:fixed;left:0;right:0;bottom:0;max-height:42vh;overflow:auto;background:#0B3A2B;color:#E8F0E9;
padding:18px 26px;font-size:15px;line-height:1.5;z-index:30;display:none;border-top:1px solid #1E5945}
#catatan.tampil{display:block}
#catatan b{color:#C9B583;font-weight:600;letter-spacing:.06em;font-size:11px;display:block;margin-bottom:6px}
@media print{
  @page{size:13.333in 7.5in;margin:0}
  html,body{overflow:visible;background:#fff;height:auto}
  #bingkai{position:static;display:block}
  #panggung{transform:none!important;box-shadow:none;width:1280px;height:auto}
  .slide{position:relative;display:block!important;opacity:1!important;transform:none!important;
  width:1280px;height:720px;page-break-after:always;break-after:page}
  #bar,#catatan{display:none!important}
}
"""

JS = """
const panggung=document.getElementById('panggung');
const slides=[...document.querySelectorAll('.slide')];
const bar=document.getElementById('bar');
const catatan=document.getElementById('catatan');
let i=0;
function ukur(){const s=Math.min(innerWidth/1280,innerHeight/720);panggung.style.transform=`scale(${s})`;}
function tampil(n,tanpaHash){
  i=Math.max(0,Math.min(slides.length-1,n));
  slides.forEach((s,k)=>s.classList.toggle('aktif',k===i));
  bar.style.width=((i+1)/slides.length*100)+'%';
  catatan.innerHTML='<b>CATATAN PEMBICARA</b>'+slides[i].dataset.catatan;
  if(!tanpaHash)history.replaceState(null,'','#'+(i+1));
  slides[i].querySelectorAll('.gores path').forEach(p=>{p.style.animation='none';void p.offsetWidth;p.style.animation='';});
}
addEventListener('keydown',e=>{
  if(e.key==='ArrowRight'||e.key===' '||e.key==='PageDown'){e.preventDefault();tampil(i+1);}
  else if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();tampil(i-1);}
  else if(e.key==='Home'){tampil(0);}
  else if(e.key==='End'){tampil(slides.length-1);}
  else if(e.key==='n'||e.key==='N'){catatan.classList.toggle('tampil');}
  else if(e.key==='f'||e.key==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();}
});
addEventListener('click',e=>{if(e.target.closest('a'))return;tampil(i+(e.clientX>innerWidth/2?1:-1));});
addEventListener('resize',ukur);
ukur();
const awal=parseInt(location.hash.slice(1),10);
tampil(Number.isFinite(awal)?awal-1:0,true);
"""


def html_el(e):
    t = e["t"]
    if t == "latar":
        return f'<div class="el" style="inset:0;background:#{e["warna"]}"></div>'
    s = f'left:{e["x"]}px;top:{e["y"]}px;'
    if t == "teks":
        rot = f'transform:rotate({e["rot"]}deg);' if e["rot"] else ""
        cls = {"serif": "serif judul", "tangan": "tangan", "sans": "sans"}[e["font"]]
        bold = "font-weight:700;" if e["bold"] else ""
        isi = html.escape(e["isi"]).replace("\n", "<br>")
        return (f'<div class="el {cls}" style="{s}width:{e["w"]}px;font-size:{e["size"]}px;'
                f'color:#{e["warna"]};line-height:{e["lh"]};text-align:{e["align"]};{bold}{rot}">{isi}</div>')
    if t == "kartu":
        rot = f'transform:rotate({e["rot"]}deg);' if e["rot"] else ""
        garis = f'border:1px solid #{e["garis"]};' if e["garis"] else ""
        return (f'<div class="el kartu" style="{s}width:{e["w"]}px;height:{e["h"]}px;'
                f'background:#{e["fill"]};{garis}{rot}"></div>')
    if t == "sticky":
        isi = html.escape(e["isi"]).replace("\n", "<br>")
        return (f'<div class="el sticky" style="{s}width:{e["w"]}px;height:{e["h"]}px;'
                f'background:#{e["warna"]};transform:rotate({e["rot"]}deg);padding:26px 26px 20px">'
                f'<div class="tangan" style="font-size:{e["size"] + 16}px;color:#B58A3C">{e["angka"]}</div>'
                f'<div class="sans" style="font-size:{e["size"]}px;line-height:1.4;margin-top:8px;color:#{e["warna_teks"]}">{isi}</div></div>')
    if t == "pita":
        return (f'<div class="el" style="{s}width:{e["w"]}px;height:{e["h"]}px;background:#{PITA};'
                f'opacity:.85;transform:rotate({e["rot"]}deg);box-shadow:0 1px 2px rgba(17,38,29,.08)"></div>')
    if t == "garis":
        return f'<div class="el" style="{s}width:{e["w"]}px;height:{e["tebal"]}px;background:#{e["warna"]}"></div>'
    if t == "gambar":
        rot = f'transform:rotate({e["rot"]}deg);' if e["rot"] else ""
        src = "../qr/qr-kas.png" if e["aset"] == "qr" else f'aset/{e["aset"]}.png'
        return (f'<div class="el gambar" style="{s}width:{e["w"]}px;height:{e["h"]}px;{rot}">'
                f'<img src="{src}" alt=""></div>')
    if t == "gores":
        svg = (ASET / f'{e["aset"]}.svg').read_text()
        svg = svg.replace("<path ", '<path pathLength="1" ')
        rot = f'transform:rotate({e["rot"]}deg){" scaleX(-1)" if e["flip"] else ""};' if (e["rot"] or e["flip"]) else ""
        par = "none" if not e["jaga"] else "xMidYMid meet"
        svg = svg.replace("<svg ", f'<svg preserveAspectRatio="{par}" ')
        return (f'<div class="el gores" style="{s}width:{e["w"]}px;height:{e["h"]}px;{rot}">{svg}</div>')
    if t == "latar":
        return f'<div class="el" style="inset:0;background:#{e["warna"]}"></div>'
    if t == "tabel":
        kol = e["kolom"]
        out = [f'<div class="el" style="{s}width:{sum(kol)}px">']
        warna_h = "212B25"
        out.append(f'<div style="display:flex;background:#{e["header_fill"]};color:#fff;height:{e["tinggi"]}px;align-items:center">')
        for j, h in enumerate(e["header"]):
            al = "right" if (e["angka_kanan"] and j >= len(kol) - 2) else "left"
            out.append(f'<div class="sans" style="width:{kol[j]}px;padding:0 12px;font-size:{e["size"] - 2}px;'
                       f'font-weight:600;text-align:{al}">{html.escape(h)}</div>')
        out.append("</div>")
        for r, row in enumerate(e["baris"]):
            bg = "transparent" if r % 2 == 0 else "rgba(17,38,29,.03)"
            out.append(f'<div style="display:flex;height:{e["tinggi"]}px;align-items:center;'
                       f'border-bottom:1px solid #D8E0D5;background:{bg}">')
            for j, sel in enumerate(row):
                al = "right" if (e["angka_kanan"] and j >= len(kol) - 2) else "left"
                isi = html.escape(str(sel))
                out.append(f'<div class="sans" style="width:{kol[j]}px;padding:0 12px;font-size:{e["size"]}px;'
                           f'text-align:{al}">{isi}</div>')
            out.append("</div>")
        out.append("</div>")
        return "".join(out)
    return ""


def render_html(frames):
    bagian = []
    for idx, (elems, catatan) in enumerate(frames):
        potong = [html_el(e) for e in elems]
        gelap = any(e["t"] == "latar" for e in elems)
        kaki = "" if gelap else (
            f'<div class="el" style="left:80px;top:676px;font-size:11px;letter-spacing:.12em;'
            f'color:#9AAFA2;text-transform:uppercase">Kas Masjid · KKN 2026</div>'
            f'<div class="el" style="right:80px;top:672px;font-size:12px;color:#9AAFA2">'
            f'{idx + 1:02d}</div>'
        )
        bagian.append(
            f'<section class="slide" data-catatan="{html.escape(catatan)}">'
            + "".join(potong) + kaki + "</section>"
        )
    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kas Masjid — deck</title>
<style>{CSS}</style></head>
<body>
<div id="bingkai"><div id="panggung">{''.join(bagian)}</div></div>
<div id="bar"></div>
<div id="catatan"></div>
<script>{JS}</script>
</body></html>"""


# ---------------------------------------------------------------- renderer PPTX

def _set_alpha(shape, persen):
    from lxml import etree
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    for clr in shape._element.spPr.iter(f"{ns}srgbClr"):
        a = etree.SubElement(clr, f"{ns}alpha")
        a.set("val", str(int(persen * 1000)))
        break


def p_tambah_teks(slide, x, y, w, h, isi, size, warna, font="sans", bold=False,
                  align="left", lh=1.3, rot=0):
    box = slide.shapes.add_textbox(emu(x), emu(y), emu(w), emu(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.clear()
    nama = {"sans": "Plus Jakarta Sans", "serif": "Young Serif", "tangan": "Caveat"}[font]
    for i, baris in enumerate(isi.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        p.line_spacing = lh
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = baris
        r.font.name = nama
        r.font.size = Pt(size * 0.75)
        r.font.bold = bold
        r.font.color.rgb = rgb(warna)
    if rot:
        box.rotation = rot
    return box


def tinggi_teks(isi, size, w, font, lh):
    faktor = {"sans": 0.54, "serif": 0.50, "tangan": 0.44}[font]
    cpl = max(6, int(w / (size * faktor)))
    baris = sum(max(1, math.ceil(len(b) / cpl)) for b in isi.split("\n"))
    return max(size * 1.5, baris * size * lh + size * 0.4)


def p_kotak(slide, x, y, w, h, fill, radius=0.04, rot=0, garis=None, garis_tebal=1.2):
    bentuk = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, emu(x), emu(y), emu(w), emu(h))
    try:
        bentuk.adjustments[0] = radius
    except Exception:
        pass
    bentuk.fill.solid()
    bentuk.fill.fore_color.rgb = rgb(fill)
    if garis:
        bentuk.line.color.rgb = rgb(garis)
        bentuk.line.width = Pt(garis_tebal)
    else:
        bentuk.line.fill.background()
    bentuk.shadow.inherit = False
    if rot:
        bentuk.rotation = rot
    return bentuk


def p_gambar(slide, path, x, y, w, h=None, rot=0):
    h = h or w
    pic = slide.shapes.add_picture(str(path), emu(x), emu(y), width=emu(w), height=emu(h))
    if rot:
        pic.rotation = rot
    return pic


def latar(slide, warna):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(warna)


def render_pptx(frames, tujuan):
    prs = Presentation()
    prs.slide_width = emu(W)
    prs.slide_height = emu(H)
    kosong = prs.slide_layouts[6]

    for idx, (elems, catatan) in enumerate(frames):
        slide = prs.slides.add_slide(kosong)
        gelap = any(e["t"] == "latar" for e in elems)
        latar(slide, HIJAU_TUA if gelap else SERAMBI)

        if not gelap:
            pic = slide.shapes.add_picture(str(ASET / "kertas.jpg"), 0, 0, width=emu(W), height=emu(H))
            sp = pic._element
            sp.getparent().remove(sp)
            slide.shapes._spTree.insert(2, sp)

        for e in elems:
            t = e["t"]
            if t == "latar":
                continue
            if t == "teks":
                tinggi = tinggi_teks(e["isi"], e["size"], e["w"], e["font"], e["lh"])
                p_tambah_teks(slide, e["x"], e["y"], e["w"], tinggi, e["isi"], e["size"],
                              e["warna"], e["font"], e["bold"], e["align"], e["lh"], e["rot"])
            elif t == "kartu":
                p_kotak(slide, e["x"], e["y"], e["w"], e["h"], e["fill"], rot=e["rot"],
                        garis=e["garis"])
            elif t == "sticky":
                bayang = p_kotak(slide, e["x"] + 3, e["y"] + 4, e["w"], e["h"], "DDE3D9",
                                 rot=e["rot"])
                _set_alpha(bayang, 55)
                p_kotak(slide, e["x"], e["y"], e["w"], e["h"], e["warna"], rot=e["rot"])
                p_tambah_teks(slide, e["x"] + 24, e["y"] + 18, e["w"] - 48, 44, e["angka"], 34,
                              KUNINGAN, "tangan", lh=1.0)
                p_tambah_teks(slide, e["x"] + 24, e["y"] + 66, e["w"] - 48, e["h"] - 80,
                              e["isi"], e["size"], e["warna_teks"], "sans", lh=1.35)
            elif t == "pita":
                p = p_kotak(slide, e["x"], e["y"], e["w"], e["h"], PITA, rot=e["rot"])
                _set_alpha(p, 85)
            elif t == "garis":
                p = p_kotak(slide, e["x"], e["y"], e["w"], max(1, e["tebal"]), e["warna"], radius=0)
            elif t == "gambar":
                path = ROOT.parent / "qr" / "qr-kas.png" if e["aset"] == "qr" else PNG / f'{e["aset"]}.png'
                p_gambar(slide, path, e["x"], e["y"], e["w"], e["h"], e["rot"])
            elif t == "gores":
                pic = p_gambar(slide, PNG / f'{e["aset"]}.png', e["x"], e["y"], e["w"], e["h"], e["rot"])
                if e["flip"]:
                    pic._element.spPr.xfrm.set("flipH", "1")
            elif t == "tabel":
                x, y = e["x"], e["y"]
                total = sum(e["kolom"])
                p_kotak(slide, x, y, total, e["tinggi"], e["header_fill"], radius=0)
                for j, h in enumerate(e["header"]):
                    al = "right" if (e["angka_kanan"] and j >= len(e["kolom"]) - 2) else "left"
                    p_tambah_teks(slide, x + sum(e["kolom"][:j]) + 12, y + 12,
                                  e["kolom"][j] - 24, e["tinggi"] - 16, h, e["size"] - 2,
                                  KERTAS, "sans", True, al)
                for r, baris in enumerate(e["baris"]):
                    ry = y + e["tinggi"] + r * e["tinggi"]
                    for j, sel in enumerate(baris):
                        al = "right" if (e["angka_kanan"] and j >= len(e["kolom"]) - 2) else "left"
                        p_tambah_teks(slide, x + sum(e["kolom"][:j]) + 12, ry + 12,
                                      e["kolom"][j] - 24, e["tinggi"] - 16, str(sel), e["size"],
                                      TINTA, "sans", False, al)
                    p = p_kotak(slide, x, ry + e["tinggi"], total, 1, "D8E0D5", radius=0)
                p = p_kotak(slide, x, y + e["tinggi"], total, 1, "D8E0D5", radius=0)

        # footer
        if not gelap:
            p_tambah_teks(slide, 80, 676, 400, 20, "KAS MASJID · KKN 2026", 10, "9AAFA2", "sans")
            p_tambah_teks(slide, 1120, 672, 80, 22, f"{idx + 1:02d}", 11, "9AAFA2", "sans", align="right")

        slide.notes_slide.notes_text_frame.text = catatan

    prs.save(str(tujuan))


# ---------------------------------------------------------------- utama

def main():
    tulis_aset()
    frames = [f()[:2] for f in SLIDES]
    html_path = ROOT / "kas-masjid.html"
    pptx_path = ROOT / "kas-masjid.pptx"
    html_path.write_text(render_html(frames))
    render_pptx(frames, pptx_path)

    print(f"HTML : {html_path} ({html_path.stat().st_size // 1024} KB)")
    print(f"PPTX : {pptx_path} ({pptx_path.stat().st_size // 1024} KB)")
    print(f"Slide: {len(frames)}")


if __name__ == "__main__":
    main()
