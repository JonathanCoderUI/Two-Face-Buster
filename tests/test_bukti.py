"""Tes untuk bukti.py: tangkapan layar hanya dari situs yang diperiksa."""

import asyncio
import os

import pytest

from siluman import bukti, db


def test_permintaan_ke_situs_sama_diizinkan():
    assert bukti.permintaan_diizinkan("http://a.sch.id/x", "http://a.sch.id/style.css") == True
    assert bukti.permintaan_diizinkan("http://www.a.sch.id/x", "http://a.sch.id/logo.png") == True
    assert bukti.permintaan_diizinkan("http://a.sch.id/x", "https://cdn.a.sch.id/app.js") == True


def test_permintaan_ke_situs_lain_diblokir():
    assert bukti.permintaan_diizinkan("http://a.sch.id/x", "http://slot-gacor.example/daftar") == False
    assert bukti.permintaan_diizinkan("http://a.sch.id/x", "https://www.google.com/") == False


def test_permintaan_data_url_diizinkan():
    # Gambar data: tidak keluar dari mesin sendiri.
    assert bukti.permintaan_diizinkan("http://a.sch.id/x", "data:image/png;base64,AAAA") == True


def chromium_ada():
    """Cek apakah Chromium Playwright terpasang dengan benar-benar menyalakannya."""
    from playwright.sync_api import sync_playwright

    try:
        with sync_playwright() as p:
            p.chromium.launch(headless=True).close()
    except Exception:
        return False
    return True


perlu_chromium = pytest.mark.skipif(not chromium_ada(), reason="Chromium Playwright belum dipasang")


@perlu_chromium
def test_kumpulkan_bukti_menyimpan_dua_png(alamat_uji, tmp_path):
    url = alamat_uji + "/cloak-ua/1"
    folder = str(tmp_path / "bukti")
    asyncio.run(bukti.kumpulkan_bukti([url], folder))
    folder_url = os.path.join(folder, db.nama_folder(url))
    for nama in ["browser.png", "googlebot.png"]:
        lokasi = os.path.join(folder_url, nama)
        assert os.path.exists(lokasi), nama
        assert os.path.getsize(lokasi) > 0


@perlu_chromium
def test_url_mati_tidak_menyimpan_gambar_kosong(tmp_path):
    folder = str(tmp_path / "bukti")
    url_mati = "http://127.0.0.1:1/mati"
    asyncio.run(bukti.kumpulkan_bukti([url_mati], folder))
    assert not os.path.exists(os.path.join(folder, db.nama_folder(url_mati)))


@perlu_chromium
def test_url_mati_tidak_menghentikan_url_lain(alamat_uji, tmp_path):
    folder = str(tmp_path / "bukti")
    url_mati = "http://127.0.0.1:1/mati"
    url_hidup = alamat_uji + "/normal/1"
    asyncio.run(bukti.kumpulkan_bukti([url_mati, url_hidup], folder))
    assert os.path.exists(os.path.join(folder, db.nama_folder(url_hidup), "browser.png"))
