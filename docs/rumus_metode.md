# Rumus Setiap Metode

Dokumen ini merangkum rumus yang **benar-benar dihitung oleh scikit-learn** untuk setiap metode yang dipakai di proyek, beserta parameter yang dipakai di notebook.

Versi scikit-learn: 1.9.1 (`requirements.txt`).

Notasi umum:

| Simbol | Arti |
| --- | --- |
| $N$ | jumlah dokumen (nama desa) |
| $K$ | jumlah kelas (38 provinsi atau 7 wilayah) |
| $V$ | ukuran vocab (jumlah n-gram unik setelah `min_df`) |
| $\mathbf{x}$ | vektor TF-IDF satu nama desa (panjang $V$) |
| $y$ | label sebenarnya |

---

## 1. Representasi teks: `TfidfVectorizer`

Dipakai di notebook 02, 03, 04. Parameter klasifikasi (notebook 02 dan 04) adalah hasil tuning di notebook 02a. Klastering (notebook 03) sengaja tetap memakai n-gram 2 sampai 4, karena tuning memakai label provinsi sebagai ukuran, sedangkan klastering tidak boleh memakai label.

```python
# klasifikasi (notebook 02, 04) dan model di models/
TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)
# klastering (notebook 03)
TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=2, sublinear_tf=True)
# default yang ikut terpakai: norm="l2", use_idf=True, smooth_idf=True
```

### 1.1 Tokenisasi `char_wb`

Setiap kata diberi spasi di depan dan di belakang, lalu dipotong menjadi n-gram 2 sampai 5 huruf (2 sampai 4 di notebook 03). N-gram tidak melewati batas kata.

```text
"cibodas" → " c" "ci" "ib" ... "s "  " ci" "cib" ... "as "  " cib" ... "das "
```

### 1.2 Filter `min_df`

N-gram $t$ disimpan di vocab hanya jika

$$
\text{df}(t) \ge 2
$$

dengan $\text{df}(t)$ = jumlah nama desa yang mengandung $t$.

Pada seluruh data:

| Rentang | Sebelum filter | Setelah `min_df=2` |
| --- | --- | --- |
| 2 sampai 5 (klasifikasi) | 126.613 | **70.476** |
| 2 sampai 4 (klastering) | 39.676 | **28.004** |

Model di notebook 02 dilatih ulang di seluruh data sehingga vocab-nya 70.476. Saat tuning dan pengujian (hanya data latih), vocab-nya 61.946.

### 1.3 TF (dengan `sublinear_tf=True`)

$$
\text{tf}(t, d) =
\begin{cases}
1 + \ln(\text{count}(t, d)) & \text{jika count} > 0 \\
0 & \text{jika count} = 0
\end{cases}
$$

### 1.4 IDF (dengan `smooth_idf=True`)

$$
\text{idf}(t) = \ln\frac{1 + N}{1 + \text{df}(t)} + 1
$$

- Angka $1$ di dalam pecahan menghindari pembagian dengan nol.
- Angka $+1$ di luar membuat n-gram yang muncul di semua dokumen tetap berbobot, tidak nol.

### 1.5 Bobot dan normalisasi L2

$$
w(t, d) = \text{tf}(t, d) \cdot \text{idf}(t)
\qquad
\mathbf{x}_d = \frac{\mathbf{w}_d}{\lVert \mathbf{w}_d \rVert_2} = \frac{\mathbf{w}_d}{\sqrt{\sum_t w(t,d)^2}}
$$

Setelah normalisasi, setiap vektor nama panjangnya 1, sehingga nama panjang dan pendek bisa dibandingkan secara adil.

---

## 2. Pembagian data

### 2.1 `GroupShuffleSplit` (notebook 02)

```python
GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
gss.split(df, groups=df["nama_bersih"])
```

Yang diacak adalah **grup** (nama unik), bukan baris. 20% nama unik masuk data uji, dan semua desa yang bernama sama ikut ke sisi yang sama:

$$
G_{\text{uji}} \subset G,\quad |G_{\text{uji}}| = \lceil 0{,}2 \cdot |G| \rceil,
\qquad
\text{desa } i \in \text{uji} \iff \text{nama}_i \in G_{\text{uji}}
$$

Hasilnya 67.374 baris latih dan 16.384 baris uji. Proporsinya tidak tepat 80:20 karena yang dihitung 20% **nama**, bukan 20% baris.

### 2.2 `GroupKFold` (notebook 02a dan 04)

```python
GroupKFold(n_splits=5, shuffle=True, random_state=SEED)
```

