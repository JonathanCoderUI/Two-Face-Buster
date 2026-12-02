"""Tes untuk crawler.py."""

# Pemilik: Penjelajah.

import asyncio
import socket
import threading

import aiohttp
import pytest
from flask import Flask, Response, request
from werkzeug.serving import make_server

from siluman import config, crawler

ALAMAT_JUDOL = "http://slot-gacor-uji.invalid/daftar"


def test_host_dari():
    assert crawler.host_dari("https://www.Sekolah.sch.id/berita") == "sekolah.sch.id"
    assert crawler.host_dari("http://sekolah.sch.id:8080/") == "sekolah.sch.id"
    assert crawler.host_dari("https://berita.sekolah.sch.id/") == "berita.sekolah.sch.id"


def test_host_dari_url_rusak():
    assert crawler.host_dari("") == ""
    assert crawler.host_dari("bukan url") == ""
    # Kurung siku tak berpasangan membuat urlparse melempar ValueError.
    assert crawler.host_dari("http://[::1/") == ""


def test_situs_sama():
    assert crawler.situs_sama("sekolah.sch.id", "sekolah.sch.id") == True
    # Subdomain dianggap situs yang sama, ke dua arah.
    assert crawler.situs_sama("berita.sekolah.sch.id", "sekolah.sch.id") == True
    assert crawler.situs_sama("sekolah.sch.id", "berita.sekolah.sch.id") == True


def test_situs_sama_berbeda_atau_kosong():
    assert crawler.situs_sama("sekolah.sch.id", "kampus.ac.id") == False
    # Akhiran nama yang kebetulan sama bukan subdomain.
    assert crawler.situs_sama("xsekolah.sch.id", "sekolah.sch.id") == False
    assert crawler.situs_sama("", "sekolah.sch.id") == False
    assert crawler.situs_sama("sekolah.sch.id", "") == False
    assert crawler.situs_sama("", "") == False


async def kunjungi(url, persona, batas_detik=10):
    """Satu kunjungan lewat crawler.ambil dengan sesi baru."""
    timeout = aiohttp.ClientTimeout(total=batas_detik)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        return await crawler.ambil(session, url, persona, putaran=1)


def port_mati():
    """Cari port lokal yang tidak ada servernya."""
    soket = socket.socket()
    soket.bind(("127.0.0.1", 0))
    port = soket.getsockname()[1]
    soket.close()
    return port


def test_server_mati_dicatat():
    hasil = asyncio.run(kunjungi("http://127.0.0.1:" + str(port_mati()) + "/", "browser"))
    assert hasil["status"] == None
    assert hasil["html"] == None
    assert hasil["catatan"] != None


def test_server_lambat_timeout(alamat_uji):
    hasil = asyncio.run(kunjungi(alamat_uji + "/lambat/1", "browser", batas_detik=1))
    assert hasil["catatan"] == "timeout"
    assert hasil["html"] == None


def test_redirect_ke_situs_lain_tidak_diikuti(alamat_uji):
    hasil = asyncio.run(kunjungi(alamat_uji + "/cloak-referer/1", "dari_google"))
    assert hasil["status"] == 302
    assert hasil["redirect_ke"] == ALAMAT_JUDOL
    assert hasil["html"] == None
    assert hasil["catatan"] == None


def test_persona_lain_tidak_dialihkan(alamat_uji):
    for persona in ["browser", "googlebot"]:
        hasil = asyncio.run(kunjungi(alamat_uji + "/cloak-referer/1", persona))
        assert hasil["status"] == 200
        assert hasil["redirect_ke"] == None
        assert "SMA Negeri Contoh" in hasil["html"]


def test_googlebot_dan_browser_beda_isi(alamat_uji):
    bot = asyncio.run(kunjungi(alamat_uji + "/cloak-ua/1", "googlebot"))
    biasa = asyncio.run(kunjungi(alamat_uji + "/cloak-ua/1", "browser"))
    assert "CONTOH UJI" in bot["html"]
    assert "CONTOH UJI" not in biasa["html"]


# Situs kecil khusus tes redirect di situs yang sama, yang tidak ada di situs uji.
situs_redirect = Flask("situs_redirect")


@situs_redirect.route("/a")
def lompat_a():
    return Response("", status=302, headers={"Location": "/b"})


@situs_redirect.route("/b")
def tujuan_b():
    return "isi tujuan"


@situs_redirect.route("/putar")
def putar():
    return Response("", status=302, headers={"Location": "/putar"})


