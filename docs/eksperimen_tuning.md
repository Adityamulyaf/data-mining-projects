# Eksperimen Tuning Parameter Fitur dan Model

Status: **selesai** (3 Desember 2026, sekitar 01:25). Semua notebook yang terdampak sudah dijalankan ulang dan laporan sudah diperbarui. Belum ada yang di-commit.

Ringkasan dalam satu paragraf: sebelumnya parameter TF-IDF (n-gram 2–4, `min_df=2`, `sublinear_tf=True`) dan parameter model (`alpha=0,1`, `C=5`, `C=0,5`) dipilih tanpa dasar tuning. Sekarang semuanya dipilih dengan 5-fold cross-validation per nama unik **di data latih saja**, dengan aturan 1-SE dan batas 70.000 fitur. Hasilnya, n-gram diganti menjadi **2–5**, parameter ketiga model berubah, dan macro-F1 Logistic Regression di data uji naik dari **0,330 → 0,357** (provinsi) dan **0,557 → 0,579** (wilayah).

---

## 1. Latar belakang

Pertanyaan yang ditakutkan muncul saat presentasi:

- "Kenapa n-gram 2–4? Dari tuning atau dari mana?"
- "Kenapa `min_df=2`? Dasarnya apa?"
- "`sublinear_tf=True` itu apa?"

Jawabannya waktu itu: **tidak ada tuning**. Di notebook 02 bagian catatan malah tertulis "tuning yang bisa dicoba: rentang n-gram...". Selain itu, catatan teman (`YANG_KURANG.md`) menunjukkan bahwa perbandingan model hanya memakai satu kali split, tanpa ukuran variasi (poin 1).

Tujuan eksperimen ini: setiap parameter punya dasar, yaitu hasil tuning dan/atau rujukan jurnal.

## 2. Rujukan yang dipakai

Semua rujukan sudah dicek keberadaannya. Isi Treeratpituk & Giles dibaca langsung dari PDF-nya.

| Untuk | Rujukan | Isi yang relevan |
|---|---|---|
| n-gram karakter dengan penanda batas kata (`char_wb`) | P. Treeratpituk & C. L. Giles, "Name-Ethnicity Classification and Ethnicity-Sensitive Name Matching", *AAAI 2012*, hlm. 1141–1147 | Menebak etnis dari nama orang memakai "character bigrams, trigrams, and four-grams", setiap kata diberi penanda batas (`$pedro$`), dan classifier multinomial logistic regression. Ini paling mirip dengan proyek kita. |
| n-gram karakter untuk kategorisasi teks | W. B. Cavnar & J. M. Trenkle, *SDAIR 1994* (sudah ada di laporan) | n-gram karakter tahan terhadap variasi ejaan. |
| `min_df` | Y. Yang & J. O. Pedersen, "A Comparative Study on Feature Selection in Text Categorization", *ICML 1997*, hlm. 412–420 | Membuang term berdasarkan *document frequency* adalah cara paling murah, dan hasilnya sebanding dengan information gain dan chi-square. |
| `sublinear_tf` | C. D. Manning, P. Raghavan & H. Schütze, *Introduction to Information Retrieval*, 2008, Bagian 6.4.1 | Term yang muncul 20 kali tidak 20 kali lebih penting, jadi tf diganti 1 + log(tf). |
| Aturan memilih (1-SE) | T. Hastie, R. Tibshirani & J. Friedman, *The Elements of Statistical Learning*, ed. 2, 2009, Bagian 7.10 | Pilih model paling sederhana yang skornya masih dalam 1 standard error dari skor terbaik. |
| Tidak memilih model dengan data uji | S. Kaufman dkk., "Leakage in Data Mining", *ACM TKDD* 2012 (sudah ada di laporan) | Data uji yang ikut dipakai untuk memilih membuat angka akhir terlalu optimistis. |

## 3. Cara eksperimen

File: `notebooks/02a_tuning.ipynb` (baru). Hasil tersimpan di `reports/tuning_vectorizer.csv`, `reports/tuning_model.csv`, `reports/tuning_pilihan.csv`, dan grafik `reports/figures/02a_tuning_ngram.png`.

