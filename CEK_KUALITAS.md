# Cek kualitas demo dan slide (antislop Delivery Gate), 10 Des 2026

Versi 200 baris, diuji di Linux dengan Streamlit 1.68. **Belum diuji di Windows, termasuk `run.bat`.**

Diulang untuk versi ini: 45 pilihan di 8 dropdown tanpa exception (AppTest), tampilan desktop 1280 px dan HP 390 px tanpa geser horizontal dan tanpa error konsol (Chrome otomatis), label sumbu grafik, validasi file slide, dan 8 slide dilihat.
Tidak diulang sejak versi 171 baris: kontras, keyboard, tinggi kontrol, isian angka, tombol bantuan, file hilang atau rusak. Status di tabel untuk butir itu berasal dari versi lama; tata letaknya tidak diubah.

## Hard Gate

| Aturan | Status | Bukti |
|---|---|---|
| R-02 tanpa em dash | PASS | Pencarian pada app, README, tanya-jawab, notebook, skrip slide, dan CSV: 0 |
| R-03 layar HP | PASS | Geser horizontal 0 px; dropdown, isian angka, tombol bantuan setinggi 44 px |
| R-17, R-18, R-36, R-38 data dan klaim | PASS | Angka dicocokkan dengan `outputs/`; tidak ada testimoni atau klaim karangan |
| R-23 aset | PASS | Tanpa logo atau foto; hanya skema spesimen DCB |
| R-24, R-28 navigasi dan FAQ | Tidak berlaku | Demo satu halaman tanpa navbar dan FAQ |
| R-25 kontras | PASS | Teks terendah yang diukur 4,57 (kotak peringatan); keterangan grafik 5,85 |
| R-26, R-35 klik semua | PASS | 45 pilihan di 8 dropdown, 6 isian angka, 6 tombol bantuan; 0 exception, 0 error konsol |
| R-27 keadaan | PASS | File hilang dan data rusak memunculkan pesan jelas; kombinasi tanpa data memunculkan peringatan. Indikator loading ada di kode, tidak diamati |
| R-32 keyboard | PASS | Tab menjangkau kontrol, panah dan Enter mengganti pilihan, Escape menutup, fokus berbingkai jingga |
| R-33 tanpa patch | PASS | Semua gaya ada di `app.py` |
| R-34 tema | Tidak berlaku | Hanya tema terang |
| R-37 arah desain | PASS | Lembar uji lab DCB, ENERGY 2 / RHYTHM 2 / MOTION 1 |
| R-39 semantik | PASS | `lang="id"`, satu h1, gambar ber-alt, label tampak, kursor pointer pada dropdown |
| R-40 performa | PASS | Gambar punya ukuran, tanpa skrip pihak ketiga. Kecepatan tidak diukur |

## Purpose, liveliness, craftsmanship

| Butir | Status | Bukti |
|---|---|---|
| Gradien, glow, badge, ikon hiasan, animasi | PASS | Tidak dipakai |
| Warna | PASS | Tinta gelap dan abu, satu aksen jingga untuk perkiraan dan beban P |
| Fokus utama | PASS | Demo: angka perkiraan. Slide: satu pesan per judul |
| Motif identitas | PASS | Spesimen DCB; di slide, retaknya maju sebagai penanda halaman |
| Slide | PASS | 8 slide lolos validasi file dan dilihat. Dirender dengan LibreOffice, cek sekali di PowerPoint |
