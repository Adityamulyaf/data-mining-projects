# Koreksi "Presentasi Proyek Data Mining - Lengkap.pdf" setelah tuning

Dokumen ini mendaftar apa yang harus diubah di presentasi (27 slide), slide demi slide, setelah tuning parameter (rincian eksperimen di `docs/eksperimen_tuning.md`). Di bagian akhir ada **usulan slide tambahan** dan **persiapan tanya jawab**.

Format: ~~lama~~ → **baru**. Nomor slide mengikuti nomor halaman PDF.

## Ringkasan cepat

| Slide | Judul | Perlu diubah? |
|---|---|---|
| 1–8 | Judul, Workflow, Preprocessing, EDA | ❌ tidak |
| 9 | Feature Extraction: Word Boundary Padding | ❌ tidak |
| 10 | Feature Extraction: Character N-gram (Tegalrejo) | ✅ ya |
| 11 | Feature Extraction: Feature Selection Problem | ✅ ya (1 angka) |
| 12 | Feature Extraction: min_df, TF-IDF | ⚠️ opsional (tambah 1 kalimat) |
| 13 | Feature Extraction: L2 Normalization | ✅ ya |
| — | **(baru) Pemilihan Parameter** | ➕ usulan slide baru |
| 14 | Classification 1: Skema Pelatihan | ✅ ya |
| 15 | Classification 2: Hasil Pengujian | ✅ ya (seluruh tabel) |
| 16 | Classification 3: Pemilihan Model | ✅ ya |
| 17 | Classification 4: N-gram Khas Daerah | ✅ ya (3 kartu) |
| 18 | Error Analysis 1: Confusion Matrix | ✅ ya (gambar + 4 angka) |
| 19 | Error Analysis 2: Jejak Transmigrasi | ✅ ya (gambar + semua angka) |
| 20–22 | Klastering 1–3 | ❌ tidak |
| 23 | Generasi Nama | ✅ ya (tabel, gambar, 5 contoh nama) |
| 24 | Kesimpulan | ✅ ya (poin 1, 2, 4) |
| 25 | Demo | ⚠️ dasbor daring perlu di-deploy ulang |
| 26 | Research Limitations | ⚠️ opsional (tambah 1 poin) |
| 27 | Terima Kasih | ❌ tidak |

Gambar baru ada di `reports/figures/`:

| Untuk slide | File |
|---|---|
| 18 | `04_confusion_wilayah.png` |
| 19 | `04_peta_jejak_jawa.png` |
| 23 | `05_generator_dikenali.png` |
| slide baru | `02a_tuning_ngram.png` |

---

## Slide 10: Feature Extraction (Character N-gram)

Rentang n-gram sekarang 2 sampai **5**, jadi ada baris tambahan untuk 5 huruf.

- Tambah baris di bawah "4 huruf":
  **5 huruf: _tega tegal egalr galre alrej lrejo rejo_**
- ~~27 N-gram per nama~~ → **34 N-gram per nama**

(Daftar 2, 3, dan 4 huruf tetap sama.)

## Slide 11: Feature Extraction (Feature Selection Problem)

- ~~Dari 83.758 nama desa dihasilkan 39.676 n-gram berbeda.~~ → **Dari 83.758 nama desa dihasilkan 126.613 n-gram berbeda.**
- Contoh "auhe" (1 desa) dan "a_" (16.911 desa) **tetap benar**.
- Opsional, tambahan yang bagus: **"Setelah min_df = 2, tersisa 70.476 n-gram."**

## Slide 12: Feature Extraction (min_df, TF, IDF)

Angka IDF "rejo" (4,93) dan "ga" (3,17) **tetap benar**, karena df dan N tidak berubah.

Opsional: di kotak min_df, tambahkan **"min_df = 2 (dipilih lewat tuning)"**. Di kotak TF, tambahkan **"ln dipakai karena n-gram yang muncul 2× tidak 2× lebih penting (Manning dkk., 2008)"**.

## Slide 13: Feature Extraction (L2 Normalization)

Contoh rejo pada Tegalrejo. Panjang vektor berubah karena sekarang ada 34 n-gram:

