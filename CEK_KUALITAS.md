# Cek kualitas demo, 10 Des 2026

Tampilan demo: wizard buatan Yondi (3 langkah: Bahan, Proses dan uji, Hasil), memakai model dan data 200 baris yang sama dengan notebook.
Diuji di Linux dengan Streamlit 1.68. **Belum diuji di Windows, termasuk `run.bat`.**

## Sudah diuji
- 45 pilihan di 8 dropdown sampai halaman hasil, tanpa exception (AppTest)
- "Mulai ulang" mengembalikan pilihan awal (AppTest dan browser)
- Isian tetap tersimpan saat "Lanjut" dan "Kembali"
- Peringatan data serupa sedikit dan angka di luar rentang muncul
- Desktop 1280 px dan HP 390 px tanpa geser horizontal, tanpa error konsol
- Popover "Akurasi" terbuka dan angkanya sama dengan `outputs/ringkasan.json`

## Belum diuji
- Keyboard saja, kontras warna, tinggi sasaran sentuh
- File data hilang atau rusak
- Tanpa internet (font IBM Plex diambil dari Google Fonts; kalau gagal seharusnya memakai Segoe UI)

## Perubahan pada tampilan asli
- Perbaikan "Mulai ulang" yang tidak mereset pilihan di langkah 1 dan 2
- "±395" diganti "Rata-rata meleset 395" karena angka itu rata-rata galat, bukan rentang
- Ditambah jumlah baris terverifikasi (34) dan belum (166), serta hasil pada baris terverifikasi saja
- Keterangan arti rentang ½ sampai 2×, dan teks keterangan grafik dibuat lebih jelas