1. **Data:** hanya data latih dari split yang sama persis dengan notebook 02 (67.374 baris, 50.215 nama unik). Data uji tidak disentuh sama sekali.
2. **Validasi:** 5-fold `GroupKFold` per nama unik (`shuffle=True`, seed 42), sama seperti notebook 04. Nama yang sama tidak pernah berada di lipatan latih dan lipatan uji sekaligus.
3. **Skor:** macro-F1, dilaporkan sebagai rata-rata ± standar deviasi dari 5 lipatan.
4. **Aturan memilih:**
   - **Batas ukuran: paling banyak 70.000 fitur.** Model dipakai di dasbor daring, dan ukuran koefisien LR ≈ jumlah kelas × jumlah fitur (38 × 70.000 × 8 byte ≈ 21 MB).
   - **Aturan 1-SE:** dari pengaturan yang memenuhi batas, cari skor tertinggi, lalu pilih yang **paling sederhana** di antara yang skornya ≥ (skor tertinggi − 1 SE). "Paling sederhana" berarti fitur paling sedikit, atau regularisasi paling kuat (`alpha` besar untuk NB, `C` kecil untuk LR/SVM).
5. **Bertahap**, karena mencoba semua kombinasi sekaligus terlalu lama (satu pengaturan LR butuh 1,5–5 menit):
   - Tahap A: rentang n-gram (LR, target provinsi, `C=5`, `min_df=2`)
   - Tahap B: `min_df` × `sublinear_tf` (pada rentang hasil A)
   - Tahap C: `alpha`/`C` ketiga model, untuk kedua target (pada vectorizer hasil A+B). Kalau nilai terbaik ada di ujung rentang, rentangnya diperluas (Tahap C lanjutan).

## 4. Hasil

### Tahap A: rentang n-gram

| n-gram | Jumlah fitur | macro-F1 (5-fold) | Akurasi |
|---|---:|---|---|
| 2–3 | 5.303 | 0,276 ± 0,007 | 0,340 |
| 2–4 (lama) | 25.638 | 0,316 ± 0,007 | 0,388 |
| 3–5 | 61.412 | 0,325 ± 0,005 | 0,402 |
| **2–5 (dipilih)** | **61.946** | **0,330 ± 0,005** | **0,407** |
| 2–6 | 98.488 | 0,338 ± 0,006 | 0,417 |

![Pemilihan rentang n-gram](../reports/figures/02a_tuning_ngram.png)

- Skor terus naik, tetapi kenaikannya mengecil: +0,040 (2–3 → 2–4), +0,015 (2–4 → 2–5), +0,008 (2–5 → 2–6).
- 2–6 melewati batas 70 ribu fitur. Di antara yang memenuhi batas, 2–5 terbaik, dan 3–5 berada lebih dari 1 SE di bawahnya. **Dipilih 2–5.**
- Selisih 2–4 dengan 2–5 (0,015) kira-kira 6 kali SE, jadi bedanya nyata, bukan kebetulan pembagian data. Artinya 2–4 memang tidak bisa dipertahankan dengan alasan "hasilnya sama saja".

### Tahap B: `min_df` dan `sublinear_tf` (n-gram 2–5)

| min_df | sublinear_tf | Jumlah fitur | macro-F1 |
|---:|---|---:|---|
| 1 | True | 113.378 | 0,335 ± 0,006 |
| 1 | False | 113.378 | 0,334 ± 0,006 |
| **2** | **True** | **61.946** | **0,330 ± 0,005** |
| 2 | False | 61.946 | 0,331 ± 0,005 |
| 3 | True | 44.359 | 0,328 ± 0,005 |
| 3 | False | 44.359 | 0,327 ± 0,005 |
| 5 | True | 29.763 | 0,324 ± 0,007 |
| 5 | False | 29.763 | 0,323 ± 0,007 |

- `min_df=1` sedikit lebih tinggi, tetapi fiturnya hampir dua kali lipat dan melewati batas.
- `min_df=3` (0,3277) dan `5` berada lebih dari 1 SE di bawah `min_df=2` (batasnya 0,3281). **Dipilih `min_df=2`.**
- `sublinear_tf` True dan False selisihnya hanya 0,0001, jauh di bawah 1 SE. **Dipertahankan `True`** sesuai rujukan Manning dkk. Efeknya kecil karena nama desa sangat pendek: hanya sekitar 2% n-gram yang muncul lebih dari sekali dalam satu nama.

