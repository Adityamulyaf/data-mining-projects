# Isi Slide Presentasi (setelah tuning)

Isi per slide, siap disalin ke template. Semua angka sudah dicek ke notebook, `reports/`, dan model di `models/` (3 Desember 2026).

Format tiap slide: **Judul** · subjudul (pojok kanan atas, seperti template sekarang) · isi · gambar · 🎤 catatan bicara (tidak ditulis di slide).

Pola untuk setiap metode, supaya semua pembicara seragam:

1. **Cara kerja**: intuisi satu kalimat, satu rumus inti, satu contoh nama desa nyata.
2. **Parameter & hasil**: parameter hasil tuning dan alasannya, angka, satu kelebihan, satu kekurangan.

Contoh yang dipakai dari awal sampai akhir: **Tegalrejo** (Jawa) dan **Cibuluh** (Sunda).

## Pembagian

| Bagian | Slide | Pembicara |
|---|---|---|
| Pembuka, data, preprocessing | 1–6 | ❓ *usulan: Ihza* |
| EDA | 7–10 | Ihza |
| Feature extraction + tuning | 11–16 | Fadhil |
| Skema klasifikasi + Naive Bayes | 17–19 | Ditya |
| Logistic Regression + SVM + pemilihan model | 20–24 | Dina |
| Analisis kesalahan | 25–26 | ❓ *usulan: Dina atau Ditya* |
| K-Means (+ SVD) | 27–29 | Ditya |
| Ward + hasil klaster | 30–31 | Andre |
| Generator (Markov chain) | 32–33 | Andre |
| Kesimpulan, keterbatasan, demo | 34–37 | ❓ *usulan: Andre atau Ihza* |

Yang bertanda ❓ belum ada pembicaranya di pembagian grup.

---

## Pembuka

### Slide 1. Judul
Sama seperti sekarang, kecuali **NIM Firizqi Aditya Mulya: ganti L0124030 → L0124016**.

### Slide 2. Latar Belakang
*Subjudul: Rumusan Masalah*

- Nama desa tidak acak: awalan **Ci-** hampir pasti Sunda, akhiran **-rejo** hampir pasti Jawa.
- Pertanyaannya bukan "di mana desa X" (itu cukup dicari di Google), tetapi **informasi budaya apa yang tersimpan di 83 ribu nama desa, dan seberapa banyak yang bisa diukur**.
- Lima pertanyaan:
  1. Seberapa akurat nama saja bisa menebak provinsi dan wilayah?
  2. Potongan huruf apa yang paling khas tiap daerah?
  3. Tanpa label, apakah kabupaten mengelompok jadi wilayah budaya?
  4. Apakah kesalahan model menyimpan pola bermakna (transmigrasi)?
  5. Apakah pola nama cukup kuat untuk ditiru?

🎤 "Kami ingin mengukur seberapa banyak jejak budaya tersimpan di susunan huruf sebuah nama desa."

### Slide 3. Workflow
Diagram yang sekarang (slide 2 lama). Tambahkan **"Tuning"** di antara Ekstraksi Fitur dan Klasifikasi.

### Slide 4. Data
*Subjudul: Kepmendagri 2025*

- Sumber: kode wilayah Kepmendagri No. 300.2.2-2138 Tahun 2025, repo GitHub `cahyadsn/wilayah`.
- 38 provinsi · 514 kabupaten/kota · 7.285 kecamatan · **83.762 desa/kelurahan**.
- Konversi SQL → CSV, satu baris per desa (gambar SQL dan CSV dari slide 3 lama).

### Slide 5. Preprocessing 1
Isi sama dengan slide 4 lama. Perbaiki subjudul: **Apostrophe Normalization, Camel Case Splitting, Case Folding, Prefix Removal, Abbreviation Expansion, Punctuation Removal, Number Removal, Whitespace Normalization**. Typo "administrarif" → "administratif".

Prinsip yang perlu diucapkan: **buang yang administratif, pertahankan yang berbau budaya**. Kata *gampong*, *huta*, *pekon* tidak dibuang karena justru petunjuk daerah.

### Slide 6. Preprocessing 2
Sama dengan slide 5 lama. Tambahkan hasil akhir: **83.758 baris, 62.769 nama unik, tanpa nilai kosong** (4 singkatan seperti "RD. PJKA" dibuang).

