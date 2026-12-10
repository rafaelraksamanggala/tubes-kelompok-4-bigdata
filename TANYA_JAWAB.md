# Pertanyaan yang mungkin ditanya dosen

## Penjelasan 30 detik

Kami mencoba menebak G_Ic propagation hanya dari informasi sebelum uji. Diuji pada jurnal yang belum pernah dilihat model, rata-rata melesetnya sekitar 840 J/m², hampir sama dengan menebak nilai tengah data. Jadi dengan data yang ada, modelnya belum bisa dipakai.

## Data

**Apakah semua 200 data dipakai untuk training?**
Tidak. Dari 201 baris, 171 dipakai. Saat evaluasi, data dibagi 5 kelompok jurnal dan bergantian jadi data uji. Model di demo dilatih pada seluruh 171 baris.

**Apakah datanya sudah valid semua?**
Belum. 34 baris terverifikasi, 137 belum.

**Kenapa ada baris yang dibuang?**
3 tercatat ganda, 4 satuannya tidak bisa dipastikan (jurnal mencetak J/mm², dan nilai propagation hanya ada di gambar), 23 tidak punya G_Ic propagation.

**Kenapa nilai ekstrem S32 tidak dibuang?**
Nilainya cocok dengan gambar di salinan jurnal (dicek asisten AI, cek ulang sendiri), jadi tidak ada alasan menyebutnya salah. Kami tandai dan uji juga tanpa S32: MAE model 598 vs median 633. Kesimpulannya tidak berubah banyak: selisihnya tetap kecil.

**Apa beda G_Ic initiation dan propagation?**
Initiation adalah nilai saat retak mulai tumbuh. Propagation adalah nilai saat retak terus merambat, misalnya daerah datar pada R-curve. Pada laminat UD, propagation sering lebih tinggi karena fiber bridging.

**Apakah semua jurnal mendefinisikan propagation dengan cara sama?**
Tidak. Kami kelompokkan jadi 4: rata-rata rentang rambat (61 baris), tidak jelas (57), plateau R-curve (31), titik atau beban maksimum (22). Ini salah satu keterbatasan utama.

## Metode

**Kenapa tidak split acak 80/20?**
Baris dari satu jurnal sangat mirip. Kalau diacak per baris, MAE tampak 438 J/m². Dibagi per jurnal jadi 853. Angka 438 menipu karena model sudah melihat "saudara" data ujinya.

**Kenapa dikelompokkan per DOI, bukan source_id?**
Satu jurnal bisa tercatat dua kali dengan source_id berbeda (kasus S06 dan S24). DOI mencegahnya masuk ke latih dan uji sekaligus.

**Bagaimana menangani nilai kosong (misalnya Vf)?**
Diisi median data latih, ditambah kolom penanda "nilai ini kosong". Semua langkah ada di dalam pipeline, jadi data uji tidak ikut memengaruhi.

**Kenapa G_Ic initiation tidak dijadikan input?**
Nilainya baru ada setelah uji. Kalau dipakai, model tidak bisa dipakai sebelum spesimen diuji.

**Kenapa target di-log?**
Nilainya miring: median 919, maksimum 11.789. Log mengurangi dominasi nilai besar saat melatih. Galat tetap dilaporkan dalam J/m².

**Apa itu baseline median dan kenapa penting?**
Tebakan tanpa melihat input apa pun: selalu jawab nilai tengah data latih. Model baru berguna kalau jelas lebih baik daripada ini.

**Kenapa tidak tuning hyperparameter?**
Datanya kecil (36 sumber). Tuning terhadap data uji akan membuat hasil tampak lebih bagus daripada kenyataan.

**Apa itu evaluasi bersarang?**
Kami membandingkan banyak konfigurasi. Memilih yang terbaik lalu melaporkan angkanya itu optimistis. Di evaluasi bersarang, pemilihan hanya memakai data latih. Hasilnya 928 vs median 918.

## Hasil

**Kenapa ada angka 842, 853, dan 856 untuk model yang sama?**
842 adalah rata-rata 20 kali pembagian jurnal yang diacak ulang (angka utama). 856 adalah rata-rata 5 fold dari satu pembagian tetap, dipakai untuk melaporkan sebaran antar fold. 853 adalah rata-rata galat seluruh baris pada pembagian tetap itu, dipakai untuk dibandingkan dengan split acak per baris (438).

**Fitur apa yang paling berpengaruh?**
Urutan teratas jenis matriks, suhu curing, tebal 2h. Tetapi sebaran antar fold melewati nol, jadi kami tidak mengklaim fitur mana pun penting.

**Apakah Vf dan curing membantu?**
Pengaruhnya kecil dan tidak konsisten. Pada Gradient Boosting target log MAE turun dari 874 ke 842, pada target asli naik dari 913 ke 935.

**Kenapa R² negatif?**
Artinya prediksi pada jurnal baru lebih buruk daripada sekadar memakai rata-rata seluruh data. Perbedaan antar jurnal tidak tertangkap oleh fitur yang kami punya.

**Kenapa modelnya tidak bagus?**
Ini dugaan, belum kami buktikan: definisi propagation berbeda antar jurnal, banyak kolom kosong (Vf 61%, tebal 2h 47%), jumlah jurnal sedikit, dan sebagian data belum diverifikasi. Ada juga faktor yang tidak kami catat, misalnya sizing serat dan kualitas fabrikasi.

**Kenapa pada data terverifikasi saja model malah kalah?**
Hanya 34 baris dari 5 jurnal, dan satu jurnal menyumbang 16 baris. Terlalu sedikit untuk disimpulkan.

**Kalau begitu, apa gunanya tugas ini?**
Kami punya alur lengkap yang jujur (kumpul, bersihkan, evaluasi, demo) dan tahu apa yang harus diperbaiki: verifikasi data, seragamkan definisi propagation, tambah jurnal.

**Apa saja yang dikerjakan dengan bantuan AI?**
Jawab sesuai kenyataan kelompok. Pembersihan, kode, pengecekan beberapa jurnal, dan slide di folder ini dibuat dengan bantuan asisten AI.
