# Cek kualitas demo, 10 Des 2026

Tampilan demo: wizard buatan Yondi (4 langkah: Bahan, Proses dan uji, Spesimen dan curing, Hasil), memakai data 200 baris yang sama dengan notebook.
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
- Kedua grafik digambar ulang: skala linear, judul sumbu X dan Y, satu keterangan per grafik. Grafik 1 histogram 200 data, grafik 2 rentang hasil per jurnal untuk data serupa
- Diuji lagi setelah grafik diubah: 45 pilihan dropdown, desktop 1280 px, HP 390 px, dan kombinasi tanpa data serupa. Total hasil uji di semua batang histogram = 200
- Belum bisa lewat keyboard: tooltip grafik (hanya muncul saat disorot mouse)

## Isian spesimen dan curing
- Enam isian opsional: Vf, suhu curing, waktu curing, tebal 2h, lebar b, panjang retak awal a0
- Semua kosong: model utama (rata-rata meleset 395 J/m²). Ada yang diisi: model lengkap "inti+tambahan" (424 J/m²), dan aplikasi memberi tahu
- Perkiraan bisa berubah cukup besar karena banyak nilai ini kosong di data (Vf 73%, tebal 2h 46%, a0 46%)
- Perbaikan: isian angka yang sudah diisi sekarang bisa dikosongkan lagi
- Diuji: tiap isian, semua diisi, dikosongkan lagi, "Kembali", "Mulai ulang", 45 pilihan dropdown, desktop 1280 px, HP 390 px

## Isian kosong dan warna baru
- Semua dropdown mulai kosong. Angka prediksi hanya muncul di halaman hasil, "Perkiraan saat ini" dihapus
- "Lanjut" terkunci sampai pilihan di langkah itu terisi, "Mulai ulang" mengosongkan semuanya
- Warna: petrol dan teal, jingga hanya untuk perkiraan. Teks yang dicek lolos kontras WCAG AA
- Diuji: alur dari kosong sampai hasil, 45 pilihan dropdown, desktop 1280 px, HP 390 px, memilih 4 dropdown langkah 1 dengan keyboard