---

## EDA (Ihza)

### Slide 7. EDA 1: Distribusi Data
*Subjudul: Class Imbalance*

Gambar `01_jumlah_desa.png` (sama seperti sekarang).

- Jawa Tengah **8.563** desa vs DKI Jakarta **267** desa: timpang **32 kali**.
- Sumatera (25.556) dan Jawa (25.271) mencakup sekitar 61% data.
- **Dampak ke metode:** dipakai `class_weight="balanced"` pada LR dan SVM, dan metrik **macro-F1**.

### Slide 8. EDA 2: Panjang Nama
*Subjudul: Median, Mean*

Gambar `01_panjang_nama.png`. **Perbaiki caption kanan**: "Rata-rata jumlah **kata** per nama desa" (bukan huruf).

- Median **9 huruf**; **63,8%** nama hanya satu kata.
- **Dampak ke metode:** fitur kata utuh terlalu sedikit, dan ciri budaya sering ada *di dalam* kata (Suko-rejo, Karang-anyar), jadi dipakai **n-gram karakter**.

### Slide 9. EDA 3: Nama Kembar
*Subjudul: Data Leakage* (ganti dari "Median, Mean")

Gambar `01_nama_kembar.png`.

- 4.250 nama dipakai di lebih dari satu provinsi. "Kampung Baru" ada di 24 provinsi, "Sidomulyo" di 98 desa.
- **Dampak ke metode:** data dibagi **per nama unik** (GroupShuffleSplit), supaya nama yang sama tidak ada di data latih dan uji sekaligus.

### Slide 10. EDA 4: Kata Pertama
*Subjudul: Ciri Wilayah* (ganti dari "Median, Mean")

Gambar `01_kata_pertama.png`.

- Kata pertama sudah menunjukkan ciri: *golo* (Nusa Tenggara), *bonto* (Sulawesi), *tumbang*, *nanga* (Kalimantan).
- Sumatera dan Kalimantan sama-sama memakai *sungai* dan *tanjung*, sehingga diduga sulit dibedakan. **Terbukti nanti** di confusion matrix (slide 25): 25% desa Kalimantan ditebak Sumatera.
- Di Jawa, kata pertama tersering hanya 0,3%, karena ciri Jawa ada di dalam kata (karanganyar), bukan di kata pertama.

---

## Feature Extraction (Fadhil)

### Slide 11. N-gram 1: Word Boundary Padding
*Subjudul: Character N-gram*

Sama dengan slide 10 lama (Cibuluh vs Licin, tabel `_ci`: 1.578 desa, 68% di Jawa Barat). Tidak perlu diubah.

### Slide 12. N-gram 2: Memotong Nama
*Subjudul: Character N-gram*

Kiri sama dengan slide 11 lama (`_ci`, `rejo`, `eu`). Kanan diperbarui:

**Tegalrejo** (Kab. Sragen, Jawa Tengah) → `_tegalrejo_`

- 2 huruf: `_t te eg ga al lr re ej jo o_`
- 3 huruf: `_te teg ega gal alr lre rej ejo jo_`
- 4 huruf: `_teg tega egal galr alre lrej rejo ejo_`
- **5 huruf: `_tega tegal egalr galre alrej lrejo rejo_`**

**34 n-gram per nama** (sebelumnya 27)

### Slide 13. TF-IDF 1: Masalah Seleksi Fitur
*Subjudul: Feature Selection Problem*

- Dari 83.758 nama dihasilkan **126.613** n-gram berbeda.
- Kartu "Terlalu langka" (auhe, Bakauheni, 1 desa) dan "Terlalu umum" (a_, 16.911 desa) tetap. Typo: "Hanya ada 1 di dari" → "Hanya ada di 1 dari".
- **min_df = 2** → n-gram yang muncul di kurang dari 2 nama dibuang → tersisa **70.476**.
- N-gram terlalu umum tidak dibuang, tetapi bobotnya dikecilkan lewat **IDF**.

### Slide 14. TF-IDF 2: Rumus dan Contoh
*Subjudul: TF-IDF, L2 Normalization* (gabungan slide 13 dan 14 lama)