Grup (nama unik) dibagi ke 5 lipatan. Setiap lipatan bergiliran menjadi data uji, sehingga **setiap desa mendapat tepat satu prediksi** dari model yang tidak pernah melihat namanya.

---

## 3. Klasifikasi

### 3.1 `MultinomialNB(alpha=...)`

Nilai hasil tuning: $lpha = 0{,}01$ (provinsi) dan $lpha = 0{,}03$ (wilayah).

**Prior kelas** (dari jumlah sampel, karena `fit_prior=True`):

$$
P(c) = \frac{N_c}{N}
$$

**Likelihood n-gram** dengan smoothing alpha:

$$
\hat\theta_{c,t} = \frac{F_{c,t} + \alpha}{F_c + \alpha V},
\qquad F_{c,t} = \sum_{i:\, y_i = c} x_{i,t},\quad F_c = \sum_t F_{c,t}
$$

$F_{c,t}$ adalah total bobot TF-IDF n-gram $t$ di semua nama kelas $c$. Rumus aslinya memakai hitungan, tapi di sini yang dimasukkan bobot TF-IDF.

**Prediksi** (dalam bentuk log supaya tidak underflow):

$$
\hat y = \arg\max_c \Big[\ln P(c) + \sum_{t} x_t \ln \hat\theta_{c,t}\Big]
$$

**Probabilitas** (`predict_proba`) diperoleh dengan menormalisasi skor log di atas (softmax):

$$
P(c \mid \mathbf{x}) = \frac{\exp(s_c)}{\sum_{k} \exp(s_k)},
\qquad s_c = \ln P(c) + \sum_t x_t \ln \hat\theta_{c,t}
$$

### 3.2 `LogisticRegression(C=..., max_iter=2000, class_weight="balanced")`

Nilai hasil tuning: $C = 10$ (provinsi) dan $C = 2$ (wilayah). Ini model akhir untuk kedua target.

Untuk data multikelas, solver default `lbfgs` memakai **regresi logistik multinomial (softmax)**.

**Model:**

$$
P(y = k \mid \mathbf{x}) = \frac{\exp(\mathbf{w}_k^\top \mathbf{x} + b_k)}{\sum_{j=1}^{K} \exp(\mathbf{w}_j^\top \mathbf{x} + b_j)}
$$

**Fungsi yang diminimalkan** (cross-entropy berbobot + regularisasi L2):

$$
\min_{W, \mathbf{b}} \;
\frac{1}{2}\sum_{k=1}^{K} \lVert \mathbf{w}_k \rVert_2^2
\;-\; C \sum_{i=1}^{N} s_{y_i} \ln P(y_i \mid \mathbf{x}_i)
$$

- $C$: makin besar $C$, makin lemah regularisasi (model lebih bebas mengikuti data latih). $C = 10$ untuk provinsi berarti regularisasinya cukup lemah, sehingga probabilitasnya cenderung lebih yakin.
- $s_{y_i}$: bobot kelas dari `class_weight="balanced"` (lihat 3.4).
- `max_iter=2000`: batas iterasi L-BFGS.

**Prediksi:** $\hat y = \arg\max_k P(y = k \mid \mathbf{x})$.

Koefisien $w_{k,t}$ dapat dibaca langsung: nilai positif besar berarti n-gram $t$ menjadi ciri khas kelas $k$. Inilah sumber tabel "n-gram khas daerah".

### 3.3 `LinearSVC(C=..., class_weight="balanced")`

Nilai hasil tuning: $C = 1$ (provinsi) dan $C = 0{,}25$ (wilayah).

Default: `loss="squared_hinge"`, `penalty="l2"`, multikelas dengan **one-vs-rest**, sehingga ada $K$ classifier biner.

Untuk setiap kelas $k$, label diubah menjadi $y_i^{(k)} = +1$ jika $y_i = k$ dan $-1$ jika bukan, lalu diminimalkan:

$$
\min_{\mathbf{w}_k, b_k} \;
\frac{1}{2}\lVert \mathbf{w}_k \rVert_2^2
\;+\; C \sum_{i=1}^{N} s_{y_i} \,\Big[\max\big(0,\; 1 - y_i^{(k)} (\mathbf{w}_k^\top \mathbf{x}_i + b_k)\big)\Big]^2
$$

- $C = 1$ dan $0{,}25$: regularisasi lebih kuat daripada LR untuk target yang sama.
- Catatan liblinear: intercept $b_k$ ikut diregularisasi (melalui `intercept_scaling=1`).

**Prediksi:**

