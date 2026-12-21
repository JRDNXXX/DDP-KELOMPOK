Aplikasi Pengelolaan Siswa & AbsensiAplikasi berbasis web menggunakan Python dan Streamlit untuk mengelola data siswa, mencatat kehadiran harian (Hadir, Izin, Sakit, Alpa), serta menampilkan rekap dan persentase kehadiran. Proyek ini dibuat sebagai tugas kelompok mata kuliah Dasar-Dasar Pemrograman (DDP).Fitur UtamaData Siswa (_tab_siswa)Menambahkan siswa baru lengkap dengan validasi NIM (minimal 10 digit angka), nama (tanpa angka), dan kelas (1TI01 / 1TI02).Menampilkan daftar siswa dalam bentuk tabel interaktif.Menghapus data siswa dengan konfirmasi centang agar tidak terhapus secara tidak sengaja.Catat Absensi (_tab_absensi)Mencatat kehadiran siswa aktif berdasarkan tanggal (default otomatis ke zona waktu WIB / Asia/Jakarta).Mendukung status: Hadir, Izin, Sakit, dan Alpa (keterangan wajib diisi jika Izin/Sakit).Opsi menimpa (overwrite) data absensi jika catatan pada tanggal yang sama sudah ada.Filter dan rekap absensi per tanggal.Rekap & Persentase (_tab_laporan)Menampilkan ringkasan total Hadir, Izin, Sakit, Alpa, total pertemuan, dan persentase kehadiran setiap siswa.Struktur ProyekDDP-KELOMPOK/
├── absensi.py          # Logika manajemen data absensi & rekapitulasi
├── data_absensi.json   # Penyimpanan data siswa & riwayat absensi (JSON)
├── gui.py              # Antarmuka pengguna (UI) berbasis Streamlit
├── main.py             # Entry point utama untuk menjalankan aplikasi
├── siswa.py            # Class Siswa beserta validasi atribut (NIM, nama, kelas)
├── README.md           # Dokumentasi proyek
└── requirements.txt    # Daftar library Python yang dibutuhkan
Kebutuhan SistemPython 3.10 atau lebih baru (disarankan Python 3.13 sesuai bytecode di proyek).Library Python yang tercantum di requirements.txt.Cara Instalasi & MenjalankanClone repositorygit clone https://github.com/JRDNXXX/DDP-KELOMPOK.git
cd DDP-KELOMPOK
(Opsional tapi disarankan) Buat dan aktifkan Virtual EnvironmentWindows (PowerShell):python -m venv .venv
.\.venv\Scripts\Activate.ps1
Install library yang dibutuhkanpip install -r requirements.txt
Jalankan aplikasi Streamlitstreamlit run main.py
(Jika streamlit tidak dikenali di PowerShell, gunakan python -m streamlit run main.py.)Aplikasi akan otomatis terbuka di browser (biasanya di http://localhost:8501).Alur Kerja Kolaborasi (Git)Selalu tarik pembaruan terbaru sebelum mulai mengedit:git pull origin main
Simpan dan kirim perubahan:git add .
git commit -m "Pesan singkat perubahan"
git push origin main
CatatanPastikan file README.md dan requirements.txt diletakkan di dalam folder DDP-KELOMPOK/ agar ikut terlacak oleh Git saat melakukan git push.Jika ingin mengunci versi exact library sesuai yang terpasang di laptopmu, jalankan pip list setelah Python terinstal, lalu sesuaikan angka versinya di requirements.txt.