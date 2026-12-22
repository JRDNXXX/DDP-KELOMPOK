# Aplikasi Pengelolaan Siswa & Absensi

Aplikasi berbasis web menggunakan **Python** dan **Streamlit** untuk mengelola data siswa, mencatat kehadiran harian (Hadir, Izin, Sakit, Alpa), serta menampilkan rekap dan persentase kehadiran. Proyek ini dibuat sebagai tugas kelompok mata kuliah **Dasar-Dasar Pemrograman (DDP)**.

## Fitur Utama

- **Data Siswa (`_tab_siswa`)**
  - Menambahkan siswa baru lengkap dengan validasi NIM (minimal 10 digit angka), nama (tanpa angka), dan kelas (`1TT01` / `1TT02`).
  - Menampilkan daftar siswa dalam bentuk tabel interaktif.
  - Menghapus data siswa dengan konfirmasi centang agar tidak terhapus secara tidak sengaja.
- **Catat Absensi (`_tab_absensi`)**
  - Mencatat kehadiran siswa aktif berdasarkan tanggal (default otomatis ke zona waktu WIB / Asia/Jakarta).
  - Mendukung status: **Hadir**, **Izin**, **Sakit**, dan **Alpa** (keterangan wajib diisi jika Izin/Sakit).
  - Opsi menimpa (*overwrite*) data absensi jika catatan pada tanggal yang sama sudah ada.
  - Filter dan rekap absensi per tanggal.
- **Rekap & Persentase (`_tab_laporan`)**
  - Menampilkan ringkasan total Hadir, Izin, Sakit, Alpa, total pertemuan, dan persentase kehadiran setiap siswa.

## Struktur Proyek

```text
DDP-KELOMPOK/
├── absensi.py          # Logika manajemen data absensi & rekapitulasi
├── data_absensi.json   # Penyimpanan data siswa & riwayat absensi (JSON)
├── gui.py              # Antarmuka pengguna (UI) berbasis Streamlit
├── main.py             # Entry point utama untuk menjalankan aplikasi
├── siswa.py            # Class Siswa beserta validasi atribut (NIM, nama, kelas)
├── README.md           # Dokumentasi proyek
└── requirements.txt    # Daftar library Python yang dibutuhkan