- TF = 1 + ln(1) = 1 → **tetap**
- IDF = ln(83.759/1.651) + 1 = 4,93 → **tetap**
- Bobot = 1 × 4,93 = 4,93 → **tetap**
- ~~jumlah = 939,2~~ → **jumlah = 1.351,0**
- ~~akar kuadrat dari 939,2 = 30,65~~ → **akar kuadrat dari 1.351,0 = 36,76**
- ~~rejo = 4,93 / 30,65 = 0,161~~ → **rejo = 4,93 / 36,76 = 0,134**

(Angka ini dihitung dengan cara yang sama persis seperti slide lama; cara itu sudah dicek dan menghasilkan 939,2 / 30,65 / 0,161 untuk pengaturan lama.)

## Slide 14: Classification 1 (Skema Pelatihan)

- ~~Nama desa → TF-IDF n-gram 2–4 huruf → model → tebakan asal daerah~~ → **Nama desa → TF-IDF n-gram 2–5 huruf → model → tebakan asal daerah**
- Pembagian data, dua tingkat target, dan metrik **tetap**.
- Kotak model (parameter hasil tuning, beda per target):

| Kotak | Lama | Baru |
|---|---|---|
| Naive Bayes | ~~alpha = 0,1~~ | **alpha = 0,01 (provinsi), 0,03 (wilayah)** |
| Logistic Regression | ~~C = 5~~, max_iter = 2000, class_weight = balanced | **C = 10 (provinsi), 2 (wilayah)**, max_iter = 2000, class_weight = balanced |
| Linear SVM | ~~C = 0,5~~, class_weight = balanced | **C = 1 (provinsi), 0,25 (wilayah)**, class_weight = balanced |

- Kalimat NB "smoothing kecil karena jumlah n-gram besar" boleh diganti **"alpha dipilih lewat 5-fold cross-validation"**.

## Slide 15: Classification 2 (Hasil Pengujian)

Ganti seluruh tabel (data uji yang sama):

| Target | Model | Accuracy | Macro-F1 | Top-3 |
|---|---|---|---|---|
| Provinsi (38 kelas) | Tebak kelas terbanyak | 0,100 | 0,005 | - |
| | Naive Bayes | **0,444** | **0,357** | 0,664 |
| | Logistic Regression | 0,434 | **0,357** | **0,669** |
| | Linear SVM | 0,432 | 0,352 | 0,636 |
| Wilayah (7 kelas) | Tebak kelas terbanyak | 0,307 | 0,067 | - |
| | Naive Bayes | 0,677 | 0,580 | 0,902 |
| | Logistic Regression | 0,668 | 0,579 | 0,900 |
| | Linear SVM | **0,698** | **0,601** | **0,903** |

(Huruf tebal = terbaik per kolom per target, seperti warna biru di slide lama. NB dan LR seri di macro-F1 provinsi.)

Kartu kanan:
- ~~15× lebih baik dari tebakan acak untuk provinsi (40% vs 2,6%)~~ → **17× lebih baik dari tebakan acak untuk provinsi (43% vs 2,6%)**
- "±90% jawaban benar ada di 3 tebakan teratas untuk wilayah" → **tetap** (0,900–0,903).

Kalimat bawah "Semua model jauh di atas pembanding, dan selisih antar model kecil." → **tetap**.

## Slide 16: Classification 3 (Pemilihan Model)

Kiri, kotak "Target provinsi":
- ~~Naive Bayes: accuracy tertinggi (0,419)~~ → **Naive Bayes: accuracy tertinggi (0,444)**
- ~~Logistic Regression: macro-F1 tertinggi (0,330)~~ → **Naive Bayes dan Logistic Regression: macro-F1 sama (0,357)**
- Kalimat "NB unggul di provinsi besar, LR lebih merata ke semua provinsi" sebaiknya **dihapus**, karena macro-F1 keduanya sekarang sama dan klaim ini belum dicek ulang.

Kotak "Tebak kelas terbanyak (wilayah) Accuracy 0,307 tapi Macro-F1 0,067" → **tetap**.

