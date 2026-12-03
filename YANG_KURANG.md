# Yang Masih Kurang dari Notebook

Daftar hal yang belum ada di notebook 01–05. Tuning parameter sudah dikerjakan di notebook 02a, dan semua angka di dokumen ini sudah memakai hasil setelah tuning (diperbarui 3 Desember 2026). Poin yang sudah beres ditandai **✅ Selesai**.

Urutan: dari yang paling berpengaruh ke kesimpulan, sampai yang sekadar kerapian.

---

## A. Evaluasi klasifikasi (notebook 02)

### 1. Hanya satu kali split, tanpa ukuran variasi ✅ Selesai

Notebook 02a menjalankan 5-fold `GroupKFold` per nama unik di data latih, dan notebook 02 sekarang memilih model dari macro-F1 rata-rata ± standar deviasi (`reports/tuning_pilihan.csv`):

| Target | Terbaik (CV) | LR (CV) | Selisih |
| --- | --- | --- | --- |
| provinsi | NB 0,339 ± 0,003 | 0,334 ± 0,004 | 0,005 |
| wilayah | SVM 0,583 ± 0,009 | 0,567 ± 0,007 | 0,016 |

Kedua selisih berada di sekitar 1–2 standar deviasi, jadi pemilihan LR bisa dipertahankan.

### 2. Tidak ada skor per kelas

Macro-F1 adalah rata-rata dari 38 skor F1, tapi skor per provinsinya tidak pernah ditampilkan.

**Saran:** tambahkan `classification_report(y_uji, pred)` atau grafik F1 per provinsi. Dari situ terlihat provinsi mana yang mudah ditebak (misalnya Aceh, Jawa Barat) dan mana yang hampir mustahil (misalnya DKI Jakarta, provinsi pemekaran Papua).

### 3. Batas atas akurasi tidak dihitung

Satu nama bisa dipakai di banyak provinsi (misalnya "sidomulyo" ada di 98 desa). Untuk nama seperti itu, model tidak mungkin selalu benar.

**Saran:** hitung akurasi maksimum teoretis, yaitu kalau setiap nama selalu ditebak sebagai provinsi yang paling sering memakai nama itu. Angka ini memberi konteks: akurasi 0,43 itu buruk, atau sudah dekat batasnya?

### 4. Probabilitas belum dicek kalibrasinya

Dashboard, notebook 04 (syarat keyakinan ≥ 0,9) dan notebook 05 (kolom `keyakinan`, kuis) memakai `predict_proba`. Belum dicek apakah "84%" memang benar sekitar 84% dari waktu.

**Saran:** `sklearn.calibration.calibration_curve` atau reliability diagram, ditambah `log_loss` sebagai angka ringkasan.

### 5. Dugaan soal prior Naive Bayes belum diuji

Sebelum tuning, NB punya accuracy tertinggi untuk provinsi (0,419) tapi macro-F1 lebih rendah dari LR (0,304 vs 0,330). Setelah tuning (alpha 0,01), selisih macro-F1 itu hilang (keduanya 0,357), tetapi accuracy NB tetap tertinggi (0,444 vs 0,434). Dugaan bahwa prior membuat NB condong ke provinsi yang desanya banyak masih belum diuji.

**Saran:** latih ulang dengan `MultinomialNB(alpha=0.01, fit_prior=False)`, lalu bandingkan accuracy dan macro-F1-nya.

---

## B. Alasan pemilihan model (notebook 02 bagian 4)

### 6. Kalimat "hanya LR yang memenuhi keduanya" kurang tepat ✅ Selesai di notebook 02

Notebook 02 sudah diperbaiki: syarat yang menentukan adalah probabilitas, dan SVM juga punya koefisien. **Yang belum:** slide 16 presentasi dan `docs/koreksi_presentasi_lengkap.md` masih menulis "Hanya Logistic Regression yang punya keduanya".

Notebook 02 memilih LR karena butuh (1) probabilitas dan (2) koefisien per kelas. Dua hal yang perlu diluruskan:

- **LinearSVC juga punya `coef_` per kelas**, jadi n-gram khas tetap bisa dibaca dari SVM.
- **SVM bisa diberi probabilitas** lewat `CalibratedClassifierCV(LinearSVC(...), method="sigmoid")` (Platt scaling). Yang benar: hanya LR yang punya probabilitas **secara bawaan**, dalam satu model.

Kebutuhan probabilitas juga bukan hanya untuk dashboard. Probabilitas dipakai di:

