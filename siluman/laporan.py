"""Menyusun surat untuk admin situs dari temuan yang sudah diverifikasi benar."""

# Pemilik: Pelapor. Rujukan: Panduan hlm. 33-35.

import json
import os
from datetime import date

from jinja2 import Environment, FileSystemLoader

from siluman import db

# Email sementara milik ketua tim sampai tim punya alamat bersama.
TIM = {
    "nama": "Tim Two-Face Buster, mahasiswa Fakultas Ilmu Komputer Universitas Indonesia",
    "email": "bagas.ramadhan.cs@gmail.com",
}

FOLDER_TEMPLATE = os.path.join(os.path.dirname(__file__), "templates")
FOLDER_KELUAR = "laporan_keluar"
NAMA_TEMPLATE = "laporan.md.j2"
STATUS_AWAL = "draf"


def ambil_temuan_benar(conn, putaran):
    """Kelompokkan temuan berlabel tinggi yang diverifikasi 'benar' per domain."""
    per_domain = {}
    baris_semua = conn.execute(
        "SELECT url, domain, alasan, waktu FROM hasil "
        "WHERE putaran = ? AND verifikasi = 'benar' "
        "AND label IN ('hampir_pasti', 'perlu_dicek') "
        "ORDER BY skor DESC",
        (putaran,),
    )
    for baris in baris_semua:
        domain = baris["domain"]
        if domain not in per_domain:
            per_domain[domain] = []
        per_domain[domain].append({
            "url": baris["url"],
            "waktu": baris["waktu"],
            "alasan": json.loads(baris["alasan"]),  # kolom alasan berisi JSON
        })
    return per_domain


def sudah_diproses(conn, domain):
    """True kalau domain ini sudah punya laporan dengan status selain draf."""
    baris = conn.execute(
        "SELECT status FROM laporan WHERE domain = ?", (domain,)
    ).fetchone()
    if baris == None:
        return False
    if baris["status"] == STATUS_AWAL:
        return False
    return True


def buat_semua(conn, putaran):
    """Buat satu surat per domain lalu kembalikan jumlah surat yang dibuat."""
    env = Environment(
        loader=FileSystemLoader(FOLDER_TEMPLATE),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    templat = env.get_template(NAMA_TEMPLATE)
    os.makedirs(FOLDER_KELUAR, exist_ok=True)

    hari_ini = date.today().isoformat()
    per_domain = ambil_temuan_benar(conn, putaran)
    jumlah = 0
    for domain in per_domain:
        # Jangan menimpa status terkirim/dibalas/dst. kalau perintah dijalankan ulang.
        if sudah_diproses(conn, domain):
            continue
        isi = templat.render(
            domain=domain,
            tim=TIM,
            tanggal=hari_ini,
            temuan=per_domain[domain],
        )
        lokasi = os.path.join(FOLDER_KELUAR, domain + ".md")
        with open(lokasi, "w", encoding="utf-8") as f:
            f.write(isi)
        db.catat_laporan(conn, domain, STATUS_AWAL,
                         "surat dibuat dari putaran " + str(putaran), hari_ini)
        jumlah = jumlah + 1
    return jumlah