Kanan, "Aturan Pemilihan", **ini yang paling penting**:
- Teks "Dashboard butuh probabilitas (top-3 provinsi), analisis n-gram butuh koefisien per kelas. Hanya Logistic Regression yang punya keduanya." → **tetap**.
- ~~Jika selisih macro-F1 LR dengan model terbaik < 0,02, Logistic Regression yang dipakai.~~ → **Jika selisih macro-F1 LR dengan model terbaik < 0,02 (rata-rata 5-fold cross-validation di data latih), Logistic Regression yang dipakai.**
- Tabel diganti:

| Target | Terbaik (CV) | Selisih | Dipakai |
|---|---|---|---|
| Provinsi | NB (0,339 ± 0,003) | 0,005 | **LR** |
| Wilayah | SVM (0,583 ± 0,009) | 0,016 | **LR** |

⚠️ Kenapa CV dan bukan data uji: lihat bagian "Persiapan tanya jawab". Di data uji, selisih wilayah adalah 0,022 (sedikit di atas 0,02).

## Slide 17: Classification 4 (N-gram Khas Daerah)

Persentase dihitung dari data, jadi angka untuk n-gram yang sama tidak berubah. Yang berubah adalah **n-gram mana yang masuk 10 besar koefisien**.

| Kartu | Status | Isi baru |
|---|---|---|
| `_ci` Sunda | ✅ tetap | 68% dari 1.578 desa ada di Jawa Barat |
| `eu` Aceh | ✅ tetap | 84% dari 2.092 desa ada di Aceh |
| `_aek` Batak | ✅ tetap | 100% dari 160 desa ada di Sumatera Utara |
| `way_` Lampung | ✅ tetap | 78% dari 101 desa ada di Lampung |
| `_oe` Timor | ✅ tetap | 94% dari 125 desa ada di NTT |
| ~~`bont`~~ Bugis-Makassar | ❌ keluar dari 10 besar | ganti **`pp`**: **76% dari 113 desa ada di Sulawesi Selatan**. Konsonan ganda khas Bugis-Makassar, contoh desa: Leppangeng, Batu Lappa, Borong Rappoa |
| ~~`koto`~~ Minangkabau | ⚠️ berubah bentuk | **`koto_`**: **53% dari 252 desa ada di Sumatera Barat** |
| ~~`ohoi`~~ Maluku | ⚠️ berubah bentuk | **`_ohoi`**: **100% dari 40 desa ada di Maluku** |

Contoh desa untuk `pp` diambil dari data (desa di Sulawesi Selatan).

## Slide 18: Error Analysis 1 (Confusion Matrix)

- **Ganti gambar** dengan `reports/figures/04_confusion_wilayah.png`. Diagonal baru: Sumatera 73, Jawa 73, Bali-NT 47, Kalimantan 52, Sulawesi 67, Maluku 40, Papua 67.
- ~~Kalimantan → Sumatera: 26%~~ → **Kalimantan → Sumatera: 25%**
- ~~Maluku → Papua 19%~~ dan → Sulawesi 15% → **Maluku → Papua 17%** dan → Sulawesi **15%** (tetap)
- ~~DIY → Jawa Tengah 29%~~ → **DIY → Jawa Tengah 33%**
- ~~Banten → Jawa Barat 28%~~ → **Banten → Jawa Barat 30%**

## Slide 19: Error Analysis 2 (Jejak Transmigrasi)

- **Ganti peta** dengan `reports/figures/04_peta_jejak_jawa.png`.
- ~~8,4% vs 4,3%~~ → **8,5% vs 4,4%**
- ~~16,3% Lampung~~ → **16,7% Lampung**, tertinggi di antara tujuan transmigrasi (tetap benar)
- ~~Metro 45,5%, Pringsewu 33,6%, kabupaten/kota tertinggi~~ → **Metro 54,5%, Pringsewu 32,8%**, dan ganti keterangannya menjadi **"tertinggi di Lampung"**. Alasannya, Buleleng (Bali, 35,1%) sekarang berada di urutan kedua secara nasional, di atas Pringsewu.
- Kalimat bawah "Paling pekat di Lampung, daerah kolonisasi pertama..." → di peta baru, Bali (Buleleng) sama pekatnya. Usulan: **"Paling pekat di Lampung, daerah kolonisasi pertama Hindia Belanda di Gedong Tataan (1905), dan di Bali."**
- ~~Catatan: Bali juga tinggi (17,9%)~~ → **Catatan: Bali juga tinggi (22,1%)** karena kedekatan bahasa Jawa-Bali, bukan karena transmigrasi.