- **TF** = 1 + ln(jumlah kemunculan dalam satu nama)
- **IDF** = ln((1 + N) / (1 + df)) + 1, dengan N = 83.758 nama, df = jumlah nama yang mengandung n-gram itu
- **Bobot** = TF × IDF, lalu dinormalisasi L2 (dibagi panjang vektor) supaya nama panjang dan pendek setara

Contoh `rejo` di Tegalrejo:

| Langkah | Nilai |
|---|---|
| TF | 1 + ln(1) = 1 |
| IDF (df = 1.650) | ln(83.759 / 1.651) + 1 = **4,93** |
| Bobot | 1 × 4,93 = 4,93 |
| Panjang vektor (34 n-gram) | √1.351,0 = **36,76** |
| Bobot akhir | 4,93 / 36,76 = **0,134** |

Pembanding `ga` (9.534 desa): IDF 3,17. Makin umum, makin kecil bobotnya.

**Perbaiki definisi min_df**: "n-gram dibuang kalau muncul di kurang dari 2 nama desa" (bukan "n = jumlah n-gram yang muncul").

### Slide 15. Pemilihan Parameter (BARU)
*Subjudul: Hyperparameter Tuning*

Kiri: gambar `02a_tuning_ngram.png`.

Kanan, tiga kartu:
1. **Cara menguji**: 5-fold cross-validation per nama unik, **hanya di data latih**. Data uji tidak disentuh.
2. **Aturan memilih**: yang paling sederhana di antara yang skornya dalam 1 standard error dari yang terbaik (Hastie dkk., 2009), maksimal 70 ribu fitur agar model ringan untuk dasbor.
3. **Hasil**:
   - n-gram **2–5** (macro-F1 0,316 → 0,330; 2–6 sedikit lebih tinggi tapi 98 ribu fitur)
   - **min_df = 2** (min_df = 1 → 113 ribu fitur; min_df = 3 sudah turun)
   - **sublinear_tf** tidak berpengaruh (selisih 0,0001), tetap dipakai sesuai rujukan

🎤 "Titik awal 2–4 dari Treeratpituk & Giles (AAAI 2012), lalu kami uji dan ternyata 2–5 sedikit lebih baik untuk nama desa."

### Slide 16. Parameter Model (BARU, boleh jadi slide cadangan)
*Subjudul: Hyperparameter Tuning*

| Target | Naive Bayes α | LR C | SVM C |
|---|---|---|---|
| Provinsi | 0,1 → **0,01** | 5 → **10** | 0,5 → **1** |
| Wilayah | 0,1 → **0,03** | 5 → **2** | 0,5 → **0,25** |

- Rentang diperluas kalau nilai terbaik ada di ujung.
- Perubahan terbesar: Naive Bayes provinsi, macro-F1 CV 0,297 → 0,339.

---

## Klasifikasi

### Slide 17. Skema Klasifikasi (Ditya)
*Subjudul: GroupShuffleSplit*

Sama dengan slide 15 lama (diagram + data leakage + Latih 67.374 desa / 50.215 nama, Uji 16.384 desa / 12.554 nama).

Tambahkan di bawah: **Dua model terpisah: X sama (TF-IDF nama desa), y berbeda.**

| | Model provinsi | Model wilayah |
|---|---|---|
| y | provinsi (38 kelas, acak 2,6%) | wilayah besar (7 kelas, acak 14%) |
| Parameter LR akhir | C = 10 | C = 2 |

🎤 "Setiap model hanya punya satu y. Wilayah adalah pengelompokan 38 provinsi menjadi 7 (slide 6), dan dilatih sebagai model sendiri, bukan diturunkan dari tebakan provinsi. Karena itu kedua model bisa saja tidak sepakat."

Bagian "3 Metrik" dari slide 16 lama (Accuracy, Macro-F1, Top-3) dipindah ke sini, atau jadi slide sendiri. Bagian "3 Model" tidak perlu, karena tiap model punya slide sendiri.

### Slide 18. Naive Bayes: Cara Kerja (Ditya)
*Subjudul: Multinomial Naive Bayes*

