from datetime import datetime, timedelta, timezone

import streamlit as st

from absensi import Absensi
from siswa import Siswa

WIB = timezone(timedelta(hours=7))


def waktu_wib() -> datetime:
    """Ambil waktu saat ini dalam zona WIB (UTC+7)."""
    return datetime.now(WIB)


@st.fragment(run_every=1)
def jam_realtime_wib():
    """Tampilkan jam WIB berjalan tiap detik tanpa me-reload form."""
    sekarang = waktu_wib()
    st.caption(f"Waktu WIB: {sekarang.strftime('%Y-%m-%d %H:%M:%S')}")


def selesai(pesan):
    st.session_state.pesan = pesan
    st.rerun()


# Menambah Mahasiswa Sederhana
def tab_siswa(sistem):
    st.subheader("Tambah siswa baru")
    v = st.session_state.setdefault("versi_form", 0)
    with st.form("form_siswa"):
        nim = st.text_input("NIM (min. 10 angka)", key=f"nim_{v}")
        nama = st.text_input("Nama lengkap", key=f"nama_{v}")
        kelas = st.radio(
            "Kelas",
            ["1TI01", "1TI02"],
            index=None,
            horizontal=True,
            key=f"kelas_{v}",
        )
        simpan = st.form_submit_button("Simpan siswa")

    if simpan:
        if not kelas:
            st.error("Pilih kelas terlebih dahulu (1TI01 atau 1TI02).")
        else:
            try:
                siswa = Siswa(nim=nim, nama=nama, kelas=kelas)
                sistem.tambah_siswa(siswa)
            except (ValueError, TypeError) as err:
                st.error(str(err))
            else:
                st.session_state.versi_form += 1
                selesai(f"Siswa {siswa.nama} berhasil ditambahkan.")

    st.subheader("Daftar siswa")
    daftar = sistem.daftar_siswa
    if not daftar:
        st.info("Belum ada siswa.")
        return

    st.dataframe(
        [
            {
                "NIM": str(s.nim),
                "Nama": s.nama,
                "Kelas": s.kelas,
                "Status": "Aktif" if s.aktif else "Nonaktif",
            }
            for s in daftar.values()
        ],
        hide_index=True,
    )

    nim_hapus = st.selectbox(
        "Hapus siswa",
        list(daftar),
        index=None,
        placeholder="Pilih siswa",
        format_func=lambda n: f"{n} - {daftar[n].nama}",
    )
    if nim_hapus is not None:
        yakin = st.checkbox("Ya, saya yakin", key=f"yakin_{nim_hapus}")
        if st.button("Hapus siswa", disabled=not yakin):
            try:
                nama_hapus = daftar[nim_hapus].nama
                sistem.hapus_siswa(nim_hapus)
            except LookupError as err:
                st.error(str(err))
            else:
                selesai(f"Siswa {nama_hapus} berhasil dihapus.")


def tab_absensi(sistem):
    st.subheader("Input kehadiran")
    aktif = {n: s for n, s in sistem.daftar_siswa.items() if s.aktif}
    hari_ini = waktu_wib().strftime("%Y-%m-%d")

    if not aktif:
        st.info("Belum ada siswa aktif.")
    else:
        with st.form("form_absensi"):
            nim = st.selectbox(
                "Siswa",
                list(aktif),
                format_func=lambda n: f"{n} - {aktif[n].nama} ({aktif[n].kelas})",
            )
            tanggal = st.text_input("Tanggal (YYYY-MM-DD)", value=hari_ini)
            status = st.selectbox("Status", list(Absensi.STATUS_VALID))
            keterangan = st.text_input("Keterangan (wajib jika Izin/Sakit)")
            timpa = st.checkbox("Timpa data jika sudah ada")
            catat = st.form_submit_button("Catat absensi")

        if catat:
            waktu_catat = waktu_wib()
            tgl_simpan = tanggal.strip() or waktu_catat.strftime("%Y-%m-%d")
            try:
                sistem.catat_absensi(
                    nim=nim,
                    status=status,
                    tanggal=tgl_simpan,
                    keterangan=keterangan,
                    timpa=timpa,
                )
            except (ValueError, LookupError) as err:
                st.error(str(err))
            else:
                st.session_state.filter_tgl = tgl_simpan
                selesai(
                    f"Catatan absensi tersimpan ({waktu_catat.strftime('%H:%M:%S')} WIB)."
                )

    st.subheader("Rekap per tanggal")
    st.session_state.setdefault("filter_tgl", hari_ini)
    tgl = st.text_input("Tampilkan tanggal", key="filter_tgl").strip()
    catatan = sistem.data_absensi.get(tgl, {})
    if not catatan:
        st.info("Belum ada catatan pada tanggal ini.")
        return

    st.dataframe(
        [
            {
                "NIM": str(n),
                "Nama": i["nama"],
                "Kelas": i["kelas"],
                "Status": i["status"],
                "Keterangan": i["keterangan"],
                "Jam catat": i["waktu_catat"],
            }
            for n, i in catatan.items()
        ],
        hide_index=True,
    )


def tab_laporan(sistem):
    baris = []
    for nim in sistem.daftar_siswa:
        rekap = sistem.rekap_siswa(nim)
        r = rekap["ringkasan"]
        baris.append(
            {
                "NIM": str(rekap["nim"]),
                "Nama": rekap["nama"],
                "Kelas": rekap["kelas"],
                "Hadir": r["Hadir"],
                "Izin": r["Izin"],
                "Sakit": r["Sakit"],
                "Alpa": r["Alpa"],
                "Total": rekap["total"],
                "Kehadiran": f"{rekap['persentase']}%",
            }
        )

    if baris:
        st.dataframe(baris, hide_index=True)
    else:
        st.info("Belum ada data untuk direkap.")


st.set_page_config(page_title="Sistem Manajemen Siswa & Absensi", layout="wide")
st.title("Aplikasi Pengelolaan Siswa & Absensi")
jam_realtime_wib()

if "sistem" not in st.session_state:
    st.session_state.sistem = Absensi()
sistem = st.session_state.sistem

if "pesan" in st.session_state:
    st.success(st.session_state.pop("pesan"))

t1, t2, t3 = st.tabs(["Data siswa", "Catat absensi", "Rekap & persentase"])
with t1:
    tab_siswa(sistem)
with t2:
    tab_absensi(sistem)
with t3:
    tab_laporan(sistem) 