## Slide 20–22: Klastering

**Tidak berubah.** Klastering sengaja tetap memakai n-gram 2–4 (alasannya di bagian tanya jawab). Silhouette 0,247 / 0,222, ARI 0,165 / 0,182 / 0,418 / 0,456, tabel isi klaster, dan peta tetap sama.

## Slide 23: Generasi Nama

Generator sekarang memberi hasil yang **sama setiap dijalankan**, setelah bug-nya diperbaiki (lihat `eksperimen_tuning.md` bagian 5.3), sehingga contoh nama berubah.

Tabel orde:

| Orde | Nama baru | Dikenali classifier |
|---|---|---|
| 2 | ~~90,1%~~ **90,6%** | ~~53,1%~~ **55,7%** |
| 3 (dipilih) | ~~86,1%~~ **85,9%** | ~~72,6%~~ **71,1%** |
| 4 | ~~69,1%~~ **69,2%** | ~~76,4%~~ **78,7%** |

Kalimat "Orde 2 kreatif tapi kurang khas, orde 4 khas tapi sering menyalin nama asli." → **tetap benar**.

- **Ganti gambar** dengan `reports/figures/05_generator_dikenali.png`. Urutan baru: Papua 80%, Sulawesi 78%, Maluku 76%, Kalimantan 72%, Jawa 70%, Bali-NT 64%, Sumatera 56%.
- "70,9% dari 350 nama karangan ditebak sesuai wilayah asalnya (acak 14%)" → **tetap 70,9%** (kebetulan sama, tetapi nama-namanya berbeda).

Lima kartu contoh nama. Contoh lama tidak lagi dihasilkan generator, jadi **harus diganti**. Semua contoh baru ditebak benar oleh classifier dengan keyakinan tinggi:

| Lama | Baru | Wilayah | Keyakinan classifier |
|---|---|---|---|
| ~~cipanjaran~~ | **ciliwetan** | Jawa | 0,99 |
| ~~koto makmur~~ | **sinamo keureue** | Sumatera | 0,98 |
| ~~riam kirik~~ | **tumbangguk** | Kalimantan | 0,97 |
| ~~laccimpokan~~ | **bontulawala** | Sulawesi | 0,89 |
| ~~abmisawi~~ | **kogobaimbut** | Papua | 0,98 |

Alternatif lain yang juga bagus: Jawa: *pagenharjo, cilaji*; Sumatera: *hutapauh, siofa julu*; Kalimantan: *pa' berbang aru, longai sepo*; Sulawesi: *galomponro timur, betengnge*; Papua: *yagi, wugum*; Maluku: *aketty, hoor katala*; Bali-NT: *golo rara, oeha*.

## Slide 24: Kesimpulan

1. ~~Dari nama saja, provinsi tertebak 40% (15× acak) dan wilayah besar 65–68%.~~ → **Dari nama saja, provinsi tertebak 43% (17× acak) dan wilayah besar 67–70%.**
2. ~~_ci (Sunda), eu (Aceh), _aek (Batak), way (Lampung), bont (Bugis), _oe (Timor).~~ → **_ci (Sunda), eu (Aceh), _aek (Batak), way (Lampung), pp (Bugis), _oe (Timor).**
3. Klaster (ARI 0,42) → **tetap**.
4. ~~Lampung 16,3%, di Kota Metro 45,5%.~~ → **Lampung 16,7%, di Kota Metro 54,5%.**
5. 70,9% → **tetap**.

## Slide 25: Demo

