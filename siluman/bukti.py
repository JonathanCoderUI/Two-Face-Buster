"""Tangkapan layar versi browser dan versi Googlebot untuk URL yang dicurigai."""

import os
from playwright.async_api import async_playwright

from siluman import config, db
from siluman.crawler import host_dari, situs_sama


def permintaan_diizinkan(url_halaman, url_permintaan):
    """Kembalikan True kalau permintaan boleh dikirim saat memotret url_halaman."""
    # data: URLs are decoded in the browser itself and never reach another server.
    if url_permintaan.startswith("data:"):
        return True
    if situs_sama(host_dari(url_permintaan), host_dari(url_halaman)):
        return True
    return False


async def tangkap(browser, url, persona, lokasi_file):
    """Simpan tangkapan layar satu URL sebagai satu persona dan kembalikan True kalau berhasil."""
    konteks = await browser.new_context(
        user_agent=config.PERSONA[persona]["User-Agent"],
        viewport={"width": 1280, "height": 800},
    )
    halaman = await konteks.new_page()

    async def saring(route):
        if permintaan_diizinkan(url, route.request.url):
            await route.continue_()
        else:
            await route.abort()

    try:
        await konteks.route("**/*", saring)
        await halaman.goto(url, timeout=config.TIMEOUT_DETIK * 1000)
        await halaman.screenshot(path=lokasi_file, full_page=True)
        return True
    except Exception as e:
        print("Peringatan:", url, persona, e)
        return False
    finally:
        await konteks.close()


async def kumpulkan_bukti(daftar_url, folder="bukti"):
    """Simpan browser.png dan googlebot.png untuk setiap URL di folder bukti/."""
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        try:
            for url in daftar_url:
                folder_url = os.path.join(folder, db.nama_folder(url))
                os.makedirs(folder_url, exist_ok=True)
                jumlah_berhasil = 0
                for persona in ["browser", "googlebot"]:
                    lokasi_file = os.path.join(folder_url, f"{persona}.png")
                    if await tangkap(browser, url, persona, lokasi_file):
                        jumlah_berhasil += 1
                if jumlah_berhasil == 2:
                    print("Bukti tersimpan:", folder_url)
                elif jumlah_berhasil == 1:
                    print("Bukti tidak lengkap (hanya satu persona):", folder_url)
                else:
                    print("Gagal mengambil bukti:", url)
                    # Leave no empty folder behind, but never delete files from an earlier run.
                    if len(os.listdir(folder_url)) == 0:
                        os.rmdir(folder_url)
        finally:
            await browser.close()