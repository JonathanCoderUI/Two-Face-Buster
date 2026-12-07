# Etika scan

<!-- Pemilik: Penjelajah. -->

## Aturan

- Hanya domain `.sch.id`, `.ac.id`, dan `.go.id`. Alamat IP mentah tidak dipindai.
- Jeda minimal 1 detik per domain dan tidak dikurangi. `robots.txt` dipatuhi.
- Hanya halaman publik: tanpa login, tanpa mengisi formulir, tanpa menebak path tersembunyi.
- Redirect ke situs di luar domain target dicatat tetapi tidak dikunjungi.
- Tautan yang dicurigai tidak dibuka di browser pribadi. Yang dicatat hanya host-nya, lalu crawler yang memeriksanya.
- Scan dilakukan dari koneksi biasa, tanpa VPN. Kalau situs memblokir, scan ke situs itu dihentikan dan dicatat di bawah, bukan diakali dengan ganti IP.
- Daftar URL asli (`data/urls_asli.csv`) dan hasil scan (`data/siluman.db`) tidak masuk repo publik. Keduanya dibagikan ke tim lewat jalur privat.
- Temuan dilaporkan secara diam-diam ke kontak resmi pengelola situs dan tidak dipublikasikan sebelum mereka sempat menindaklanjuti.

## Persetujuan tim

Ketiga anggota sudah membaca dan menyetujui aturan di atas. Tanggal persis tiap anggota tidak tercatat; persetujuannya dikonfirmasi ketua tim pada 7 Desember 2026.

| Nama | Peran | Tanggal setuju |
| --- | --- | --- |
| Jonathan Kana | Penjelajah | dikonfirmasi 7 Desember 2026 |
| Bagas | Detektif | dikonfirmasi 7 Desember 2026 |
| Yazid | Pelapor | dikonfirmasi 7 Desember 2026 |

## Arahan dosen

Tidak ada arahan khusus.

## Catatan kejadian selama scan

<!-- Situs yang lambat, error, memblokir, atau adminnya protes, beserta tindakannya. -->

| Tanggal | Host | Kejadian | Tindakan |
| --- | --- | --- | --- |
| 2026-12-06 | 3 domain (disamarkan) | Googlebot ditolak 403 sementara browser diterima, kemungkinan karena situs memeriksa alamat IP Googlebot | tidak di-scan ulang dan tidak diakali; URL-nya berlabel `tidak_bisa_dicek` |
| 2026-12-06 | 1 domain (disamarkan) | membalas 429 Too Many Requests ke Googlebot pada 16 halaman | tidak di-scan ulang |
| 2026-12-06 | 8 domain (disamarkan) | membalas 503 ke Googlebot sementara browser diterima | tidak di-scan ulang |
| 2026-12-06 | 22 domain (disamarkan) | menolak semua persona dengan 403 | dicatat sebagai `tidak_bisa_dicek` |
| 2026-12-06 | 17 domain (disamarkan) | nama domain tidak ditemukan di DNS | dicatat sebagai `tidak_bisa_dicek` |
| 2026-12-06 | 3 domain (disamarkan) | halaman dilarang `robots.txt` | tidak dikunjungi |

### Keterbatasan

- Dork untuk `.sch.id` hasilnya sebagian besar alamat IP mentah, jadi dilewati. Akibatnya belum ada host judol dari `.sch.id` di sampel.
- Daftar host judol dikumpulkan lewat dork Google, karena DuckDuckGo dan Bing memblokir pencarian ini. Pada beberapa host, halaman judolnya ada di path dalam, jadi halaman depannya bisa terlihat bersih.
- Sampel timpang: host bersih jauh lebih banyak daripada host judol.