- **Intuisi:** provinsi mana yang paling mungkin "menghasilkan" potongan-potongan huruf di nama ini?
- **Rumus:** P(provinsi | nama) ∝ P(provinsi) × ∏ P(n-gram | provinsi)
  - P(provinsi): seberapa banyak desa di provinsi itu (prior)
  - P(n-gram | provinsi): seberapa sering n-gram itu muncul di nama desa provinsi tersebut
- **"Naive"**: menganggap setiap n-gram saling bebas.
- **Smoothing α**: n-gram yang belum pernah muncul di suatu provinsi tetap diberi peluang kecil, supaya perkaliannya tidak langsung nol.

🎤 Contoh: nama berisi `_ci`, dan `_ci` sangat sering di Jawa Barat, maka P(Jawa Barat) naik tajam.

### Slide 19. Naive Bayes: Parameter dan Hasil (Ditya)

- α = **0,01** (provinsi), **0,03** (wilayah): smoothing kecil karena n-gram-nya sangat banyak.
- Hasil data uji: provinsi akurasi **0,444** (tertinggi), macro-F1 0,357; wilayah akurasi 0,677.
- ✅ Paling cepat (0,4 detik) dan akurasi provinsi tertinggi.
- ❌ Asumsi "saling bebas" jelas salah: `rej`, `rejo`, `ejo` muncul bersamaan. Akibatnya probabilitasnya terlalu ekstrem (mendekati 0 atau 1).

### Slide 20. Logistic Regression: Cara Kerja (Dina)
*Subjudul: Multinomial Logistic Regression*

- **Intuisi:** setiap n-gram punya **bobot** untuk setiap provinsi. Skor provinsi = jumlah bobot n-gram yang ada di nama, lalu diubah jadi probabilitas.
- **Rumus:** P(provinsi k | nama) = exp(skor_k) / Σ exp(skor_j), dengan skor_k = Σ bobot_(k,n-gram) × nilai TF-IDF
- **Contoh nyata dari model:**

| Nama | Tebakan provinsi teratas |
|---|---|
| Cibuluh | Jawa Barat **86%**, Banten 3%, Jawa Tengah 2% |
| Tegalrejo | DIY **53%**, Jawa Tengah 25%, Jawa Timur 16% |

🎤 Tegalrejo ditebak DIY, padahal contohnya di Sragen (Jateng). Ini wajar: "Tegalrejo" ada di 28 desa (Jateng 14, Jatim 10, DIY 2, …), dan pola -rejo memang khas Jawa bagian tengah. Di tingkat wilayah, model yakin **Jawa 95%**.

### Slide 21. Logistic Regression: Bobot yang Bisa Dibaca (Dina)
*Subjudul: N-gram Khas Daerah*

Gambar `laporan_ngram.png`.

| N-gram | Daerah | Bukti dari data |
|---|---|---|
| `_ci` | Sunda | 68% dari 1.578 desa di Jawa Barat |
| `eu` | Aceh | 84% dari 2.092 desa di Aceh |
| `_aek` | Batak | 100% dari 160 desa di Sumatera Utara |
| `way_` | Lampung | 78% dari 101 desa di Lampung |
| `_oe` | Timor | 94% dari 125 desa di NTT |
| `pp` | Bugis-Makassar | 76% dari 113 desa di Sulsel (Leppangeng, Rappoa) |

- C = **10** (provinsi), **2** (wilayah), `class_weight="balanced"`.
- ✅ Satu-satunya model yang memberi **probabilitas yang wajar** dan **bobot yang bisa dibaca** sekaligus.

🎤 "Model menemukan ciri bahasa daerah sendiri, tanpa diberi tahu."

### Slide 22. SVM: Cara Kerja (Dina)
*Subjudul: Linear SVM*

- **Intuisi:** cari garis batas antar-kelas dengan **jarak (margin) selebar mungkin**. Margin lebar berarti lebih tahan terhadap nama yang belum pernah dilihat.
- **One-vs-rest:** 38 pemisah biner ("Jawa Barat vs bukan Jawa Barat", dan seterusnya); tebakan = kelas dengan skor tertinggi.
- **C** mengatur seberapa keras kesalahan dihukum: C kecil berarti margin lebar dan regularisasi kuat.

### Slide 23. SVM: Parameter dan Hasil (Dina)

