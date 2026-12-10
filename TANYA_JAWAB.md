# Pertanyaan yang mungkin ditanya dosen

## Penjelasan 30 detik

Kami mencoba menebak G_Ic propagation hanya dari informasi sebelum uji. Pada 200 baris dan diuji pada jurnal yang belum pernah dilihat model, rata-rata melesetnya sekitar 395 J/m², sedangkan menebak nilai tengah meleset 485 J/m². Jadi ada sedikit manfaat, tetapi belum bisa diandalkan, dan manfaat itu hilang kalau semua 349 baris layak dipakai.

## Data

**Apakah 200 data itu dipakai semua untuk training?**
Ya, dengan cara bergantian. Data dibagi 5 kelompok jurnal; tiap putaran 4 kelompok untuk latih dan 1 untuk uji. Model di demo dilatih pada seluruh 200 baris.

**Apakah 200 datanya sudah valid semua?**
Belum. 34 baris terverifikasi, 166 belum. 86 baris diekstrak dengan AI.

**Dari mana 200 baris itu?**
Dari 500 baris mentah. Dibuang 3 ganda, 4 satuan tidak pasti, 144 tanpa G_Ic propagation. Dari 349 yang layak, diambil 200 menurut urutan mutu: terverifikasi dulu, lalu yang definisi propagation-nya jelas, bergiliran antar jurnal.

**Apakah datanya tidak dipilih-pilih supaya hasilnya bagus?**
Aturan pemilihan tidak melihat nilai G_Ic maupun hasil model. Tetapi pemilihan itu tetap memengaruhi hasil: pada semua 349 baris, MAE model 749 dan median 747. Karena itu kedua angka kami tampilkan.

**Kenapa hasilnya beda jauh antara 200 dan 349 baris?**
Baris yang tidak dipilih kebanyakan tidak jelas cara pengambilan propagation-nya, dan memuat nilai besar (20 baris di atas 2.854, tertinggi 11.789). Nilai besar mendominasi rata-rata galat. Mana penyebab yang paling besar belum kami pisahkan.

**Apa beda G_Ic initiation dan propagation?**
Initiation adalah nilai saat retak mulai tumbuh. Propagation adalah nilai saat retak terus merambat, misalnya daerah datar pada R-curve. Pada laminat UD, propagation sering lebih tinggi karena fiber bridging.

**Apakah semua jurnal mendefinisikan propagation dengan cara sama?**
Tidak. Di 200 baris: rata-rata rentang rambat (108), plateau R-curve (59), titik atau beban maksimum (29), tidak jelas (4).

## Metode

**Kenapa tidak split acak 80/20?**
Baris dari satu jurnal sangat mirip. Kalau diacak per baris, MAE tampak 243 J/m². Dibagi per jurnal jadi 396. Angka 243 menipu karena model sudah melihat "saudara" data ujinya.

**Kenapa dikelompokkan per DOI, bukan source_id?**
Satu jurnal bisa tercatat dua kali dengan source_id berbeda (kasus S06 dan S24). DOI mencegahnya masuk ke latih dan uji sekaligus.

**Bagaimana menangani nilai kosong (misalnya Vf)?**
Diisi median data latih, ditambah kolom penanda "nilai ini kosong". Semua langkah ada di dalam pipeline, jadi data uji tidak ikut memengaruhi.

**Kenapa G_Ic initiation tidak dijadikan input?**
Nilainya baru ada setelah uji. Kalau dipakai, model tidak bisa dipakai sebelum spesimen diuji.

**Apakah target di-log?**
Dicoba, tetapi pada data ini target asli lebih baik (Random Forest: 395 target asli, 428 target log).

**Apa itu baseline median dan kenapa penting?**
Tebakan tanpa melihat input apa pun: selalu jawab nilai tengah data latih. Model baru berguna kalau jelas lebih baik daripada ini.

**Kenapa tidak tuning hyperparameter?**
Datanya kecil (40 sumber). Tuning terhadap data uji akan membuat hasil tampak lebih bagus daripada kenyataan.

**Apa itu evaluasi bersarang?**
Kami membandingkan banyak konfigurasi. Memilih yang terbaik lalu melaporkan angkanya itu optimistis. Di evaluasi bersarang, pemilihan hanya memakai data latih. Hasilnya 440 vs median 504.

## Hasil

**Kenapa ada angka 395 dan 396 untuk model yang sama?**
395 adalah rata-rata 20 kali pembagian jurnal yang diacak ulang (angka utama). 396 berasal dari satu pembagian tetap, dipakai untuk melaporkan sebaran antar fold dan untuk dibandingkan dengan split acak per baris (243).

**Fitur apa yang paling berpengaruh?**
Jenis matriks paling jelas. Kadar toughener (wt%) dan arsitektur muncul berikutnya, tetapi sebarannya antar fold besar, jadi tidak kami klaim.

**Apakah Vf dan curing membantu?**
Tidak pada data ini. Random Forest 395 dengan fitur inti dan 424 setelah ditambah angka-angka itu. Banyak yang kosong (Vf 73%, tebal 2h 46%).

**R² hanya 0,17, artinya apa?**
Pada jurnal baru, sebagian besar variasi G_Ic antar laminat tidak tertangkap. Prediksi cenderung menumpuk di tengah (90% ada di 400 sampai 1.200 J/m²).

**Kenapa modelnya belum bagus?**
Ini dugaan, belum kami buktikan: definisi propagation berbeda antar jurnal, banyak kolom kosong, tiap jurnal punya faktor yang tidak tercatat (sizing serat, kualitas fabrikasi), dan sebagian besar data belum diverifikasi.

**Kenapa pada data terverifikasi saja model malah kalah?**
Hanya 34 baris dari 5 jurnal, dan satu jurnal menyumbang 16 baris. Terlalu sedikit untuk disimpulkan, tetapi tetap kami laporkan.

**Kenapa angkanya jauh lebih baik daripada versi sebelumnya (842)?**
Datanya berbeda, rentangnya lebih sempit, jadi kedua angka tidak bisa dibandingkan langsung. Bandingkan model dengan median pada data yang sama.

**Kalau begitu, apa gunanya tugas ini?**
Kami punya alur lengkap yang jujur (kumpul, bersihkan, pilih, evaluasi, demo) dan tahu apa yang harus diperbaiki: verifikasi data, seragamkan definisi propagation, tambah jurnal.

**Apa saja yang dikerjakan dengan bantuan AI?**
Jawab sesuai kenyataan kelompok. Ekstraksi 86 baris yang dipakai, pembersihan, kode, pengecekan sebagian sumber, dan slide di folder ini dibuat dengan bantuan asisten AI.
