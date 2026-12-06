# Evaluasi

Pemilik: Detektif. Hanya angka yang benar-benar diukur yang ditulis di sini.

## Situs uji

Diukur 6 Desember 2026 dengan `python -m scripts.evaluasi_situs_uji` saat situs uji hidup di `127.0.0.1:5050`. "Ditandai" berarti label `hampir_pasti` atau `perlu_dicek`.

| | Ditandai | Tidak ditandai |
| --- | --- | --- |
| 30 halaman bertrik | 30 (TP) | 0 (FN) |
| 30 halaman jujur | 0 (FP) | 30 (TN) |

Precision 100% dan recall 100%. Halaman bertrik terdiri dari lima jenis (`cloak-ua`, `cloak-samaran`, `cloak-referer`, `tersembunyi`, `terbuka`), dan halaman jujur dari tiga jenis (`normal`, `dinamis`, `edukasi`). Halaman sejenis hampir sama isinya, jadi ini membuktikan setiap aturan bekerja, bukan akurasi di situs asli.

## Situs asli

Scan pertama dijalankan 6 Desember 2026 ke `data/asli.db` putaran 1 (tidak di-commit). Skor dan label dari detektor sudah ada, tetapi verifikasi manusia belum, jadi precision belum bisa dihitung.

### Cara memilih URL

- 150 URL disiapkan Penjelajah: 50 dicurigai dari hasil pencarian dan 100 dianggap bersih. Keduanya dugaan, bukan label.
- Sampel bersifat nasional, dipilih lewat pencarian, dan tidak seimbang. Hasilnya tidak bisa dipakai untuk memperkirakan berapa banyak situs lembaga yang disusupi.
- Daftar itu berisi halaman depan. Crawler menambah paling banyak 20 halaman per situs dari `sitemap.xml` dan link internal, tetapi halaman judol di luar itu tetap bisa terlewat, sehingga situs yang disusupi bisa tampak bersih.

### Cara memberi label

1. Scan 5–10 URL dulu, lalu jalankan `nilai` dan periksa galatnya sebelum melanjutkan.
2. Jalankan `ekspor-label`. Hasilnya satu baris per URL dan persona (`browser`, `googlebot`).
3. Manusia mengisi `judol` atau `aman` berdasarkan teks baris itu saja, tanpa melihat skor atau asal daftarnya. Artikel yang membahas bahaya judi berlabel `aman`.
4. Baris yang meragukan dibahas dua anggota. Kalau tetap meragukan, labelnya dikosongkan dan jumlahnya dilaporkan.

### Cara menghitung

- **Teks:** `latih` membandingkan metode kata kunci dan model pada baris berlabel yang sama. Model diuji per domain (GroupKFold, maksimal 5 lipatan). Subdomain dihitung sebagai domain berbeda, jadi beberapa host milik lembaga yang sama bisa terbagi ke data latih dan uji.
- **URL:** detektor dinilai terpisah. Sebuah URL "ditandai" kalau labelnya `hampir_pasti` atau `perlu_dicek`, lalu dibandingkan dengan verifikasi manusia. URL `tidak_bisa_dicek` dilaporkan jumlahnya dan tidak dihitung sebagai aman.
- Recall hanya berlaku untuk URL yang diperiksa manusia, termasuk yang tidak ditandai.

### Hasil

| Ukuran | Nilai |
| --- | --- |
| Situs dipindai | 150 situs dari 150 URL masukan; crawler ikut membuka 1.594 halaman di 205 host |
| Lama scan | sekitar 8,5 menit (batch 10 situs lalu 140 situs), jeda 1 detik per domain |
| Label per situs (label terberat di antara halamannya) | 11 `hampir_pasti`, 8 `perlu_dicek`, 66 `aman`, 65 `tidak_bisa_dicek` |
| Label per halaman | 75 `hampir_pasti`, 56 `perlu_dicek`, 1.232 `aman`, 231 `tidak_bisa_dicek` |
| Penyebab URL masukan tidak bisa dicek (65) | 17 ditolak 403 untuk semua persona, 16 domain tidak ditemukan di DNS, 6 galat koneksi, 6 timeout, 3 dilarang `robots.txt`, 3 Googlebot ditolak sementara browser diterima, sisanya galat server atau isi yang tidak bisa dibandingkan |
| Precision per situs | menunggu verifikasi manusia |
| Recall | tidak diukur: situs yang tidak ditandai belum diperiksa manusia |
| Kata kunci vs model, per baris teks | belum diukur: belum ada baris berlabel |

### Alarm palsu

Menunggu verifikasi manusia.

| Host (disamarkan) | Skor | Penyebab | Tindakan |
| --- | --- | --- | --- |

### Kandidat yang lolos

Belum diperiksa: situs yang tidak ditandai belum dibuka manusia.

| Host (disamarkan) | Yang dilihat manusia | Kenapa lolos |
| --- | --- | --- |

Host asli tidak ditulis di sini karena repo ini publik.