- C = **1** (provinsi), **0,25** (wilayah), `class_weight="balanced"`.
- Hasil data uji: wilayah **akurasi 0,698, macro-F1 0,601, top-3 0,903**, terbaik di ketiga metrik.
- ✅ Terkuat untuk wilayah.
- ❌ **Tidak punya probabilitas** (`predict_proba`), padahal dasbor, analisis kesalahan, dan generator membutuhkannya.

### Slide 24. Perbandingan dan Pemilihan Model (Dina)
*Subjudul: Model Selection* (pengganti slide 17 lama)

| | Provinsi Acc / F1 / Top-3 | Wilayah Acc / F1 / Top-3 | F1 CV prov. / wil. |
|---|---|---|---|
| Tebak kelas terbanyak | 0,100 / 0,005 / – | 0,307 / 0,067 / – | – |
| Naive Bayes | **0,444** / **0,357** / 0,664 | 0,677 / 0,580 / 0,902 | **0,339** / 0,568 |
| Logistic Regression | 0,434 / **0,357** / **0,669** | 0,668 / 0,579 / 0,900 | 0,334 / 0,567 |
| SVM | 0,432 / 0,352 / 0,636 | **0,698** / **0,601** / **0,903** | 0,327 / **0,583** |

- Semua jauh di atas pembanding. Provinsi **43% = 17× tebakan acak**; wilayah 67–70%, top-3 sekitar 90%.
- **Aturan:** kalau selisih macro-F1 LR dengan model terbaik **< 0,02** (rata-rata cross-validation di data latih), pakai LR, karena butuh probabilitas.
- Selisih: provinsi 0,005, wilayah 0,016 → **Logistic Regression dipakai untuk kedua target.**

🎤 Kenapa pakai CV, bukan data uji? Data uji hanya untuk melaporkan hasil; kalau dipakai memilih, angkanya jadi terlalu optimistis.

---

## Analisis Kesalahan (❓ pembicara)

### Slide 25. Confusion Matrix
*Subjudul: Out-of-fold Prediction*

Gambar `laporan_confusion.png`.

- Tebakan diambil dari model yang **belum pernah melihat nama desa itu** (5-fold per nama unik).
- **Kalimantan → Sumatera 25%**: kosakata Melayu yang sama (sungai, tanjung, teluk), seperti dugaan di EDA.
- Maluku → Papua 17%, Bali-NT → Sulawesi 14%.
- Di tingkat provinsi: **DIY → Jawa Tengah 32,9%**, **Banten → Jawa Barat 30,1%**: provinsi pemekaran dengan budaya yang sama.

🎤 "Kesalahan model tidak acak, tapi mengikuti kedekatan budaya."

### Slide 26. Jejak Transmigrasi
*Subjudul: Error Analysis*

Gambar `laporan_jejak_jawa.png`.

- Di provinsi tujuan transmigrasi, **8,5%** desa ditebak "Jawa", hampir dua kali provinsi lain (**4,4%**).
- Tertinggi di antara tujuan transmigrasi: **Lampung 16,7%**, terutama **Kota Metro 54,5%** dan **Pringsewu 32,8%**, kawasan kolonisasi Hindia Belanda di Gedong Tataan sejak **1905**.
- Bukti tanpa model: 96 desa di luar Jawa memakai nama kabupaten di Jawa (Purworejo, Sukoharjo, Klaten), **41 di antaranya di Lampung**.
- Catatan jujur: Bali justru paling tinggi (22,1%), tetapi karena kedekatan bahasa Jawa-Bali, bukan transmigrasi.

---

## Klastering

### Slide 27. Vektor Kabupaten dan SVD (Ditya)
*Subjudul: TruncatedSVD*

- Yang dikelompokkan: **514 kabupaten**. Tiap kabupaten = rata-rata vektor TF-IDF semua nama desanya.
- N-gram 2–4 (bukan hasil tuning, karena tuning memakai label provinsi dan klastering tidak boleh memakai label): **28.004 dimensi**.
- Di ruang sebesar itu jarak antar-kabupaten hampir sama semua, jadi diringkas dengan **TruncatedSVD menjadi 20 dimensi** (38,9% variansi).
- Setiap dimensi baru = kelompok n-gram yang sering muncul bersama, semacam "topik pola nama":

