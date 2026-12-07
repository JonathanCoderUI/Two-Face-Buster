# Two-Face Buster (Situs Siluman)

## Masalah

Situs lembaga (`.sch.id`, `.ac.id`, `.go.id`) bisa disusupi konten judi online yang hanya ditunjukkan kepada Googlebot atau pengunjung dari hasil pencarian Google. Teknik ini disebut *cloaking*. Pengelola yang membuka situsnya langsung melihat halaman yang normal, sehingga penyusupan sulit disadari. Two-Face Buster mengunjungi setiap URL sebagai tiga persona, membandingkan hasilnya, lalu memberi skor beserta alasan yang bisa diperiksa manusia.

## Tangkapan layar

Dashboard dengan data situs uji lokal, bukan situs asli:

![Dashboard Situs Siluman di situs uji](docs/gambar/dashboard.png)

## Cara instal

Butuh Python 3.12 atau 3.13.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

Di macOS atau Linux, baris kedua menjadi `source .venv/bin/activate`.

## Cara pakai

Coba di situs uji lebih dulu. Terminal pertama:

```
python situs_uji/app.py
```

Terminal kedua:

```
python main.py --db data/demo.db scan --input data/contoh_urls.csv
python main.py --db data/demo.db nilai
python main.py --db data/demo.db bukti
```

Lihat dan verifikasi hasilnya di dashboard. Variabel `SILUMAN_DB` menentukan database yang dibuka; tanpa variabel ini dashboard membuka `data/siluman.db`.

```
$env:SILUMAN_DB = "data/demo.db"      # PowerShell
export SILUMAN_DB=data/demo.db        # macOS atau Linux
streamlit run dashboard.py
```

Dashboard menampilkan angka ringkasan, tabel temuan yang bisa disaring per label, alasan tiap temuan, teks versi browser dan Googlebot berdampingan, serta tangkapan layar dari `bukti`. Tombol "Benar, ini konten judol" dan "Alarm palsu" mengisi kolom `verifikasi`, dan formulir di bagian bawah mencatat status surat per domain (`draf`, `terkirim`, `dibalas`, `bersih`, `eskalasi`).

Setelah temuan diverifikasi, buat surat. Isi dulu email tim di `TIM` pada `siluman/laporan.py`.

```
python main.py --db data/demo.db laporan
```

| Perintah | Hasil |
| --- | --- |
| `scan --input <csv>` | mengunjungi setiap URL sebagai tiga persona, ditambah halaman dari sitemap dan link internal |
| `nilai` | memberi skor, label, dan alasan |
| `bukti` | menyimpan tangkapan layar URL yang dicurigai |
| `streamlit run dashboard.py` | meninjau dan memverifikasi temuan |
| `laporan` | membuat surat untuk temuan yang diverifikasi benar |

Perintah opsional `ekspor-label` dan `latih` dipakai untuk model pembanding. Model tidak mengubah skor atau label.

Menjalankan tes: `python -m pytest`. Tes tangkapan layar dilewati kalau Chromium belum dipasang.

## Arsitektur

```mermaid
flowchart LR
    csv[CSV berisi URL] --> crawler[crawler.py<br>tiga persona]
    crawler --> kunjungan[(kunjungan)]
    kunjungan --> skor[fitur.py, normalisasi.py,<br>skor.py]
    skor --> hasil[(hasil)]
    hasil --> bukti[bukti.py<br>tangkapan layar]
    hasil --> dashboard[dashboard.py<br>verifikasi manusia]
    dashboard --> hasil
    dashboard --> laporan[(laporan)]
    hasil --> surat[laporan.py<br>surat per domain]
    surat --> laporan
```

Ketiga tabel ada di satu database SQLite dan skemanya dikelola oleh `siluman/db.py`.

| Bagian | Tugas | File |
| --- | --- | --- |
| Penjelajah | mengunjungi halaman | `config.py`, `crawler.py` |
| Detektif | mengenali kejanggalan dan menilai | `normalisasi.py`, `fitur.py`, `skor.py`, `classifier.py` |
| Pelapor | bukti, dashboard, dan surat | `bukti.py`, `dashboard.py`, `laporan.py` |

## Etika dan batasan

- Hanya halaman publik, tanpa login atau mengisi formulir. `robots.txt` dipatuhi dan jeda minimal 1 detik per domain.
- Pengalihan ke situs lain dicatat tetapi tidak dikunjungi.
- Daftar target dan hasil scan situs asli tidak dimasukkan ke repo publik. Temuan disampaikan ke pengelola situs secara tertutup.
- Label adalah kecurigaan, bukan vonis. Surat hanya dibuat untuk temuan yang diverifikasi manusia.
- Persona hanya meniru identitas di header. Situs yang memeriksa alamat IP Googlebot bisa lolos.
- Per situs paling banyak 20 halaman yang diperiksa: URL di daftar masukan, lalu tambahan dari `sitemap.xml` dan link internal. Halaman judol di luar itu tidak ikut terperiksa.

Aturan lengkap ada di [docs/etika.md](docs/etika.md).

## Hasil dan akurasi

| Data | Jumlah | Precision | Recall |
| --- | --- | --- | --- |
| Situs uji buatan sendiri | 30 halaman bertrik, 30 halaman jujur | 100% | 100% |
| Situs asli (scan 6 Desember 2026) | 150 situs: 19 ditandai, 66 aman, 65 tidak bisa dicek | 74% per situs (14 dari 19); diperiksa Claude, belum dikonfirmasi manusia | tidak diukur |

Angka situs uji diukur pada 6 Desember 2026 dengan `python -m scripts.evaluasi_situs_uji`. Situs uji dibuat oleh tim sendiri, jadi angka ini tidak mewakili akurasi di situs asli. Di situs asli, semua 75 halaman berlabel `hampir_pasti` berisi judol; alarm palsu hanya muncul di `perlu_dicek`, yaitu menu tersembunyi berisi banyak link ke situs pemerintah atau media sosial. Recall situs asli tidak diukur karena situs yang tidak ditandai belum diperiksa satu per satu. Rinciannya ada di [docs/evaluasi.md](docs/evaluasi.md).

## Tim dan peran

| Anggota | Peran | GitHub |
| --- | --- | --- |
| Jonathan Kana | Penjelajah | JonathanCoderUI |
| Bagas | Detektif | Retsuko-Akamiya |
| Yazid | Pelapor | awlaaas |

## Tautan

- Video: belum diunggah.
- Catatan pemakaian AI: [docs/ai-prompts.md](docs/ai-prompts.md)
