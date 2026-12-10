# Prediksi G_Ic propagation, DCB Mode I interlaminar

MT5022 Informatika Material dan Data Besar, Kelompok 4.

## Hasil singkat

Model hampir tidak lebih baik daripada menebak nilai median.

| MAE pada jurnal yang tidak dilatih (J/m²) | Model terbaik | Tebakan median |
|---|---|---|
| Rata-rata 20 ulangan | 842 | 892 |
| Pemilihan model ikut diuji (bersarang) | 928 | 918 |
| Tanpa sumber ekstrem S32 | 598 | 633 |
| Hanya baris terverifikasi (34 baris, 5 jurnal) | 559 | 421 |

Model terbaik: Gradient Boosting, fitur inti + tambahan, target log.
Per fold (5 fold): MAE 856 ± 874 (median 921 ± 810), RMSE 1251 ± 1433 (median 1273 ± 1385).

## Data

- 201 baris mentah, 41 di antaranya bertanda terverifikasi di spreadsheet.
- Dibuang: 3 ganda, 4 satuan tidak pasti, 23 tanpa G_Ic propagation.
- Dipakai 171 baris dari 36 sumber: **34 terverifikasi, 137 belum**.
- Pengecekan jurnal saat pembersihan (T4-028 s.d. T4-032, T4-034, sumber S32) dilakukan asisten AI lewat ringkasan salinan web, bukan pembacaan manual PDF. Cek sendiri sebelum presentasi.
- Spreadsheet asli tidak diubah.

## Isi folder

| Lokasi | Isi |
|---|---|
| `Presentasi_Kel4_GIc_DCB.pptx` | Slide presentasi (7 slide, ada catatan pembicara) |
| `TANYA_JAWAB.md` | Pertanyaan yang mungkin muncul dan jawabannya |
| `tubes_gic_dcb.ipynb` | Notebook yang sudah dijalankan |
| `gic_model.py` | Daftar fitur dan pipeline, dipakai notebook dan demo |
| `app.py`, `run.bat` | Demo Streamlit |
| `data/` | Data mentah, data bersih, pengelompokan definisi propagation |
| `outputs/` | Grafik, tabel metrik, log pembersihan, daftar sumber |

## Menjalankan

Demo: klik dua kali `run.bat`. Perlu Python 3.11 atau lebih baru dan internet pada pemakaian pertama.
`run.bat` belum diuji di Windows; coba sekali sebelum hari presentasi.

Notebook:

```
pip install -r requirements.txt jupyter
jupyter notebook tubes_gic_dcb.ipynb
```