### Tahap C: parameter model (vectorizer 2–5, `min_df=2`, `sublinear_tf=True`)

Macro-F1 5-fold. Nilai **tebal** adalah yang dipilih aturan 1-SE; nilai bertanda * adalah skor tertinggi.

**Provinsi**

| Parameter | Naive Bayes (`alpha`) | Logistic Regression (`C`) | SVM (`C`) |
|---|---|---|---|
| 0,001 | 0,334 | | |
| 0,003 | 0,336 | | |
| 0,01 | **0,339*** | | |
| 0,03 | 0,335 | | |
| 0,1 | 0,297 (lama) | | 0,310 |
| 0,25 | | | 0,320 |
| 0,3 | 0,220 | | |
| 0,5 | | 0,287 | 0,326 (lama) |
| 1 | 0,128 | 0,306 | **0,327** |
| 2 | | 0,322 | 0,329* |
| 5 | | 0,330 (lama) | 0,325 |
| 10 | | **0,334** | |
| 20 | | 0,335* | |
| 50 | | 0,332 | |

**Wilayah**

| Parameter | Naive Bayes (`alpha`) | Logistic Regression (`C`) | SVM (`C`) |
|---|---|---|---|
| 0,01 | 0,566 | | |
| 0,03 | **0,568*** | | |
| 0,1 | 0,558 (lama) | | 0,576 |
| 0,25 | | | **0,583** |
| 0,3 | 0,511 | | |
| 0,5 | | 0,546 | 0,584* (lama) |
| 1 | 0,384 | 0,560 | 0,579 |
| 2 | | **0,567** | 0,573 |
| 5 | | 0,569* (lama) | |
| 10 | | 0,566 | |

Catatan: putaran pertama tahap C memakai rentang `alpha` 0,01–1 dan `C` 0,5–10 (LR) / 0,1–2 (SVM). Untuk provinsi, nilai terbaik ketiga model ada di ujung rentang, sehingga rentangnya diperluas (`alpha` 0,003 dan 0,001; `C` LR 20 dan 50; `C` SVM 5). Setelah diperluas, semua puncak berada di tengah rentang.

**Parameter akhir:**

| Target | Naive Bayes `alpha` | LR `C` | SVM `C` |
|---|---|---|---|
| provinsi | 0,01 (lama 0,1) | 10 (lama 5) | 1 (lama 0,5) |
| wilayah | 0,03 (lama 0,1) | 2 (lama 5) | 0,25 (lama 0,5) |

Perubahan terbesar ada di Naive Bayes provinsi: `alpha=0,1` ternyata terlalu besar (0,297 → 0,339).

### Hasil akhir di data uji (setelah tuning)

| Target | Model | Akurasi | Macro-F1 | Top-3 | macro-F1 CV (latih) |
|---|---|---|---|---|---|
| provinsi | Kelas terbanyak | 0,100 | 0,005 | – | |
| | Naive Bayes | **0,444** | **0,357** | 0,664 | 0,339 ± 0,003 |
| | **Logistic Regression** | 0,434 | **0,357** | **0,669** | 0,334 ± 0,004 |
| | SVM | 0,432 | 0,352 | 0,636 | 0,327 ± 0,004 |
| wilayah | Kelas terbanyak | 0,307 | 0,067 | – | |
| | Naive Bayes | 0,677 | 0,580 | 0,902 | 0,568 ± 0,006 |
| | **Logistic Regression** | 0,668 | 0,579 | 0,900 | 0,567 ± 0,007 |
| | SVM | **0,698** | **0,601** | **0,903** | 0,583 ± 0,009 |

**Sebelum vs sesudah (data uji yang sama):**