| Tempat | Pemakaian |
| --- | --- |
| Notebook 02 bagian 6 | contoh tebakan dengan persentase 3 teratas |
| Notebook 04 bagian 5 | kandidat salah kode wilayah: keyakinan ≥ 0,9 |
| Notebook 05 | menilai nama karangan (`keyakinan`), memilih nama kuis, `keyakinan_mesin` |

**Saran:**

- Perbaiki kalimat di notebook 02 menjadi: "SVM sedikit lebih tinggi untuk wilayah, tapi LR memberi probabilitas dan koefisien secara langsung dalam satu model, dengan selisih skor yang kecil."
- Opsional: jalankan `CalibratedClassifierCV` + LinearSVC di split yang sama, lalu bandingkan macro-F1 dan `log_loss` dengan LR.

---

## C. Klaim analisis (notebook 03, 04, 05)

### 7. Temuan transmigrasi tanpa uji statistik

8,5% (provinsi tujuan transmigrasi) vs 4,4% (provinsi lain) terlihat jauh, tapi signifikansinya belum diuji.

**Saran:** uji chi-square (`scipy.stats.chi2_contingency`) atau selang kepercayaan untuk selisih dua proporsi.

### 8. Kestabilan klaster belum dicek

Notebook 03 sudah menguji kepekaan terhadap jumlah dimensi SVD. Yang belum:

- apakah klaster tetap sama kalau `random_state` diganti, atau kabupaten di-bootstrap (bandingkan dengan ARI antar-run);
- alasan memilih k = 7 sebagian karena jumlah wilayah resmi juga 7. Ini sedikit melingkar kalau ARI vs wilayah kemudian dipakai sebagai bukti. Sebaiknya disebut terang di laporan, atau tampilkan juga hasil k = 13 (puncak silhouette).

### 9. Evaluasi generator agak melingkar

- Nama karangan dinilai oleh classifier yang dilatih dari data yang **sama** dengan generatornya. Notebook 05 sudah menyebutnya, tapi belum ada penilai independen.
- "Persen baru" hanya mengecek kecocokan persis. Nama yang beda satu huruf dari nama asli tetap dihitung baru.

**Saran:**

- hitung jarak edit (Levenshtein, atau `difflib.SequenceMatcher`) ke nama asli terdekat;
- pakai hasil kuis "Asli atau Palsu?" saat presentasi sebagai penilaian manusia.

---

## D. Kerapian dan konsistensi

### 10. Angka yang tidak sinkron

| Lokasi | Tertulis | Seharusnya |
| --- | --- | --- |
| ~~Notebook 03 bagian 2~~ ✅ | "sekitar 25 ribu n-gram" | sudah diganti 28 ribu |
| ~~`docs/panduan_presentasi.md`~~ ✅ | angka sebelum tuning, generator 71,7%, contoh nama lama | sudah diperbarui ke angka setelah tuning |
| Slide Research Limitations (PDF asli) | Bali dekat dengan Jawa | peta klaster menempatkan Bali sebagian besar di klaster Melayu |
| `docs/panduan_presentasi.md` | Gedong Tataan (1905) | belum ada di output notebook. Perlu sumber, atau dihapus |

### 11. Dasar pembagian 7 wilayah tidak dicantumkan

`src/regions.py` membagi 38 provinsi ke 7 wilayah tanpa menyebut sumbernya.

**Saran:** tulis di docstring dan laporan bahwa pembagian ini mengikuti kelompok pulau besar yang umum dipakai (Sumatera, Jawa, Bali-Nusa Tenggara, Kalimantan, Sulawesi, Maluku, Papua), lengkap dengan rujukannya.

### 12. Perubahan notebook 02 belum di-commit ✅ Selesai

Notebook 02 sudah di-commit bersama hasil tuning, dan `models/` sesuai dengan isinya (n-gram 2–5, LR `C=10` provinsi dan `C=2` wilayah).

---

## Prioritas kalau waktu terbatas

1. ~~**No. 1** (CV 5 lipatan ± std)~~ ✅ selesai lewat tuning.
2. **No. 6** (kalimat alasan LR): notebook sudah, tinggal slide 16.
3. **No. 2** (skor per provinsi): satu baris kode.
4. **No. 10** (angka tidak sinkron): sisa dua baris, Bali di slide dan sumber Gedong Tataan.
5. **No. 7** (uji chi-square transmigrasi): satu sel, membuat temuan utama lebih kuat.
6. **No. 4** (kalibrasi probabilitas): makin penting setelah tuning, karena model `C=10` lebih yakin dan kandidat salah kode naik dari 62 ke 148.