| Komponen | N-gram teratas | Pola |
|---|---|---|
| 4 | `_c`, `_ci`, `ci`, `eu` | Sunda |
| 10 | `_ko`, `kot`, `koto` | Minangkabau |
| 15 | `_oe`, `oe` | Timor |
| 16 | `tum`, `umba` | Dayak (Tumbang) |
| 18 | `_lon`, `long` | Kalimantan Utara |

### Slide 28. K-Means: Cara Kerja (Ditya)
*Subjudul: K-Means*

1. Pilih k titik pusat awal (k-means++: pusat awal dibuat saling berjauhan).
2. **Assign:** setiap kabupaten masuk ke pusat terdekat.
3. **Update:** pusat digeser ke rata-rata anggotanya.
4. Ulangi 2–3 sampai tidak berubah.

Yang diminimalkan: jumlah kuadrat jarak setiap kabupaten ke pusat klasternya.

### Slide 29. Memilih k (Ditya)
*Subjudul: Silhouette Score*

Gambar `03_pemilihan_k.png`.

- **Silhouette** (−1 sampai 1): seberapa dekat ke klaster sendiri dibanding ke klaster tetangga. **Tidak memakai label**, jadi sah untuk memilih k.
- Tertinggi di k = 13 (0,267), tetapi selisihnya dengan k = 7 (0,247) kecil.
- **k = 7 dipilih**: puncak lokal pertama di kedua metode, masih bisa ditafsirkan satu per satu, dan sama dengan jumlah wilayah resmi sehingga bisa dibandingkan.
- Semua silhouette < 0,3: nama desa berubah **bertahap** antar-daerah, tidak ada batas tajam. Ini temuan, bukan kegagalan.

### Slide 30. Ward: Cara Kerja dan Perbandingan (Andre)
*Subjudul: Agglomerative Clustering*

- **Intuisi:** mulai dari 514 kelompok (satu kabupaten satu kelompok), lalu berulang kali **gabungkan dua kelompok yang penggabungannya paling sedikit menambah keragaman**, sampai tersisa 7.
- Bedanya dengan K-Means: tidak perlu titik pusat awal, dan hasilnya bertingkat (bisa digambar sebagai dendrogram).

| k = 7 | Silhouette | ARI provinsi | ARI wilayah |
|---|---|---|---|
| K-Means | **0,247** | 0,165 | 0,418 |
| Ward | 0,222 | **0,182** | **0,456** |

- **ARI** (0 = acak, 1 = identik): dipakai **setelah** memilih, untuk menilai kemiripan dengan pembagian resmi.
- K-Means jadi hasil utama (silhouette lebih tinggi); polanya mirip.

### Slide 31. Peta Klaster (Andre)
*Subjudul: Hasil Klastering*

Gambar `03_peta_klaster.png` (slide 18 lama), ditambah interpretasi:

- **Jawa terbelah dua: Sunda dan Jawa**, mengikuti batas bahasa, bukan batas pulau.
- **Aceh pesisir** terpisah dari dataran tinggi Gayo dan Alas.
- **Sumatera Utara terbelah**: tanah Batak, pesisir Melayu, dan Nias.
- **Kota Metro dan Pringsewu (Lampung) masuk klaster Jawa**, konsisten dengan jejak transmigrasi.
- Sebagian besar Sumatera dan Kalimantan bergabung jadi satu klaster **Melayu** (183 kabupaten).

🎤 "Mesin tidak pernah diberi label, tetapi menemukan batas bahasa dan suku sendiri."

---

## Generator (Andre)

### Slide 32. Rantai Markov: Cara Kerja
*Subjudul: Markov Chain*

- **Intuisi:** huruf berikutnya ditebak dari **3 huruf sebelumnya** (orde 3), dengan peluang yang dihitung dari semua nama desa di satu wilayah.
- **Rumus:** P(huruf berikut | 3 huruf terakhir) = jumlah(3 huruf + huruf itu) / jumlah(3 huruf)
- **Contoh nyata dari nama-nama desa di Jawa:**

| 3 huruf terakhir | Huruf berikutnya |
|---|---|
| `rej` | **o 90%**, a 9%, e 1% |
| `teg` | **a 86%**, o 5%, u 5% |

