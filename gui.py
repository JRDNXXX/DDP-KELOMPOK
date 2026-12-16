from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from siswa import Siswa
from absensi import Absensi


class AplikasiAbsensiGUI:
    """Antarmuka grafis berbasis Tkinter untuk Sistem Manajemen Siswa & Absensi."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sistem Manajemen Siswa & Absensi")
        self.root.geometry("820x560")
        self.root.resizable(False, False)

        self.sistem = Absensi()
        self.hari_ini = datetime.now().strftime("%Y-%m-%d")

        self._bangun_ui()
        self._segarkan_semua_tampilan()

    def _bangun_ui(self):
        header = tk.Label(
            self.root,
            text="APLIKASI PENGELOLAAN SISWA & ABSENSI",
            font=("Segoe UI", 14, "bold"),
            bg="#1E3A8A",
            fg="white",
            pady=12,
        )
        header.pack(fill="x")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=10)

        self.tab_siswa = ttk.Frame(self.notebook)
        self.tab_absensi = ttk.Frame(self.notebook)
        self.tab_laporan = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_siswa, text="  1. Data Siswa  ")
        self.notebook.add(self.tab_absensi, text="  2. Catat Absensi  ")
        self.notebook.add(self.tab_laporan, text="  3. Rekap & Persentase  ")

        self._bangun_tab_siswa()
        self._bangun_tab_absensi()
        self._bangun_tab_laporan()

    # --- TAB 1: KELOLA SISWA ---
    def _bangun_tab_siswa(self):
        frame_form = ttk.LabelFrame(self.tab_siswa, text="Tambah Siswa Baru", padding=10)
        frame_form.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame_form, text="NIM (Min 10 Angka):").grid(row=0, column=0, sticky="w", padx=5)
        self.entry_nim = ttk.Entry(frame_form, width=18)
        self.entry_nim.grid(row=1, column=0, padx=5, pady=3)

        ttk.Label(frame_form, text="Nama Lengkap:").grid(row=0, column=1, sticky="w", padx=5)
        self.entry_nama = ttk.Entry(frame_form, width=30)
        self.entry_nama.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(frame_form, text="Kelas:").grid(row=0, column=2, sticky="w", padx=5)
        self.var_kelas = tk.StringVar(value="")
        frame_kelas = ttk.Frame(frame_form)
        frame_kelas.grid(row=1, column=2, sticky="w", padx=5, pady=3)

        ttk.Checkbutton(
            frame_kelas,
            text="1TI01",
            variable=self.var_kelas,
            onvalue="1TI01",
            offvalue="",
        ).pack(side="left", padx=(0, 8))

        ttk.Checkbutton(
            frame_kelas,
            text="1TI02",
            variable=self.var_kelas,
            onvalue="1TI02",
            offvalue="",
        ).pack(side="left")

        btn_tambah = ttk.Button(frame_form, text="Simpan Siswa", command=self._aksi_tambah_siswa)
        btn_tambah.grid(row=1, column=3, padx=10, pady=3)

        frame_tabel = ttk.Frame(self.tab_siswa)
        frame_tabel.pack(fill="both", expand=True, padx=10, pady=5)

        kolom = ("nim", "nama", "kelas", "status")
        self.tree_siswa = ttk.Treeview(frame_tabel, columns=kolom, show="headings", height=12)
        self.tree_siswa.heading("nim", text="NIM")
        self.tree_siswa.heading("nama", text="Nama Siswa")
        self.tree_siswa.heading("kelas", text="Kelas")
        self.tree_siswa.heading("status", text="Status")

        self.tree_siswa.column("nim", width=120, anchor="center")
        self.tree_siswa.column("nama", width=340)
        self.tree_siswa.column("kelas", width=120, anchor="center")
        self.tree_siswa.column("status", width=120, anchor="center")
        self.tree_siswa.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(frame_tabel, orient="vertical", command=self.tree_siswa.yview)
        self.tree_siswa.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        btn_hapus = ttk.Button(
            self.tab_siswa, text="Hapus Siswa Terpilih", command=self._aksi_hapus_siswa
        )
        btn_hapus.pack(anchor="e", padx=10, pady=8)

    # --- TAB 2: PENCATATAN ABSENSI ---
    def _bangun_tab_absensi(self):
        frame_input = ttk.LabelFrame(self.tab_absensi, text="Input Kehadiran", padding=10)
        frame_input.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame_input, text="Pilih Siswa:").grid(row=0, column=0, sticky="w", padx=5)
        self.combo_siswa = ttk.Combobox(frame_input, width=32, state="readonly")
        self.combo_siswa.grid(row=1, column=0, padx=5, pady=3)

        ttk.Label(frame_input, text="Tanggal (YYYY-MM-DD):").grid(row=0, column=1, sticky="w", padx=5)
        self.entry_tanggal = ttk.Entry(frame_input, width=16)
        self.entry_tanggal.insert(0, self.hari_ini)
        self.entry_tanggal.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(frame_input, text="Status:").grid(row=0, column=2, sticky="w", padx=5)
        self.combo_status = ttk.Combobox(
            frame_input, values=Absensi.STATUS_VALID, width=12, state="readonly"
        )
        self.combo_status.set("Hadir")
        self.combo_status.grid(row=1, column=2, padx=5, pady=3)

        ttk.Label(frame_input, text="Keterangan (Wajib jika Izin/Sakit):").grid(
            row=2, column=0, sticky="w", padx=5, pady=(6, 0)
        )
        self.entry_ket = ttk.Entry(frame_input, width=48)
        self.entry_ket.grid(row=3, column=0, columnspan=2, sticky="w", padx=5, pady=3)

        self.var_timpa = tk.BooleanVar(value=False)
        chk_timpa = ttk.Checkbutton(
            frame_input, text="Timpa data jika sudah ada", variable=self.var_timpa
        )
        chk_timpa.grid(row=3, column=2, sticky="w", padx=5)

        btn_catat = ttk.Button(frame_input, text="Catat Absensi", command=self._aksi_catat_absensi)
        btn_catat.grid(row=1, column=3, rowspan=3, padx=10, ipady=10)

        frame_filter = ttk.Frame(self.tab_absensi)
        frame_filter.pack(fill="x", padx=10, pady=(5, 0))
        ttk.Label(frame_filter, text="Tampilkan Rekap Tanggal:").pack(side="left", padx=5)
        self.entry_filter_tgl = ttk.Entry(frame_filter, width=15)
        self.entry_filter_tgl.insert(0, self.hari_ini)
        self.entry_filter_tgl.pack(side="left", padx=5)
        ttk.Button(frame_filter, text="Filter", command=self._segarkan_tabel_absensi).pack(
            side="left", padx=5
        )

        frame_tabel = ttk.Frame(self.tab_absensi)
        frame_tabel.pack(fill="both", expand=True, padx=10, pady=8)

        kolom = ("nim", "nama", "kelas", "status", "keterangan", "waktu")
        self.tree_absensi = ttk.Treeview(frame_tabel, columns=kolom, show="headings", height=9)
        for col, teks, lebar in [
            ("nim", "NIM", 85),
            ("nama", "Nama Siswa", 200),
            ("kelas", "Kelas", 75),
            ("status", "Status", 85),
            ("keterangan", "Keterangan", 220),
            ("waktu", "Jam Catat", 90),
        ]:
            self.tree_absensi.heading(col, text=teks)
            self.tree_absensi.column(col, width=lebar, anchor="center" if lebar < 150 else "w")

        self.tree_absensi.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(frame_tabel, orient="vertical", command=self.tree_absensi.yview)
        self.tree_absensi.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

    # --- TAB 3: LAPORAN REKAPITULASI ---
    def _bangun_tab_laporan(self):
        frame_tabel = ttk.Frame(self.tab_laporan)
        frame_tabel.pack(fill="both", expand=True, padx=10, pady=12)

        kolom = ("nim", "nama", "kelas", "hadir", "izin", "sakit", "alpa", "total", "persen")
        self.tree_laporan = ttk.Treeview(frame_tabel, columns=kolom, show="headings", height=16)

        headers = [
            ("nim", "NIM", 80),
            ("nama", "Nama Siswa", 210),
            ("kelas", "Kelas", 70),
            ("hadir", "Hadir", 65),
            ("izin", "Izin", 65),
            ("sakit", "Sakit", 65),
            ("alpa", "Alpa", 65),
            ("total", "Total", 65),
            ("persen", "Kehadiran", 85),
        ]
        for col, teks, lebar in headers:
            self.tree_laporan.heading(col, text=teks)
            self.tree_laporan.column(col, width=lebar, anchor="center" if col != "nama" else "w")

        self.tree_laporan.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(frame_tabel, orient="vertical", command=self.tree_laporan.yview)
        self.tree_laporan.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

    # --- EVENT HANDLERS & REFRESH UI ---
    def _aksi_tambah_siswa(self):
        kelas_terpilih = self.var_kelas.get()
        if not kelas_terpilih:
            messagebox.showerror("Validasi Gagal", "Pilih kelas terlebih dahulu (1TI01 atau 1TI02).")
            return

        try:
            siswa_baru = Siswa(
                nim=self.entry_nim.get(),
                nama=self.entry_nama.get(),
                kelas=kelas_terpilih,
            )
            self.sistem.tambah_siswa(siswa_baru)
            self.entry_nim.delete(0, tk.END)
            self.entry_nama.delete(0, tk.END)
            self.var_kelas.set("")
            self._segarkan_semua_tampilan()
            messagebox.showinfo("Sukses", f"Siswa {siswa_baru.nama} berhasil ditambahkan.")
        except (ValueError, TypeError) as err:
            messagebox.showerror("Validasi Gagal", str(err))

    def _aksi_hapus_siswa(self):
        terpilih = self.tree_siswa.selection()
        if not terpilih:
            messagebox.showwarning("Peringatan", "Pilih siswa pada tabel terlebih dahulu.")
            return
        item = self.tree_siswa.item(terpilih[0])
        nim = str(item["values"][0])
        nama = item["values"][1]

        if messagebox.askyesno("Konfirmasi", f"Hapus siswa {nama} ({nim})?"):
            try:
                self.sistem.hapus_siswa(nim)
                self._segarkan_semua_tampilan()
            except LookupError as err:
                messagebox.showerror("Error", str(err))

    def _aksi_catat_absensi(self):
        pilihan = self.combo_siswa.get()
        if not pilihan:
            messagebox.showerror("Validasi Gagal", "Pilih siswa terlebih dahulu.")
            return

        nis = pilihan.split(" - ")[0].strip()
        tgl = self.entry_tanggal.get()

        try:
            self.sistem.catat_absensi(
                nim=nis,
                status=self.combo_status.get(),
                tanggal=tgl,
                keterangan=self.entry_ket.get(),
                timpa=self.var_timpa.get(),
            )
            self.entry_ket.delete(0, tk.END)
            self.entry_filter_tgl.delete(0, tk.END)
            self.entry_filter_tgl.insert(0, tgl.strip())
            self._segarkan_semua_tampilan()
            messagebox.showinfo("Sukses", "Catatan absensi berhasil disimpan.")
        except (ValueError, LookupError) as err:
            messagebox.showerror("Validasi Gagal", str(err))

    def _segarkan_semua_tampilan(self):
        for row in self.tree_siswa.get_children():
            self.tree_siswa.delete(row)

        opsi_dropdown = []
        for s in self.sistem.daftar_siswa.values():
            status_teks = "Aktif" if s.aktif else "Nonaktif"
            self.tree_siswa.insert("", tk.END, values=(s.nim, s.nama, s.kelas, status_teks))
            if s.aktif:
                opsi_dropdown.append(f"{s.nim} - {s.nama} ({s.kelas})")

        self.combo_siswa["values"] = opsi_dropdown
        if opsi_dropdown and not self.combo_siswa.get():
            self.combo_siswa.current(0)

        self._segarkan_tabel_absensi()
        self._segarkan_tabel_laporan()

    def _segarkan_tabel_absensi(self):
        for row in self.tree_absensi.get_children():
            self.tree_absensi.delete(row)

        tgl = self.entry_filter_tgl.get().strip()
        catatan = self.sistem.data_absensi.get(tgl, {})
        for nim, info in catatan.items():
            self.tree_absensi.insert(
                "",
                tk.END,
                values=(
                    nim,
                    info["nama"],
                    info["kelas"],
                    info["status"],
                    info["keterangan"],
                    info["waktu_catat"],
                ),
            )

    def _segarkan_tabel_laporan(self):
        for row in self.tree_laporan.get_children():
            self.tree_laporan.delete(row)

        for nim in self.sistem.daftar_siswa:
            rekap = self.sistem.rekap_siswa(nim)
            r = rekap["ringkasan"]
            self.tree_laporan.insert(
                "",
                tk.END,
                values=(
                    rekap["nim"],
                    rekap["nama"],
                    rekap["kelas"],
                    r["Hadir"],
                    r["Izin"],
                    r["Sakit"],
                    r["Alpa"],
                    rekap["total"],
                    f"{rekap['persentase']}%",
                ),
            )