"""app.py - Antarmuka Streamlit TeamSpace (KontribusiKu)."""
from datetime import date

import pandas as pd
import streamlit as st

import logika as lg
from latar import pasang_latar

st.set_page_config(page_title="TeamSpace", page_icon="🧭", layout="wide")
pasang_latar()

# ---------------------------------------------------------- session state
if "proyek" not in st.session_state:
    st.session_state.proyek = lg.Proyek()
proyek = st.session_state.proyek

lg.cek_tugas_otomatis(proyek.tugas)  # tandai terlambat otomatis

STATUS_LABEL = {"belum": "⚪ Belum", "proses": "🟡 Proses",
                "selesai": "🟢 Selesai", "terlambat": "🔴 Terlambat"}


def baris_tugas(t, level=0):
    return {
        "Tugas": ("   └ " * level) + t.nama,
        "Jenis": t.jenis,
        "Kesulitan": t.kesulitan,
        "Bobot": t.bobot_sendiri(),
        "Deadline": t.deadline,
        "PJ": t.penanggung_jawab,
        "Status": STATUS_LABEL[t.status],
    }


def tabel_tugas(daftar, level=0):
    baris = []
    for t in daftar:
        baris.append(baris_tugas(t, level))
        baris.extend(tabel_tugas(t.subtugas, level + 1))  # rekursif
    return baris


def render_dashboard_kontribusi(kontribusi, peringatan):
    """Tampilkan persentase kontribusi, grafik, dan peringatan."""
    if not kontribusi:
        st.info("Belum ada anggota.")
        return
    df = pd.DataFrame(kontribusi).T
    df.columns = ["Skor", "Bobot Ditugaskan", "Kontribusi (%)"]
    c1, c2 = st.columns([1, 1])
    c1.dataframe(df, use_container_width=True)
    c2.bar_chart(df["Kontribusi (%)"])
    if peringatan:
        for nama, persen, batas in peringatan:
            st.warning(f"⚠️ **{nama}** baru berkontribusi {persen}% "
                       f"(di bawah batas minimal {batas}%).")
    elif df["Skor"].sum() > 0:
        st.success("✅ Semua anggota berada di atas batas kontribusi minimal.")


# ----------------------------------------------------------------- sidebar
with st.sidebar:
    st.title("🧭 TeamSpace")
    st.caption("Ruang kerja digital kelompok PBL yang efisien dan transparan")
    proyek.nama = st.text_input("Nama proyek", proyek.nama)
    batas_relatif = st.slider(
        "Batas kontribusi minimal (% dari porsi adil)", 10, 100, 50, 5,
        help="Porsi adil = 100% / jumlah anggota.") / 100
    teks_hari = st.text_input("Peringatan tenggat (hari)", "3")
    if teks_hari.isdecimal() and 1 <= int(teks_hari) <= 14:
        batas_hari = int(teks_hari)  # konversi str -> int
    else:
        batas_hari = 3
        st.error("Isi dengan angka 1 sampai 14.")
    if st.button("📥 Muat data contoh"):
        st.session_state.proyek = lg.data_contoh()
        st.rerun()
    if st.button("🗑️ Reset semua data"):
        st.session_state.proyek = lg.Proyek()
        st.rerun()

st.title(f"📊 {proyek.nama}")
tab_dash, tab_anggota, tab_tugas, tab_status = st.tabs(
    ["Dashboard", "Anggota", "Tugas", "Ubah Status"])

nama_anggota = proyek.nama_anggota()

# --------------------------------------------------------------- dashboard
with tab_dash:
    progres = lg.hitung_progres_kelompok(proyek.tugas)
    m = st.columns(5)
    m[0].metric("Total tugas", progres["total_tugas"])
    for kolom, status in zip(m[1:], lg.STATUS_VALID):
        kolom.metric(STATUS_LABEL[status], progres["per_status"][status])
    st.progress(min(progres["persen_selesai"] / 100, 1.0),
                text=f"Progres kelompok (berbobot): {progres['persen_selesai']}%")

    st.subheader("Kontribusi anggota")
    kontribusi = lg.hitung_kontribusi(proyek.tugas, nama_anggota)
    peringatan = lg.cek_kontribusi_rendah(kontribusi, batas_relatif)
    render_dashboard_kontribusi(kontribusi, peringatan)
    st.caption("Skor = bobot tugas selesai dikurangi penalti jika selesai "
               "lewat tenggat. Revisi berbobot 0,5×, Presentasi 1,5×.")

    st.subheader(f"⏰ Tenggat ≤ {batas_hari} hari")
    mendekati = lg.filter_tugas_tenggat(proyek.tugas, batas_hari)
    if mendekati:
        for t, sisa in mendekati:
            kata = "hari ini" if sisa == 0 else f"{sisa} hari lagi"
            st.write(f"- **{t.nama}** ({t.penanggung_jawab}) — {kata}")
    else:
        st.write("Tidak ada tugas yang mendekati tenggat.")