Dasbor daring (`jejaknama.streamlit.app`) **masih memakai model lama** sampai perubahan di-commit dan di-push ke GitHub. Kalau demo memakai dasbor daring, deploy dulu, atau jalankan dasbor secara lokal. Dasbor lokal sudah dites dengan model baru dan berjalan tanpa error.

Kuis juga berubah:
- **"Asli atau Palsu?"**: 5 nama palsu berganti. Lama: Lamngai Lue, Karates Jaya, Kalo-oko Lapato, Wee Matakang, Long Raya. **Baru: Sinamo Keureue, Cilir, Bulo Kambe, Golo Rara, Longai Sepo.** Nama asli tetap: Bakung Raya, Cikarae Thoyyibah, Rante Pasele, Ile Gerong, Tegal Besar. Kunci jawaban ada di `data/processed/kuis_asli_palsu.csv`.
- **"Manusia vs Mesin"**: 5 desanya **tetap** (Sumengko, Lampanah Baro, Wonua Morini, Wanasaba Daya, Ubiyau), tebakan mesinnya juga tetap, hanya keyakinannya berubah (misalnya Lampanah Baro 0,72 → 0,90, Wonua Morini 0,89 → 0,97). Mesin tetap benar 2 dari 5.

## Slide 26: Research Limitations

Tiga poin yang ada **tetap**. Opsional, tambahan yang jujur:

4. **Model terlalu yakin.** Setelah tuning (`C = 10`), probabilitas model lebih ekstrem, dan kandidat salah kode naik dari 62 ke 148 desa. Probabilitas belum dikalibrasi.

---

## ➕ Usulan slide tambahan

### Pendapatku: hasil tuning **perlu** masuk slide

Alasannya: pertanyaan yang paling kamu khawatirkan ("kenapa 2–4/2–5? kenapa min_df = 2? dasarnya apa?") paling kuat dijawab dengan **satu grafik**. Tanpa slide ini, jawabannya hanya lisan. Dengan slide ini, dosen langsung melihat bahwa parameternya dipilih dengan cara yang benar.

Tapi cukup **1 slide utama + 1 slide cadangan**. Tabel tahap C (15 angka per target) terlalu detail untuk slide utama.

### Slide baru (utama): "Feature Extraction: Pemilihan Parameter"

Letakkan **setelah slide 13 (L2 Normalization), sebelum Classification 1**.

Isi:

- **Kiri (gambar):** `reports/figures/02a_tuning_ngram.png`
- **Kanan (3 kartu):**
  1. **Cara menguji**
     5-fold cross-validation per nama unik, hanya di data latih. Data uji tidak disentuh.
  2. **Aturan memilih**
     Ambil yang paling sederhana di antara yang skornya dalam 1 standard error dari yang terbaik (Hastie dkk., 2009), dengan maksimal 70 ribu fitur agar model ringan untuk dasbor.
  3. **Hasil**
     - n-gram **2–5** (macro-F1 0,316 → 0,330; 2–6 sedikit lebih tinggi tapi 98 ribu fitur)
     - **min_df = 2** (min_df = 1 → 113 ribu fitur; min_df = 3 turun)
     - **sublinear_tf** tidak berpengaruh (selisih 0,0001), dipertahankan sesuai rujukan
- **Bawah (opsional, kecil):** "Rujukan: Treeratpituk & Giles (AAAI 2012), n-gram karakter 2–4 dengan batas kata untuk menebak asal nama."

### Slide cadangan (backup, setelah "Terima Kasih"): "Detail Tuning Parameter Model"

Hanya ditampilkan kalau ditanya.

| Target | Naive Bayes alpha | LR C | SVM C |
|---|---|---|---|
| provinsi | 0,1 → **0,01** | 5 → **10** | 0,5 → **1** |
| wilayah | 0,1 → **0,03** | 5 → **2** | 0,5 → **0,25** |

Plus satu kalimat: "Rentang diperluas kalau nilai terbaik ada di ujung; semua puncak akhirnya di tengah rentang." Plus daftar 4 rujukan: Treeratpituk & Giles 2012, Yang & Pedersen 1997, Manning dkk. 2008, Hastie dkk. 2009.