| | Sebelum | Sesudah |
|---|---|---|
| LR provinsi: akurasi / macro-F1 / top-3 | 0,401 / 0,330 / 0,642 | 0,434 / 0,357 / 0,669 |
| LR wilayah: akurasi / macro-F1 / top-3 | 0,651 / 0,557 / 0,892 | 0,668 / 0,579 / 0,900 |
| NB provinsi macro-F1 | 0,304 | 0,357 |
| SVM wilayah macro-F1 | 0,571 | 0,601 |
| Akurasi out-of-fold (notebook 04): provinsi / wilayah | 0,401 / 0,649 | 0,429 / 0,673 |
| Ukuran `best_provinsi.joblib` | 8,3 MB | 19,9 MB |
| Ukuran `best_wilayah.joblib` | 1,7 MB | 4,1 MB |
| Jumlah fitur model akhir (seluruh data) | 28.004 | 70.476 |

## 5. Keputusan penting yang perlu kamu tahu

### 5.1 Aturan pemilihan model dipindah dari data uji ke cross-validation ⚠️

Aturan lama di notebook 02: "pakai LR kalau selisih macro-F1-nya dengan model terbaik **di data uji** < 0,02".

Setelah tuning, selisih SVM dan LR untuk wilayah di data uji menjadi **0,022**, sedikit di atas 0,02. Aturan lama jadi memilih SVM untuk wilayah. Akibatnya notebook 05 gagal (`'Pipeline' has no attribute 'predict_proba'`), dan dasbor juga akan gagal.

Aturannya aku ubah menjadi memakai **rata-rata macro-F1 5-fold CV di data latih**. Di CV, selisihnya 0,016 (std 0,007–0,009), jadi tetap LR. Alasannya:

1. Memilih model berdasarkan data uji termasuk kebocoran data ringan (Kaufman dkk. 2012). Data uji seharusnya hanya untuk melaporkan hasil akhir.
2. Rata-rata 5 lipatan lebih stabil daripada satu kali split. Ini sekaligus menjawab poin 1 di `YANG_KURANG.md`.

**Kejujuran:** aturan ini diubah **setelah** melihat bahwa aturan lama memilih SVM. Hal ini ditulis terang-terangan di notebook 02 dan di laporan. Kalau ditanya, jawab: *"Aturan awal kami memakai data uji untuk memilih model, dan itu sebenarnya kurang tepat. Setelah ada hasil cross-validation, kami memindahkan pemilihan ke CV. Di CV selisihnya 0,016 dan simpangannya sekitar 0,008, jadi perbedaannya kecil. Karena kami butuh probabilitas, kami tetap memakai LR."*

Sebagai pengaman, sel penyimpanan model di notebook 02 sekarang punya `assert`. Kalau model terpilih tidak punya `predict_proba`, notebook langsung berhenti dengan pesan yang jelas.

### 5.2 Klastering (notebook 03) tetap memakai n-gram 2–4

Tuning memakai macro-F1 klasifikasi sebagai ukuran, yang butuh label provinsi. Klastering tidak boleh memakai label, jadi tidak ada ukuran yang sah untuk men-tuning vectorizer-nya. Notebook 03 tetap memakai 2–4 dengan rujukan Treeratpituk & Giles (yang memakai 2, 3, dan 4 huruf). Hanya teks penjelasannya yang diubah; hasil klaster, peta, dan angka klastering **tidak berubah**.

### 5.3 Bug generator yang tidak reprodusibel diperbaiki

`src/generator.py` mengulang `set(daftar_nama)`. Urutan isi `set` di Python berubah setiap proses (hash randomization), jadi seed yang sama pun memberi nama karangan yang berbeda tiap kali notebook dijalankan. Inilah penyebab angka generator di laporan lama (71,7%) berbeda dengan output notebook (70,9%), yang dicatat di poin 9 `YANG_KURANG.md`.

Perbaikan: `for nama in sorted(set(daftar_nama))`. Sudah dicek: dua proses terpisah dan dua kali menjalankan notebook 05 memberi file `nama_karangan.csv` dan kuis yang identik byte demi byte.

Akibatnya, **contoh nama karangan dan isi kuis "Asli atau Palsu?" berubah** (lihat dokumen koreksi presentasi).

## 6. Dampak ke analisis lain