- Nama dibangun huruf demi huruf sampai tanda akhir. Nama yang ternyata sudah ada di data dibuang.

### Slide 33. Generator: Hasil
*Subjudul: Markov Chain*

| Orde | Nama baru | Dikenali classifier |
|---|---|---|
| 2 | 90,6% | 55,7% |
| **3 (dipilih)** | 85,9% | 71,1% |
| 4 | 69,2% | 78,7% |

- Orde 2 kreatif tapi kurang khas; orde 4 khas tapi sering menyalin nama asli. Orde 3 titik tengahnya.
- **70,9%** dari 350 nama karangan ditebak classifier sesuai wilayah asalnya (acak 14%).
- Contoh: **Ciliwetan** (Jawa), **Sinamo Keureue** (Sumatera), **Tumbangguk** (Kalimantan), **Bontulawala** (Sulawesi), **Kogobaimbut** (Papua).
- Gambar opsional: `05_generator_dikenali.png`.

---

## Penutup

### Slide 34. Kesimpulan
1. Dari nama saja, provinsi tertebak **43%** (17× acak) dan wilayah **67–70%**; top-3 wilayah sekitar 90%.
2. Model menemukan ciri bahasa daerah sendiri: `_ci` Sunda, `eu` Aceh, `_aek` Batak, `way_` Lampung, `pp` Bugis, `_oe` Timor.
3. Tanpa label, klastering mengikuti batas bahasa dan suku (ARI wilayah 0,42–0,46).
4. Kesalahan model menyimpan sejarah: Kota Metro **54,5%** ditebak Jawa, jejak kolonisasi sejak 1905.
5. Pola nama cukup kuat untuk ditiru: **70,9%** nama karangan dikenali.

### Slide 35. Research Limitations
1. Provinsi dengan budaya yang sama sulit dibedakan (Jawa Tengah – DIY, Banten – Jawa Barat). *(tetap)*
2. Pemilihan k sebagian pertimbangan praktis (silhouette tertinggi di k = 13, selisihnya kecil). *(tetap)*
3. **Bali tidak membentuk klaster sendiri; sebagian besar kabupatennya masuk klaster Melayu.** *(ganti dari "Kebudayaan Jawa dan Bali terlalu mirip", yang tidak sesuai peta)*
4. **Probabilitas model belum dikalibrasi**: setelah tuning model lebih yakin, sehingga kandidat salah kode naik dari 62 ke 148 desa. *(baru)*

### Slide 36. Demo
Sama seperti sekarang. Urutan demo: tebak **Cibuluh** dan **Tegalrejo** (contoh yang sudah dijelaskan), lalu nama dari penonton, lalu kuis.

Kunci kuis (jangan ditampilkan):
- **Asli atau Palsu:** palsu = Sinamo Keureue, Cilir, Bulo Kambe, Golo Rara, Longai Sepo.
- **Manusia vs Mesin:** mesin benar 2 dari 5 (Lampanah Baro, Wonua Morini).

### Slide 37. Terima Kasih

---

## Siapkan untuk tanya jawab

Jawaban lengkap ada di `docs/panduan_presentasi.md` bagian 7. Yang paling mungkin ditanya per pembicara:

| Pembicara | Pertanyaan |
|---|---|
| Ihza | Kenapa split per nama unik? Kenapa n-gram, bukan kata? |
| Fadhil | Kenapa 2–5? Kenapa min_df = 2? Sublinear tf itu apa? |
| Ditya (NB) | Akurasi NB tertinggi, kenapa tidak dipakai? |
| Dina | Kalau SVM terbaik untuk wilayah, kenapa pakai LR? Kenapa memilih pakai CV, bukan data uji? |
| Ditya (K-Means) | **Kenapa SVD 20 dimensi?** Di notebook 03, 10 dimensi justru silhouette-nya lebih tinggi (0,330). Jawaban: silhouette **selalu** cenderung naik di dimensi rendah, jadi tidak adil dipakai membandingkan jumlah dimensi; hasil 10 dan 20 dimensi juga mirip (ARI 0,87 antar keduanya). |
| Andre | K-Means vs Ward mana lebih baik? Kenapa orde 3? 71% dikenali berarti generator bagus? |