@pytest.fixture(scope="module")
def alamat_redirect():
    server = make_server("127.0.0.1", 0, situs_redirect, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield "http://127.0.0.1:" + str(server.server_port)
    server.shutdown()
    server.server_close()


def test_redirect_di_situs_sama_diikuti(alamat_redirect):
    hasil = asyncio.run(kunjungi(alamat_redirect + "/a", "browser"))
    assert hasil["status"] == 200
    assert hasil["html"] == "isi tujuan"
    assert hasil["redirect_ke"] == None
    assert hasil["url_akhir"] == alamat_redirect + "/b"


def test_redirect_berputar_dihentikan(alamat_redirect):
    hasil = asyncio.run(kunjungi(alamat_redirect + "/putar", "browser"))
    assert hasil["catatan"] == "redirect berputar"
    assert hasil["html"] == None


class AliranPalsu:
    """Pengganti resp.content: mengeluarkan potongan byte yang sudah ditentukan."""

    def __init__(self, daftar_potongan):
        self.daftar_potongan = daftar_potongan

    async def iter_chunked(self, ukuran):
        for potongan in self.daftar_potongan:
            yield potongan


class RespPalsu:
    """Pengganti objek respons aiohttp: hanya content dan charset yang dipakai baca_isi."""

    def __init__(self, daftar_potongan, charset):
        self.content = AliranPalsu(daftar_potongan)
        self.charset = charset


def test_baca_isi_dipotong_di_batas(monkeypatch):
    monkeypatch.setattr(config, "BATAS_UKURAN", 100)
    resp = RespPalsu([b"a" * 80, b"b" * 80, b"c" * 80], "utf-8")
    isi = asyncio.run(crawler.baca_isi(resp))
    assert len(isi) == 100


def test_baca_isi_charset_tidak_dikenal():
    resp = RespPalsu(["halo dunia".encode("utf-8")], "charset-ngawur")
    assert asyncio.run(crawler.baca_isi(resp)) == "halo dunia"


def test_baca_isi_tanpa_charset_dianggap_utf8():
    resp = RespPalsu(["sekolah é".encode("utf-8")], None)
    assert asyncio.run(crawler.baca_isi(resp)) == "sekolah é"


# Situs kecil khusus tes sitemap dan link internal.
situs_sitemap = Flask("situs_sitemap")


@situs_sitemap.route("/")
def beranda_sitemap():
    tautan = [
        '<a href="/berita/1">1</a>',
        '<a href="/berita/1#atas">duplikat dengan fragmen</a>',
        '<a href="/file.pdf">pdf</a>',
        '<a href="mailto:admin@contoh.sch.id">surel</a>',
        '<a href="https://luar-situs.invalid/x">luar</a>',
    ]
    return "<html><body>" + "".join(tautan) + "</body></html>"


@situs_sitemap.route("/sitemap.xml")
def sitemap_biasa():
    isi = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        "<url><loc>{}/berita/2</loc></url>"
        "<url><loc>{}/berita/1</loc></url>"
        "<url><loc>https://luar-situs.invalid/y</loc></url>"
        "</urlset>"
    ).format(request.host_url.rstrip("/"), request.host_url.rstrip("/"))
    return Response(isi, mimetype="application/xml")


@situs_sitemap.route("/sitemap-indeks.xml")
def sitemap_indeks():
    isi = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        "<sitemap><loc>/sitemap-anak.xml</loc></sitemap>"
        "</sitemapindex>"
    )
    return Response(isi, mimetype="application/xml")


@situs_sitemap.route("/sitemap-anak.xml")
def sitemap_anak():
    isi = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        "<url><loc>/berita/3</loc></url>"
        "</urlset>"
    )
    return Response(isi, mimetype="application/xml")


@situs_sitemap.route("/banyak")
def banyak_tautan():
    tautan = "".join('<a href="/halaman/{}">{}</a>'.format(i, i) for i in range(40))
    return "<html><body>" + tautan + "</body></html>"


@situs_sitemap.route("/rahasia-tautan")
def rahasia_tautan():
    return "rahasia"


@situs_sitemap.route("/robots.txt")
def robots_sitemap():
    return Response("User-agent: *\nDisallow: /rahasia\n", mimetype="text/plain")