| Hasil | Sebelum | Sesudah | Catatan |
|---|---|---|---|
| DIY → Jawa Tengah | 29,0% | 32,9% | pasangan tertukar terbanyak, tetap |
| Banten → Jawa Barat | 28,1% | 30,1% | tetap kedua |
| Kalimantan → Sumatera | 26,1% | 25,2% | |
| Maluku → Papua / Sulawesi | 18,9% / 15,3% | 17,0% / 15,2% | |
| Ditebak "Jawa": tujuan transmigrasi vs lainnya | 8,4% vs 4,3% | 8,5% vs 4,4% | kesimpulan sama |
| Lampung | 16,3% | 16,7% | tetap tertinggi di antara tujuan transmigrasi |
| Bali | 17,9% | 22,1% | |
| Kota Metro | 45,5% | 54,5% | tetap kabupaten/kota tertinggi |
| Kabupaten Pringsewu | 33,6% | 32,8% | sekarang urutan ke-3 (Buleleng, Bali 35,1% naik ke-2) |
| Kandidat salah kode wilayah | 62 (0,07%) | 148 (0,18%) | lihat di bawah |
| Generator orde 2 / 3 / 4: nama baru | 90,1 / 86,1 / 69,1% | 90,6 / 85,9 / 69,2% | |
| Generator orde 2 / 3 / 4: dikenali | 53,1 / 72,6 / 76,4% | 55,7 / 71,1 / 78,7% | |
| 350 nama karangan dikenali | 70,9% | 70,9% | angkanya kebetulan sama, tetapi nama-namanya berbeda |

- **Kandidat salah kode naik ke 148** karena model akhir LR provinsi memakai `C=10` (regularisasi lebih lemah), sehingga probabilitasnya lebih "yakin". Rata-rata keyakinan out-of-fold naik dari 0,405 ke 0,471, dan desa dengan keyakinan ≥ 0,9 naik dari 5,5% ke 8,7%. Isinya tetap didominasi nama pendek yang kebetulan mirip daerah lain (Golo, Siman, Wage, Loa). Ini sudah ditulis di laporan.
- **Generator:** nama karangan yang sama dinilai model wilayah lama 76,0% dan model baru 70,9%. Model baru lebih baik di nama asli tetapi sedikit lebih "ketat" terhadap nama karangan. Evaluasi generator memang agak melingkar (sudah disebut di notebook 05), jadi angka ini sebaiknya tidak terlalu ditekankan.
- **N-gram khas:** hampir semua contoh di slide tetap muncul (`_ci`, `eu`, `_aek`, `way_`, `_oe`). `bont` (Sulawesi Selatan) dan `blan` (Aceh) keluar dari 10 besar, sedangkan beberapa pola sekarang tertangkap sebagai kata utuh (`_way_`, `_lau_`, `koto_`, `_ohoi`, `golo_`).

## 7. File yang berubah

| File | Perubahan |
|---|---|
| `notebooks/02a_tuning.ipynb` | **baru**, eksperimen tuning lengkap |
| `notebooks/02_classification.ipynb` | n-gram 2–5; parameter per target (`PARAM`); tabel dasar parameter + rujukan; pemilihan model dari CV; `assert` probabilitas; dijalankan ulang |
| `notebooks/03_clustering.ipynb` | hanya teks: alasan tetap 2–4; angka "25 ribu" → "28 ribu" (poin 9 `YANG_KURANG.md`) |
| `notebooks/04_error_analysis.ipynb` | pipeline out-of-fold 2–5 + `C=10`; dijalankan ulang |
| `notebooks/05_generator.ipynb` | dijalankan ulang (memakai model baru dan generator yang sudah diperbaiki) |
| `src/generator.py` | `sorted(set(...))` agar reprodusibel |
| `models/best_provinsi.joblib`, `models/best_wilayah.joblib` | dilatih ulang |
| `data/processed/prediksi_oof.parquet`, `kandidat_salah_kode.csv`, `nama_karangan.csv`, `kuis_asli_palsu.csv`, `kuis_manusia_vs_mesin.csv` | dihitung ulang |
| `reports/metrics_baseline.csv`, `ngram_khas_*.csv`, `tuning_*.csv` | dihitung ulang / baru |
| `reports/figures/02_*.png`, `04_*.png`, `05_*.png`, `laporan_*.png`, `02a_tuning_ngram.png` | dibuat ulang / baru |
| `reports/laporan.tex` | subbagian metode "Tuning Parameter", subbagian hasil "Hasil Tuning Parameter" + tabel, tabel klasifikasi baru, semua angka analisis kesalahan dan generator, 4 rujukan baru |
| `docs/eksperimen_tuning.md`, `docs/koreksi_presentasi_lengkap.md` | **baru** |