### Tambahan kecil di slide Classification 2 (opsional)

Tambahkan kolom kecil **"Macro-F1 CV (latih)"** di tabel, berisi 0,339 ± 0,003 / 0,334 ± 0,004 / 0,327 ± 0,004 (provinsi) dan 0,568 ± 0,006 / 0,567 ± 0,007 / 0,583 ± 0,009 (wilayah). Ini menjawab pertanyaan "apakah selisih antarmodel nyata atau kebetulan?". Kalau tabel jadi terlalu padat, angka ini cukup dipindah ke slide Classification 3.

---

## Persiapan tanya jawab

**"Kenapa n-gram 2–5?"**
> Kami uji 2–3 sampai 2–6 dengan 5-fold cross-validation di data latih. Skornya terus naik, tapi kenaikannya mengecil: +0,040, lalu +0,015, lalu +0,008. 2–6 memang sedikit lebih tinggi, tapi fiturnya 98 ribu dan model jadi terlalu besar untuk dasbor, jadi kami batasi 70 ribu fitur. Di dalam batas itu, 2–5 yang terbaik.

**"Dasarnya dari jurnal atau dari tuning?"**
> Dua-duanya. Titik awalnya dari Treeratpituk & Giles (AAAI 2012), yang memakai n-gram karakter 2–4 dengan penanda batas kata untuk menebak asal nama orang. Lalu kami tuning dan ternyata 2–5 sedikit lebih baik untuk nama desa.

**"Kenapa min_df = 2?"**
> Membuang n-gram yang hanya muncul di satu nama, karena n-gram seperti itu tidak bisa digeneralisasi; model cuma menghafal satu desa. Hasil tuning: min_df = 1 hampir dua kali lipat fiturnya dengan kenaikan skor kecil, sedangkan min_df = 3 sudah turun lebih dari 1 standard error. Cara seleksi fitur ini juga didukung Yang & Pedersen (ICML 1997).

**"sublinear_tf itu apa?"**
> Frekuensi n-gram dalam satu nama diganti 1 + ln(frekuensi), supaya n-gram yang muncul dua kali tidak dianggap dua kali lebih penting (Manning dkk., 2008). Di data kami efeknya hampir nol, karena nama desa pendek dan hampir tidak ada n-gram yang berulang dalam satu nama. Hasil tuningnya juga sama persis.

**"Kenapa pemilihan model pakai cross-validation, bukan data uji?"** ⚠️ Siapkan ini.
> Data uji seharusnya hanya untuk melaporkan hasil akhir. Kalau data uji juga dipakai untuk memilih model, angkanya jadi terlalu optimistis, dan itu termasuk kebocoran data. Awalnya kami memilih dengan data uji. Setelah ada hasil cross-validation, kami pindahkan pemilihannya ke CV. Di data uji, SVM unggul 0,022 untuk wilayah; di CV selisihnya 0,016 dengan simpangan sekitar 0,008. Jadi bedanya kecil, dan karena kami butuh probabilitas, kami tetap pakai LR.

(Jujur saja kalau ditanya apakah aturan ini diubah setelah melihat hasil: ya. Alasan metodologisnya tetap kuat.)

**"Kalau SVM lebih bagus untuk wilayah, kenapa tidak pakai SVM?"**
> LinearSVC tidak punya probabilitas, padahal dasbor (top-3 dan persentase), analisis kandidat salah kode (keyakinan ≥ 0,9), dan generator/kuis semuanya butuh probabilitas. Selisihnya juga kecil di CV.

**"Kenapa klastering tetap pakai 2–4?"**
> Tuning memakai macro-F1 klasifikasi, yang butuh label provinsi. Klastering tidak boleh memakai label, jadi tidak ada ukuran yang sah untuk men-tuning vectorizer-nya. Kami pakai 2–4 sesuai rujukan.

**"Akurasinya naik dari 40% ke 43%, apakah karena data uji ikut dipakai?"**
> Tidak. Semua tuning hanya di data latih, dan data ujinya tetap 16.384 desa yang sama. Pemisahan per nama unik juga tetap, jadi tidak ada nama yang bocor.