@pytest.fixture(scope="module")
def alamat_sitemap():
    server = make_server("127.0.0.1", 0, situs_sitemap, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield "http://127.0.0.1:" + str(server.server_port)
    server.shutdown()
    server.server_close()


def test_normalisasi_link():
    dasar = "https://sekolah.sch.id/berita/"
    assert crawler.normalisasi_link(dasar, "../profil") == "https://sekolah.sch.id/profil"
    assert crawler.normalisasi_link(dasar, "/a#atas") == "https://sekolah.sch.id/a"
    assert crawler.normalisasi_link(dasar, "mailto:x@sekolah.sch.id") == None
    assert crawler.normalisasi_link(dasar, "javascript:void(0)") == None
    assert crawler.normalisasi_link(dasar, "/unduh/panduan.PDF") == None
    assert crawler.normalisasi_link(dasar, "http://[::1/") == None


def test_normalisasi_link_buang_port_default():
    assert crawler.normalisasi_link("https://itb.ac.id/", "https://itb.ac.id:443/myitb") == "https://itb.ac.id/myitb"
    assert crawler.normalisasi_link("http://a.sch.id/", "http://a.sch.id:80/x") == "http://a.sch.id/x"
    # Port selain default tetap dipertahankan.
    assert crawler.normalisasi_link("http://a.sch.id/", "http://a.sch.id:8080/x") == "http://a.sch.id:8080/x"


def test_kunci_halaman_mengenali_halaman_sama():
    assert crawler.kunci_halaman("https://www.itb.ac.id") == crawler.kunci_halaman("https://itb.ac.id/")
    assert crawler.kunci_halaman("https://itb.ac.id/berita/") == crawler.kunci_halaman("https://itb.ac.id/berita")
    assert crawler.kunci_halaman("https://itb.ac.id/a?x=1") != crawler.kunci_halaman("https://itb.ac.id/a")
    assert crawler.kunci_halaman("https://itb.ac.id/a") != crawler.kunci_halaman("https://itb.ac.id/b")


def test_kumpulkan_halaman_tidak_duplikat_beranda(alamat_sitemap):
    # Daftar awal tanpa garis miring; beranda menautkan "/", yang sama halamannya.
    hasil = asyncio.run(_kumpulkan(alamat_sitemap, [alamat_sitemap]))
    kunci = [crawler.kunci_halaman(u) for u in hasil]
    assert len(kunci) == len(set(kunci))


def test_link_internal_dari_html():
    html = '<a href="/x">x</a><a>tanpa href</a><a href="https://lain.invalid/">l</a>'
    hasil = crawler.link_internal("https://sekolah.sch.id/", html)
    assert hasil == ["https://sekolah.sch.id/x", "https://lain.invalid/"]


def test_sitemap_biasa_dibaca(alamat_sitemap):
    hasil = asyncio.run(_sitemap(alamat_sitemap + "/sitemap.xml"))
    assert hasil == [alamat_sitemap + "/berita/2", alamat_sitemap + "/berita/1", "https://luar-situs.invalid/y"]


def test_sitemap_indeks_diikuti_satu_tingkat(alamat_sitemap):
    hasil = asyncio.run(_sitemap(alamat_sitemap + "/sitemap-indeks.xml"))
    assert hasil == [alamat_sitemap + "/berita/3"]


def test_sitemap_tidak_ada_kosong(alamat_sitemap):
    assert asyncio.run(_sitemap(alamat_sitemap + "/tidak-ada.xml")) == []


async def _sitemap(alamat):
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        return await crawler.ambil_daftar_sitemap(session, alamat, putaran=1)


async def _kumpulkan(alamat, daftar):
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        robots = await crawler.baca_robots(session, alamat, putaran=1)
        return await crawler.kumpulkan_halaman(session, daftar, robots, putaran=1, jeda=0)


def test_kumpulkan_halaman_gabung_dan_saring(alamat_sitemap):
    hasil = asyncio.run(_kumpulkan(alamat_sitemap, [alamat_sitemap + "/"]))
    # URL dari daftar awal dulu, lalu sitemap, lalu link internal; tanpa duplikat, luar situs, atau pdf.
    assert hasil[0] == alamat_sitemap + "/"
    assert alamat_sitemap + "/berita/2" in hasil
    assert alamat_sitemap + "/berita/3" not in hasil  # sitemap indeks tidak ada di sitemap.xml
    assert hasil.count(alamat_sitemap + "/berita/1") == 1
    assert all("luar-situs" not in u and "/file.pdf" not in u for u in hasil)


def test_kumpulkan_halaman_dibatasi_dan_robots(alamat_sitemap):
    hasil = asyncio.run(_kumpulkan(alamat_sitemap, [alamat_sitemap + "/banyak"]))
    assert len(hasil) == config.MAKS_HALAMAN_PER_SITUS
    assert hasil[0] == alamat_sitemap + "/banyak"
    assert all("/rahasia" not in u for u in hasil)
