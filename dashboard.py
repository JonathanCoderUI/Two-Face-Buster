"""Dashboard Pelapor: verifikasi temuan oleh manusia dan pelacakan status laporan."""
import json
import os
from datetime import date

import pandas as pd
import streamlit as st

from siluman import config, db
from siluman.fitur import ekstrak_teks

# SILUMAN_DB dipakai tes supaya dashboard membaca database sementara, bukan data asli.
LOKASI_DB = os.environ.get("SILUMAN_DB", config.LOKASI_DB)
SEMUA_LABEL = ["hampir_pasti", "perlu_dicek", "aman", "tidak_bisa_dicek"]
STATUS_LAPORAN = db.STATUS_LAPORAN  # satu sumber dengan validasi di db.catat_laporan

st.set_page_config(page_title="Situs Siluman", layout="wide")
st.title("Situs Siluman")

conn = db.buka(LOKASI_DB)

putaran = st.sidebar.number_input("Putaran scan", min_value=1, value=1, step=1)
df = pd.read_sql_query("SELECT * FROM hasil WHERE putaran = ?", conn, params=(putaran,))

if len(df) == 0:
    st.info("Belum ada hasil. Jalankan python main.py scan, lalu python main.py nilai.")
    st.stop()

# ---------- Ringkasan angka (juga dipakai untuk video) ----------
jumlah_benar = int((df["verifikasi"] == "benar").sum())
jumlah_salah = int((df["verifikasi"] == "salah").sum())

kolom = st.columns(5)
kolom[0].metric("URL dipindai", len(df))
kolom[1].metric("Hampir pasti", int((df["label"] == "hampir_pasti").sum()))
kolom[2].metric("Perlu dicek", int((df["label"] == "perlu_dicek").sum()))
kolom[3].metric("Terverifikasi judol", jumlah_benar)
kolom[4].metric("Tidak bisa dicek", int((df["label"] == "tidak_bisa_dicek").sum()))

# Precision pada data asli = benar / (benar + salah), hanya dari yang sudah diverifikasi.
total_verifikasi = jumlah_benar + jumlah_salah
if total_verifikasi > 0:
    precision = jumlah_benar / total_verifikasi
    st.caption("Precision dari verifikasi manual: " + str(round(precision * 100, 1)) + "% ("
               + str(jumlah_benar) + " benar dari " + str(total_verifikasi) + " yang diverifikasi)")
else:
    st.caption("Belum ada temuan yang diverifikasi.")

# ---------- Tabel temuan ----------
pilihan = st.multiselect("Label yang ditampilkan", SEMUA_LABEL, default=["hampir_pasti", "perlu_dicek"])
tabel = df[df["label"].isin(pilihan)].sort_values("skor", ascending=False)
st.dataframe(tabel[["url", "label", "skor", "kemiripan", "verifikasi"]], hide_index=True)

# ---------- Detail satu URL ----------
if len(tabel) > 0:
    url = st.selectbox("Lihat detail", tabel["url"].tolist())
    baris = tabel[tabel["url"] == url].iloc[0]

    st.subheader("Kenapa dicurigai")
    for a in json.loads(baris["alasan"]):
        st.write("+" + str(a["poin"]) + " · " + a["teks"])

    versi = db.ambil_versi(conn, putaran, url)
    kiri, kanan = st.columns(2)
    for wadah, persona in [(kiri, "browser"), (kanan, "googlebot")]:
        wadah.markdown("**Versi " + persona + "**")
        k = versi.get(persona)
        teks = "(tidak ada HTML)"
        if k != None and k["html"] != None:
            teks = ekstrak_teks(k["html"])
        # key memuat url supaya isi kotak ikut berganti saat URL lain dipilih
        wadah.text_area("Teks " + persona, teks, height=250, key="teks-" + persona + "-" + url,
                        label_visibility="collapsed")
        gambar = os.path.join("bukti", db.nama_folder(url), persona + ".png")
        if os.path.exists(gambar):
            wadah.image(gambar)

    r = versi.get("dari_google")
    if r != None and r["redirect_ke"] != None:
        st.warning("Pengunjung dari Google dialihkan ke: " + r["redirect_ke"])

    st.subheader("Verifikasi manual")
    tombol_benar, tombol_salah = st.columns(2)
    if tombol_benar.button("Benar, ini konten judol"):
        db.tandai_verifikasi(conn, putaran, url, "benar")
        st.rerun()
    if tombol_salah.button("Alarm palsu"):
        db.tandai_verifikasi(conn, putaran, url, "salah")
        st.rerun()

# ---------- Pelacakan laporan ----------
st.header("Pelacakan laporan")
st.dataframe(pd.read_sql_query("SELECT * FROM laporan ORDER BY tanggal DESC", conn), hide_index=True)

with st.form("ubah_status"):
    domain = st.text_input("Domain")
    status = st.selectbox("Status baru", STATUS_LAPORAN)
    catatan = st.text_input("Catatan, mis. dikirim ke email humas")
    if st.form_submit_button("Simpan status"):
        if domain.strip() == "":
            st.error("Isi domain dulu.")
        else:
            db.catat_laporan(conn, domain.strip(), status, catatan, date.today().isoformat())
            st.rerun()