$$
\hat y = \arg\max_k \big(\mathbf{w}_k^\top \mathbf{x} + b_k\big)
$$

LinearSVC **tidak punya** `predict_proba`, sehingga top-3 untuk SVM dihitung dari `decision_function` (skor $\mathbf{w}_k^\top \mathbf{x} + b_k$).

### 3.4 Bobot kelas `class_weight="balanced"`

$$
s_c = \frac{N}{K \cdot N_c}
$$

Kelas kecil (misalnya DKI Jakarta) mendapat bobot besar, dan kelas besar (misalnya Jawa Tengah) mendapat bobot kecil. Jadi kesalahan pada provinsi kecil "dihukum" lebih berat. MultinomialNB tidak punya parameter ini.

---

## 4. Evaluasi klasifikasi

Untuk setiap kelas $c$: $TP_c$ (benar ditebak $c$), $FP_c$ (salah ditebak $c$), $FN_c$ (sebenarnya $c$ tapi ditebak lain).

### 4.1 `accuracy_score`

$$
\text{Accuracy} = \frac{1}{N}\sum_{i=1}^{N} \mathbb{1}[\hat y_i = y_i]
$$

### 4.2 `f1_score(average="macro")`

$$
\text{Precision}_c = \frac{TP_c}{TP_c + FP_c},
\qquad
\text{Recall}_c = \frac{TP_c}{TP_c + FN_c}
$$

$$
F1_c = \frac{2 \cdot \text{Precision}_c \cdot \text{Recall}_c}{\text{Precision}_c + \text{Recall}_c}
$$

$$
\text{Macro-F1} = \frac{1}{K}\sum_{c=1}^{K} F1_c
$$

Setiap kelas berbobot sama, berapa pun jumlah desanya. Karena itu macro-F1 dipakai sebagai metrik utama: kelas tidak seimbang, dan provinsi kecil tidak boleh "tenggelam".

### 4.3 Top-3 accuracy (fungsi `skor_top3` buatan sendiri)

$$
\text{Top-3} = \frac{1}{N}\sum_{i=1}^{N} \mathbb{1}\big[y_i \in \text{3 kelas dengan skor tertinggi untuk } \mathbf{x}_i\big]
$$

Skornya diambil dari `predict_proba` (NB, LR) atau `decision_function` (SVM).

### 4.4 `confusion_matrix` (notebook 04)

$$
M_{a,b} = \big|\{\, i : y_i = a,\; \hat y_i = b \,\}\big|
$$

Baris adalah label asli dan kolom adalah tebakan. Diagonal berisi tebakan benar.

### 4.5 Aturan pemilihan model (dari notebook 02)

$$
\text{pilih LR jika } \; \text{F1}_{\max} - \text{F1}_{\text{LR}} \le 0{,}02
$$

LR diutamakan karena menghasilkan probabilitas dan koefisien per kelas yang bisa dijelaskan.

---

## 5. Klastering kabupaten (notebook 03)

### 5.1 Vektor kabupaten

TF-IDF desa dirata-rata per kabupaten, lalu dinormalisasi L2 (`sklearn.preprocessing.normalize`):

$$
\mathbf{v}_r = \frac{\bar{\mathbf{x}}_r}{\lVert \bar{\mathbf{x}}_r \rVert_2},
\qquad
\bar{\mathbf{x}}_r = \frac{1}{n_r}\sum_{i \in r} \mathbf{x}_i
$$

Hasilnya matriks $514 \times 28.004$.

### 5.2 `TruncatedSVD(n_components=20)`

Matriks kabupaten $\mathbf{V}$ didekati dengan dekomposisi nilai singular terpotong:

$$
\mathbf{V} \approx \mathbf{U}_k \boldsymbol{\Sigma}_k \mathbf{Q}_k^\top,
\qquad k = 20
$$

Pada data ini, 20 komponen mewakili 38,9% variansi (`svd.explained_variance_ratio_.sum()`).

Koordinat baru setiap kabupaten (`fit_transform`):

$$
\mathbf{Z} = \mathbf{V}\mathbf{Q}_k = \mathbf{U}_k \boldsymbol{\Sigma}_k
$$

Setelah itu setiap baris $\mathbf{Z}$ dinormalisasi L2 lagi. Dengan begitu, jarak Euclid antar-kabupaten sebanding dengan jarak kosinus:

$$
\lVert \mathbf{a} - \mathbf{b} \rVert_2^2 = 2\,(1 - \cos(\mathbf{a}, \mathbf{b})) \quad \text{jika } \lVert\mathbf{a}\rVert = \lVert\mathbf{b}\rVert = 1
$$

