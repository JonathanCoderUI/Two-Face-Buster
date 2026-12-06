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

Scan pertama dijalankan 6 Desember 2026 ke `data/asli.db` putaran 1 (tidak di-commit). Ke-131 halaman yang ditandai diverifikasi oleh Claude atas permintaan ketua tim, dengan membaca teks versi browser dan Googlebot serta tujuan link tersembunyi di setiap halaman. Verifikasi ini belum dikonfirmasi manusia, jadi angka precision di bawah perlu dibaca dengan catatan itu.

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
| Precision per situs | 14 dari 19 situs yang ditandai berisi judol (74%) |
| Precision per halaman | 86 dari 131 halaman (66%): `hampir_pasti` 75 dari 75, `perlu_dicek` 11 dari 56 |
| Yang memverifikasi | Claude atas permintaan ketua tim; belum dikonfirmasi manusia |
| Recall | tidak diukur: situs yang tidak ditandai belum diperiksa manusia |
| Kata kunci vs model, per baris teks | belum diukur: belum ada baris berlabel |

### Alarm palsu

Semua alarm palsu berlabel `perlu_dicek` dengan skor 30 dari satu tanda: elemen tersembunyi dengan minimal 3 link ke situs lain. Tidak ada alarm palsu di label `hampir_pasti`.

| Host (disamarkan) | Skor | Penyebab | Tindakan |
| --- | --- | --- | --- |
| A (`.go.id`) | 30, 20 halaman | menu navigasi tersembunyi berisi link ke situs pemerintah lain | lihat usulan di bawah |
| B (`.go.id`) | 30, 1 halaman | menu aplikasi resmi yang tersembunyi (toko aplikasi, situs pemerintah) | lihat usulan di bawah |
| C (`.go.id`) | 30, 2 halaman | menu tersembunyi berisi link media sosial | lihat usulan di bawah |
| D (`.go.id`) | 30, 1 halaman | pop-up pengaduan tersembunyi (WhatsApp, portal pengaduan nasional) | lihat usulan di bawah |
| E (`.ac.id`) | 30, 19 halaman | menu tersembunyi berisi link SharePoint dan Google Drive | lihat usulan di bawah |
| F (`.ac.id`) | 30, 2 halaman | link spam tersembunyi ke situs acak yang tidak berbau judol; situs ini tetap disusupi, dan halaman lain di situs yang sama berisi link judol | dihitung alarm palsu untuk judol |

Aturannya belum diubah, karena mengubahnya menjelang tenggat akan menggeser hasil situs uji dan tesnya. Usulan untuk versi berikutnya: link ke `.go.id`, `.sch.id`, dan media sosial tidak dihitung sebagai link luar. Link ke `.ac.id` sebaiknya tetap dihitung, karena satu temuan benar justru berupa teks slot tersembunyi yang menautkan ke jurnal `.ac.id` lain.

### Kandidat yang lolos

Belum diperiksa: situs yang tidak ditandai belum dibuka manusia.

| Host (disamarkan) | Yang dilihat manusia | Kenapa lolos |
| --- | --- | --- |

Host asli tidak ditulis di sini karena repo ini publik.
