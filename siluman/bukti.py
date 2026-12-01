"""Tangkapan layar versi browser dan versi Googlebot untuk URL yang dicurigai."""

# Pemilik: Pelapor (Minggu 2). Rujukan: Panduan hlm. 30-31.

import os
from playwright.async_api import async_playwright

from . import config, db
from .crawler import host_dari, situs_sama

async def tangkap(browser, url, persona, lokasi_file):
    """Simpan tangkapan layar satu URL sebagai satu persona."""
    # TODO 1:
    # Blokir semua permintaan ke situs lain, termasuk situs judi, sebelum terkirim.
    konteks = await browser.new_context(
        user_agent=config.PERSONA[persona]["User-Agent"],
        viewport={"width": 1280, "height": 800},
    )
    halaman = await konteks.new_page()
    host = host_dari(url)

    async def saring(route):
        # Hanya izinkan permintaan ke situs yang diperiksa; situs lain diblokir.
        if situs_sama(host_dari(route.request.url), host):
            await route.continue_()
        else:
            await route.abort()

    await halaman.route("**/*", saring)

    try:
        await halaman.goto(url, timeout=config.TIMEOUT_DETIK * 1000)
    except Exception as e:
        # Misal halaman mencoba pindah ke domain lain dan diblokir.
        print("Peringatan:", url, persona, e)

    await halaman.screenshot(path=lokasi_file, full_page=True)
    await konteks.close()


async def kumpulkan_bukti(daftar_url, folder="bukti"):
    """Simpan browser.png dan googlebot.png untuk setiap URL di folder bukti/."""
    # TODO 2:
    # Playwright headless yang bersih tanpa akun login. Satu folder per URL lewat db.nama_folder.
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for url in daftar_url:
            folder_url = os.path.join(folder, db.nama_folder(url))
            os.makedirs(folder_url, exist_ok=True)
            for persona in ["browser", "googlebot"]:
                lokasi_file = os.path.join(folder_url, f"{persona}.png")
                await tangkap(browser, url, persona, lokasi_file)
            print("Bukti tersimpan:", folder_url)
        await browser.close()
if __name__ == "__main__":
    import asyncio

    contoh_url = ["http://127.0.0.1:5050/cloak-ua/1"]
    asyncio.run(kumpulkan_bukti(contoh_url))