### 5.3 `KMeans(n_clusters=k, n_init=20)`

Mencari $k$ pusat klaster yang meminimalkan **inertia** (jumlah kuadrat jarak ke pusat):

$$
\min_{C_1,\dots,C_k} \sum_{j=1}^{k} \sum_{\mathbf{z} \in C_j} \lVert \mathbf{z} - \boldsymbol{\mu}_j \rVert_2^2,
\qquad
\boldsymbol{\mu}_j = \frac{1}{|C_j|}\sum_{\mathbf{z} \in C_j} \mathbf{z}
$$

Algoritma Lloyd mengulang dua langkah sampai stabil:

1. **Assign:** setiap titik masuk ke pusat terdekat, $\arg\min_j \lVert \mathbf{z} - \boldsymbol{\mu}_j \rVert$.
2. **Update:** pusat dihitung ulang sebagai rata-rata anggotanya.

Inisialisasi memakai k-means++. Proses diulang 20 kali (`n_init=20`), dan hasil dengan inertia terkecil yang dipakai.

### 5.4 `AgglomerativeClustering(n_clusters=k, linkage="ward")`

Mulai dari setiap kabupaten sebagai klaster sendiri. Di setiap langkah, dua klaster $A, B$ digabung jika kenaikan total jumlah kuadrat jaraknya paling kecil:

$$
\Delta(A, B) = \frac{|A|\,|B|}{|A| + |B|}\,\lVert \boldsymbol{\mu}_A - \boldsymbol{\mu}_B \rVert_2^2
$$

Penggabungan berhenti saat tersisa $k$ klaster.

### 5.5 `silhouette_score` (jarak Euclid)

Untuk setiap titik $i$:

$$
a(i) = \text{rata-rata jarak } i \text{ ke anggota klasternya sendiri}
$$

$$
b(i) = \min_{C \ne C_i} \text{rata-rata jarak } i \text{ ke anggota klaster } C
$$

$$
s(i) = \frac{b(i) - a(i)}{\max\{a(i),\, b(i)\}},
\qquad
\text{Silhouette} = \frac{1}{n}\sum_i s(i)
$$

Rentangnya $-1$ sampai $1$. Makin tinggi, makin rapat klasternya dan makin jelas terpisah dari klaster lain.

Hasil di $k=7$: K-Means 0,247, Ward 0,222.

### 5.6 `adjusted_rand_score`

Membandingkan label klaster dengan label resmi (provinsi atau wilayah) menggunakan tabel kontingensi $n_{ij}$, yaitu jumlah kabupaten yang berada di klaster $i$ dan wilayah $j$. Notasi: $a_i = \sum_j n_{ij}$, $b_j = \sum_i n_{ij}$, dan $n$ = jumlah kabupaten.

$$
\text{ARI} =
\frac{\sum_{ij}\binom{n_{ij}}{2} - \Big[\sum_i \binom{a_i}{2}\sum_j \binom{b_j}{2}\Big] \big/ \binom{n}{2}}
{\frac{1}{2}\Big[\sum_i \binom{a_i}{2} + \sum_j \binom{b_j}{2}\Big] - \Big[\sum_i \binom{a_i}{2}\sum_j \binom{b_j}{2}\Big] \big/ \binom{n}{2}}
$$

- ARI = 1: klaster persis sama dengan pembagian resmi.
- ARI ≈ 0: kecocokannya setara pembagian acak.

Hasil di $k=7$:

| | K-Means | Ward |
| --- | --- | --- |
| ARI vs wilayah | 0,418 | 0,456 |
| ARI vs provinsi | 0,165 | 0,182 |

---

## 6. Generator nama: rantai Markov

Bagian ini **bukan scikit-learn**. Kodenya ditulis sendiri di `src/generator.py`, tapi rumusnya dicantumkan supaya lengkap.

Setiap nama (unik) diberi penanda awal `^` sebanyak orde dan penanda akhir `$`, contohnya `^^^cibodas$`. Peluang huruf berikutnya bergantung pada $m$ huruf sebelumnya (orde $m = 3$):

$$
P(h \mid \text{konteks}) = \frac{\text{count}(\text{konteks}, h)}{\sum_{h'} \text{count}(\text{konteks}, h')}
$$

Contoh: setelah konteks `rej`, huruf `o` hampir selalu muncul.

Nama dibangun huruf demi huruf dengan mengambil sampel dari peluang di atas sampai muncul `$`. Nama hasil dibuang jika:

- panjangnya di luar 4–24 huruf, atau
- nama itu sudah ada di data asli.
