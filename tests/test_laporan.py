import json
import os

from siluman import db, laporan


def sisip_hasil(conn, url, domain, label, verifikasi):
    alasan = json.dumps([{"poin": 50, "teks": "Isi judol hanya muncul untuk Googlebot"}])
    conn.execute(
        "INSERT INTO hasil (putaran, url, domain, skor, label, alasan, verifikasi, waktu) "
        "VALUES (1, ?, ?, 70, ?, ?, ?, '2026-11-20T01:00:00+00:00')",
        (url, domain, label, alasan, verifikasi),
    )
    conn.commit()


def test_surat_hanya_untuk_temuan_benar(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # laporan_keluar/ dibuat di folder sementara
    conn = db.buka(str(tmp_path / "uji.db"))
    sisip_hasil(conn, "http://a.sch.id/x", "a.sch.id", "hampir_pasti", "benar")
    sisip_hasil(conn, "http://b.sch.id/x", "b.sch.id", "hampir_pasti", None)
    sisip_hasil(conn, "http://c.sch.id/x", "c.sch.id", "hampir_pasti", "salah")

    jumlah = laporan.buat_semua(conn, 1)

    assert jumlah == 1
    assert os.path.exists("laporan_keluar/a.sch.id.md")
    assert not os.path.exists("laporan_keluar/b.sch.id.md")
    assert not os.path.exists("laporan_keluar/c.sch.id.md")
    with open("laporan_keluar/a.sch.id.md", encoding="utf-8") as f:
        isi = f.read()
    assert "http://a.sch.id/x" in isi
    assert "Isi judol hanya muncul untuk Googlebot" in isi
    status = conn.execute("SELECT status FROM laporan WHERE domain = 'a.sch.id'").fetchone()
    assert status["status"] == "draf"
    conn.close()


def test_status_terkirim_tidak_ditimpa(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    conn = db.buka(str(tmp_path / "uji.db"))
    sisip_hasil(conn, "http://a.sch.id/x", "a.sch.id", "hampir_pasti", "benar")
    db.catat_laporan(conn, "a.sch.id", "terkirim", "", "2026-11-25")

    jumlah = laporan.buat_semua(conn, 1)

    assert jumlah == 0
    status = conn.execute("SELECT status FROM laporan WHERE domain = 'a.sch.id'").fetchone()
    assert status["status"] == "terkirim"
    conn.close()