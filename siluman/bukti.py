"""Tangkapan layar versi browser dan versi Googlebot untuk URL yang dicurigai."""

import os
from playwright.async_api import async_playwright

from siluman import config, db
from siluman.crawler import host_dari, situs_sama


async def tangkap(browser, url, persona, lokasi_file):
    """Simpan tangkapan layar satu URL sebagai satu persona. Kembalikan True jika berhasil."""
    konteks = await browser.new_context(
        user_agent=config.PERSONA[persona]["User-Agent"],
        viewport={"width": 1280, "height": 800},
    )
    halaman = await konteks.new_page()
    host = host_dari(url)

    async def saring(route):
        url_permintaan = route.request.url
        if url_permintaan.startswith("data:") or situs_sama(
            host_dari(url_permintaan), host
        ):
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
                if jumlah_berhasil > 0:
                    print("Bukti tersimpan:", folder_url)
                else:
                    print("Gagal mengambil bukti:", folder_url)
        finally:
            await browser.close()