# ----------------------------------------------------------------- anggota
with tab_anggota:
    with st.form("form_anggota", clear_on_submit=True):
        nama = st.text_input("Nama anggota")
        if st.form_submit_button("Tambah anggota"):
            nama = nama.strip()
            if not nama:
                st.error("Nama tidak boleh kosong.")
            elif nama in nama_anggota:
                st.error("Nama sudah terdaftar.")
            else:
                proyek.anggota.append(lg.Anggota(nama))
                st.rerun()
    if proyek.anggota:
        st.write("**Daftar anggota:**")
        for a in proyek.anggota:
            st.write(f"- {a.nama}")
    else:
        st.info("Belum ada anggota. Tambahkan dulu sebelum membuat tugas.")

# ------------------------------------------------------------------- tugas
with tab_tugas:
    if not nama_anggota:
        st.warning("Tambahkan anggota terlebih dahulu.")
    else:
        with st.form("form_tugas", clear_on_submit=True):
            c = st.columns(2)
            nama_t = c[0].text_input("Nama tugas")
            jenis = c[1].selectbox("Jenis", list(lg.JENIS_TUGAS))
            c = st.columns(3)
            kesulitan = c[0].selectbox("Tingkat kesulitan", list(lg.BOBOT_KESULITAN))
            deadline = c[1].date_input("Tenggat", value=date.today())
            pj = c[2].selectbox("Penanggung jawab", nama_anggota)
            if st.form_submit_button("Simpan tugas"):
                if not nama_t.strip():
                    st.error("Nama tugas tidak boleh kosong.")
                else:
                    proyek.tugas.append(
                        lg.buat_tugas(jenis, nama_t.strip(), kesulitan, deadline, pj))
                    st.rerun()

        if proyek.tugas:
            with st.expander("➕ Tambah subtugas ke tugas yang ada"):
                induk_list = lg.semua_tugas(proyek.tugas)
                idx = st.selectbox("Tugas induk", range(len(induk_list)),
                                   format_func=lambda i: induk_list[i].nama)
                c = st.columns(4)
                sn = c[0].text_input("Nama subtugas", key="sub_nama")
                sk = c[1].selectbox("Kesulitan", list(lg.BOBOT_KESULITAN), key="sub_k")
                sd = c[2].date_input("Tenggat", value=date.today(), key="sub_d")
                sp = c[3].selectbox("PJ", nama_anggota, key="sub_p")
                if st.button("Tambah subtugas"):
                    if sn.strip():
                        induk_list[idx].subtugas.append(
                            lg.buat_tugas("Tugas", sn.strip(), sk, sd, sp))
                        st.rerun()
                    else:
                        st.error("Nama subtugas tidak boleh kosong.")

            st.dataframe(pd.DataFrame(tabel_tugas(proyek.tugas)),
                         use_container_width=True, hide_index=True)

            with st.expander("🗑️ Hapus tugas utama"):
                hapus = st.selectbox("Pilih tugas", range(len(proyek.tugas)),
                                     format_func=lambda i: proyek.tugas[i].nama)
                if st.button("Hapus"):
                    proyek.tugas.pop(hapus)
                    st.rerun()
        else:
            st.info("Belum ada tugas.")

# ------------------------------------------------------------------ status
with tab_status:
    if "flash" in st.session_state:
        ok, pesan = st.session_state.pop("flash")
        (st.success if ok else st.error)(pesan)
    daftar = lg.semua_tugas(proyek.tugas)
    if not daftar:
        st.info("Belum ada tugas.")
    else:
        i = st.selectbox("Pilih tugas", range(len(daftar)),
                         format_func=lambda k: f"{daftar[k].nama} — {daftar[k].penanggung_jawab}")
        tugas = daftar[i]
        st.write(f"Status saat ini: **{STATUS_LABEL[tugas.status]}** · "
                 f"Tenggat: {tugas.deadline}")
        status_baru = st.radio("Status baru", ["belum", "proses", "selesai"],
                               horizontal=True)
        if st.button("Perbarui status"):
            ok, pesan = lg.update_status_tugas(tugas, status_baru)
            st.session_state.flash = (ok, pesan)
            st.rerun()
        st.caption("Tugas yang belum selesai dan lewat tenggat otomatis "
                   "berstatus 'terlambat'. Selesaikan untuk menghitung skor.")