Cadangan semua hasil lama (model, CSV, gambar, parquet, notebook versi HEAD) ada di folder scratchpad sesi ini (`cadangan_lama/`). Karena scratchpad bisa terhapus saat reboot, versi lama yang paling aman diambil dari git (`git show HEAD:<file>` atau `git checkout HEAD -- <file>`).

## 8. Yang belum selesai / perlu kamu lakukan

1. **PDF laporan belum dikompilasi ulang.** LaTeX (`pdflatex`) tidak terpasang di laptop ini. Kompilasi `reports/laporan.tex` di Overleaf atau komputer lain. `docs/Laporan_TBP_Data_Mining.pdf` masih versi lama. Struktur `.tex` sudah dicek otomatis: kurung kurawal, `\begin`/`\end`, `\ref`/`\label`, dan sitasi semuanya cocok.
2. **Dasbor daring (jejaknama.streamlit.app) masih memakai model lama** sampai perubahan di-commit dan di-push. Model baru 19,9 MB, masih di bawah batas file GitHub (100 MB). Dasbor sudah dites lokal dengan `streamlit.testing`: halaman tebak nama merender tanpa error.
3. **Commit.** Belum ada yang di-commit. Cek dulu `git status` dan `git diff`.
4. **`docs/panduan_presentasi.md`** masih memakai angka lama (belum disentuh).
5. **Notebook 02a** tahap C lanjutan dijalankan sebagian (sel persiapan + sel baru), dengan output sel lain tetap dari run penuh. Kalau ingin semua output berasal dari satu run, jalankan "Restart & Run All" (sekitar 80 menit).
6. Poin lain di `YANG_KURANG.md` (skor per provinsi, batas atas akurasi, kalibrasi probabilitas, uji statistik transmigrasi, kestabilan klaster) belum dikerjakan. Kalibrasi menjadi sedikit lebih relevan sekarang, karena model baru lebih "yakin".

## 9. Apakah eksperimen berjalan sesuai perkiraan?

- **Waktu:** percobaan pertama lebih lambat dari perkiraan, karena pengaturan dengan banyak fitur jauh lebih berat (2–6 dengan `min_df=1` butuh 10 menit per pengaturan). Percobaan itu dihentikan dan aturan batas fitur ditambahkan. Run penuh notebook 02a sendiri selesai sekitar 65 menit (perkiraan 75 menit), ditambah 15 menit untuk perluasan rentang.
- **Hasil:** di luar perkiraan, skor terus naik sampai 2–6 tanpa titik jenuh yang jelas, sehingga perlu batas ukuran model. Yang sesuai perkiraan: `sublinear_tf` tidak berpengaruh, dan `min_df=2` adalah kompromi yang baik.
- **Kejutan:** (1) aturan pemilihan model lama memilih SVM setelah tuning (bagian 5.1); (2) bug reprodusibilitas generator (bagian 5.3).

## 10. Lampiran: percobaan pendahuluan

Dua percobaan sebelum notebook 02a, tidak dipakai untuk memilih parameter:

1. **Ablasi sekali jalan di data uji** (NB dan SVM, parameter lama). Hasilnya: 2–4 jauh lebih baik dari 2–3, 2–5 sekitar +0,01–0,02, `min_df=1` vs `2` hampir sama, `sublinear_tf` tidak berpengaruh, `char_wb` lebih baik dari `char` (0,304 vs 0,277 untuk NB). Karena memakai data uji, hasil ini hanya dipakai sebagai gambaran awal.
2. **Tuning pertama tanpa batas fitur** (dihentikan). Tahap A sama dengan tabel di atas. Tahap B pada 2–6 menunjukkan `min_df=1` 0,344 ± 0,007 dengan 219.703 fitur, dan aturan 1-SE tanpa batas akan memilih pengaturan tersebut, yaitu model sekitar 8,5 kali lebih besar. Dari sinilah aturan batas 70.000 fitur ditambahkan.
