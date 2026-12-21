from datetime import datetime, timedelta, timezone

import streamlit as st

from absensi import Absensi
from siswa import Siswa

WIB = timezone(timedelta(hours=7))


def _waktu_wib() -> datetime:
    """Ambil waktu saat ini dalam zona WIB (UTC+7)."""
    return datetime.now(WIB)


@st.fragment(run_every=1)
def _jam_realtime_wib():
    """Tampilkan jam WIB berjalan tiap detik tanpa me-reload form."""
    sekarang = _waktu_wib()
    st.caption(f"Waktu WIB: {sekarang.strftime('%Y-%m-%d %H:%M:%S')}")


def _selesai(pesan):
    """Simpan pesan sukses, lalu muat ulang agar semua tabel ikut terbarui."""
    st.session_state.pesan = pesan
    st.rerun()


def _tab_siswa(sistem):
    st.subheader("Tambah siswa baru")
    # Nomor versi diganti setelah berhasil simpan, supaya form kosong lagi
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
                _selesai(f"Siswa {siswa.nama} berhasil ditambahkan.")

    st.subheader("Daftar siswa")
    daftar = sistem.daftar_siswa
    if not daftar:
        st.info("Belum ada siswa. Tambahkan lewat form di atas.")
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
        yakin = st.checkbox("Ya, saya yakin ingin menghapus", key=f"yakin_{nim_hapus}")
        if st.button("Hapus siswa", disabled=not yakin):
            try:
                nama_hapus = daftar[nim_hapus].nama
                sistem.hapus_siswa(nim_hapus)
            except LookupError as err:
                st.error(str(err))
            else:
                _selesai(f"Siswa {nama_hapus} berhasil dihapus.")


def _tab_absensi(sistem):
    st.subheader("Input kehadiran")
    aktif = {n: s for n, s in sistem.daftar_siswa.items() if s.aktif}
    hari_ini = _waktu_wib().strftime("%Y-%m-%d")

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
            waktu_catat = _waktu_wib()
            jam_teks = waktu_catat.strftime("%H:%M:%S")
            tgl_simpan = tanggal.strip() or hari_ini
            try:
                sistem.catat_absensi(
                    nim=nim,
                    status=status,
                    tanggal=tgl_simpan,
                    keterangan=keterangan,
                    timpa=timpa,
                    waktu_catat=jam_teks,
                )
            except TypeError:
                # Fallback jika absensi.py belum menerima parameter waktu_catat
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
                    return
            except (ValueError, LookupError) as err:
                st.error(str(err))
            else:
                st.session_state.filter_tgl = tgl_simpan
                _selesai(f"Catatan absensi berhasil disimpan ({jam_teks} WIB).")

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


def _tab_laporan(sistem):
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


def tampilkan_aplikasi():
    st.set_page_config(page_title="Sistem Manajemen Siswa & Absensi", layout="wide")
    st.title("Aplikasi Pengelolaan Siswa & Absensi")
    _jam_realtime_wib()

    if "sistem" not in st.session_state:
        st.session_state.sistem = Absensi()
    sistem = st.session_state.sistem

    if "pesan" in st.session_state:
        st.success(st.session_state.pop("pesan"))

    tab1, tab2, tab3 = st.tabs(["Data siswa", "Catat absensi", "Rekap & persentase"])
    with tab1:
        _tab_siswa(sistem)
    with tab2:
        _tab_absensi(sistem)
    with tab3:
        _tab_laporan(sistem)