"""Tes untuk dashboard.py, tanpa membuka browser."""

# Pemilik: Pelapor. Pakai AppTest bawaan Streamlit.

import os

from streamlit.testing.v1 import AppTest

from siluman import db

LOKASI_DASHBOARD = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dashboard.py")


def jalankan_dashboard(monkeypatch, lokasi_db):
    """Jalankan dashboard.py di AppTest dengan database yang ditunjuk SILUMAN_DB."""
    monkeypatch.setenv("SILUMAN_DB", lokasi_db)
    app = AppTest.from_file(LOKASI_DASHBOARD, default_timeout=30)
    app.run()
    return app


def isi_database(lokasi_db):
    """Isi database dengan satu temuan siluman dan satu halaman aman."""
    conn = db.buka(lokasi_db)
    for persona, html, redirect in [
        ("browser", "<html><body><p>Berita sekolah hari ini</p></body></html>", None),
        ("googlebot", "<html><body><p>slot gacor maxwin daftar sekarang</p></body></html>", None),
        ("dari_google", None, "http://slot-gacor-uji.invalid/daftar"),
    ]:
        db.simpan_kunjungan(
            conn,
            {
                "putaran": 1,
                "url": "http://a.sch.id/x",
                "domain": "a.sch.id",
                "persona": persona,
                "waktu": "2026-11-30T01:00:00+00:00",
                "status": 200,
                "html": html,
                "redirect_ke": redirect,
            },
        )
    db.simpan_hasil(
        conn,
        {
            "putaran": 1,
            "url": "http://a.sch.id/x",
            "domain": "a.sch.id",
            "skor": 70,
            "label": "hampir_pasti",
            "alasan": [{"poin": 50, "teks": "Isi judol hanya muncul untuk Googlebot"}],
            "kemiripan": 0.2,
            "waktu": "2026-11-30T01:00:00+00:00",
        },
    )
    db.simpan_hasil(
        conn,
        {
            "putaran": 1,
            "url": "http://b.sch.id/y",
            "domain": "b.sch.id",
            "skor": 0,
            "label": "aman",
            "alasan": [],
            "waktu": "2026-11-30T01:00:00+00:00",
        },
    )
    conn.close()


def cari_menurut_label(daftar_elemen, label):
    """Kembalikan elemen pertama dengan label tertentu, atau None kalau tidak ada."""
    for elemen in daftar_elemen:
        if elemen.label == label:
            return elemen
    return None


def baca_verifikasi(lokasi_db, url):
    """Kembalikan isi kolom verifikasi untuk satu URL di putaran 1."""
    conn = db.buka(lokasi_db)
    baris = conn.execute("SELECT verifikasi FROM hasil WHERE putaran = 1 AND url = ?", (url,)).fetchone()
    conn.close()
    return baris["verifikasi"]


def test_dashboard_jalan_tanpa_data(monkeypatch, tmp_path):
    app = jalankan_dashboard(monkeypatch, str(tmp_path / "kosong.db"))
    assert len(app.exception) == 0
    # Pesannya menyuruh menjalankan scan lalu nilai.
    teks_info = ""
    for info in app.info:
        teks_info += info.value
    assert "scan" in teks_info
    assert "nilai" in teks_info


def test_dashboard_menampilkan_angka_ringkasan(monkeypatch, tmp_path):
    lokasi_db = str(tmp_path / "isi.db")
    isi_database(lokasi_db)
    app = jalankan_dashboard(monkeypatch, lokasi_db)
    assert len(app.exception) == 0
    angka = {}
    for metrik in app.metric:
        angka[metrik.label] = metrik.value
    assert angka["URL dipindai"] == "2"
    assert angka["Hampir pasti"] == "1"
    assert angka["Perlu dicek"] == "0"
    assert angka["Terverifikasi judol"] == "0"
    assert angka["Tidak bisa dicek"] == "0"


def test_tombol_verifikasi_mengisi_database(monkeypatch, tmp_path):
    lokasi_db = str(tmp_path / "isi.db")
    isi_database(lokasi_db)
    app = jalankan_dashboard(monkeypatch, lokasi_db)
    # Detail yang terbuka adalah URL berskor tertinggi, yaitu a.sch.id.
    tombol = cari_menurut_label(app.button, "Benar, ini konten judol")
    assert tombol != None
    tombol.click().run()
    assert len(app.exception) == 0
    assert baca_verifikasi(lokasi_db, "http://a.sch.id/x") == "benar"
    # Halaman lain tidak ikut tertandai.
    assert baca_verifikasi(lokasi_db, "http://b.sch.id/y") == None


def test_tombol_alarm_palsu(monkeypatch, tmp_path):
    lokasi_db = str(tmp_path / "isi.db")
    isi_database(lokasi_db)
    app = jalankan_dashboard(monkeypatch, lokasi_db)
    tombol = cari_menurut_label(app.button, "Alarm palsu")
    assert tombol != None
    tombol.click().run()
    assert len(app.exception) == 0
    assert baca_verifikasi(lokasi_db, "http://a.sch.id/x") == "salah"


def test_peringatan_pengalihan_dari_google(monkeypatch, tmp_path):
    lokasi_db = str(tmp_path / "isi.db")
    isi_database(lokasi_db)
    app = jalankan_dashboard(monkeypatch, lokasi_db)
    teks_peringatan = ""
    for peringatan in app.warning:
        teks_peringatan += peringatan.value
    assert "slot-gacor-uji.invalid" in teks_peringatan


def test_status_surat_dicatat_dari_formulir(monkeypatch, tmp_path):
    lokasi_db = str(tmp_path / "isi.db")
    isi_database(lokasi_db)
    app = jalankan_dashboard(monkeypatch, lokasi_db)
    kolom_domain = cari_menurut_label(app.text_input, "Domain")
    assert kolom_domain != None
    kolom_domain.input("a.sch.id")
    cari_menurut_label(app.selectbox, "Status baru").select("terkirim")
    cari_menurut_label(app.button, "Simpan status").click().run()
    assert len(app.exception) == 0
    conn = db.buka(lokasi_db)
    baris = conn.execute("SELECT status FROM laporan WHERE domain = 'a.sch.id'").fetchone()
    conn.close()
    assert baris != None
    assert baris["status"] == "terkirim"


def test_formulir_menolak_domain_kosong(monkeypatch, tmp_path):
    lokasi_db = str(tmp_path / "isi.db")
    isi_database(lokasi_db)
    app = jalankan_dashboard(monkeypatch, lokasi_db)
    cari_menurut_label(app.button, "Simpan status").click().run()
    assert len(app.exception) == 0
    assert len(app.error) == 1
    conn = db.buka(lokasi_db)
    jumlah = conn.execute("SELECT COUNT(*) FROM laporan").fetchone()[0]
    conn.close()
    assert jumlah == 0
