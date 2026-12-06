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

**Belum diukur.** Belum ada hasil scan yang dilabeli manusia.

### Cara memilih URL

- 150 URL disiapkan Penjelajah: 50 dicurigai dari hasil pencarian dan 100 dianggap bersih. Keduanya dugaan, bukan label.
- Sampel bersifat nasional, dipilih lewat pencarian, dan tidak seimbang. Hasilnya tidak bisa dipakai untuk memperkirakan berapa banyak situs lembaga yang disusupi.
- Daftar itu berisi halaman depan. Halaman judol sering ada di path dalam, sehingga situs yang disusupi bisa tampak bersih.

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
| URL dipindai | belum diukur |
| URL tidak bisa dicek | belum diukur |
| Precision dan recall per URL | belum diukur |
| Kata kunci vs model, per baris teks | belum diukur |

### Alarm palsu

Belum ada data.

| Host (disamarkan) | Skor | Penyebab | Tindakan |
| --- | --- | --- | --- |

### Kandidat yang lolos

Belum ada data.

| Host (disamarkan) | Yang dilihat manusia | Kenapa lolos |
| --- | --- | --- |

Host asli tidak ditulis di sini karena repo ini publik.
