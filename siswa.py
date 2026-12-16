class Siswa:
    """Class untuk merepresentasikan entitas Siswa beserta validasi atributnya."""

    def __init__(self, nim: str, nama: str, kelas: str, aktif: bool = True):
        self.nim = self._validasi_nim(nim)
        self.nama = self._validasi_nama(nama)
        self.kelas = self._validasi_kelas(kelas)
        self.aktif = bool(aktif)

    def _validasi_nim(self, nim: str) -> str:
        if not isinstance(nim, str) or not nim.strip():
            raise ValueError("NIM tidak boleh kosong.")
        nim_bersih = nim.strip()
        if not nim_bersih.isdigit():
            raise ValueError("NIM harus berupa angka.")
        if len(nim_bersih) < 10:
            raise ValueError("NIM minimal terdiri dari 10 digit.")
        return nim_bersih

    def _validasi_nama(self, nama: str) -> str:
        if not isinstance(nama, str) or not nama.strip():
            raise ValueError("Nama siswa tidak boleh kosong.")
        nama_bersih = " ".join(nama.strip().split())
        if len(nama_bersih) < 2:
            raise ValueError("Nama siswa minimal 2 karakter.")
        if any(char.isdigit() for char in nama_bersih):
            raise ValueError("Nama siswa tidak boleh mengandung angka.")
        return nama_bersih.title()

    def _validasi_kelas(self, kelas: str) -> str:
        if not isinstance(kelas, str) or not kelas.strip():
            raise ValueError("Kelas tidak boleh kosong.")
        return kelas.strip().upper()

    def perbarui_data(self, nama: str = None, kelas: str = None):
        if nama is not None:
            self.nama = self._validasi_nama(nama)
        if kelas is not None:
            self.kelas = self._validasi_kelas(kelas)

    def nonaktifkan(self):
        self.aktif = False

    def to_dict(self) -> dict:
        return {
            "nim": self.nim,
            "nama": self.nama,
            "kelas": self.kelas,
            "aktif": self.aktif,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Siswa":
        return cls(
            nim=data["nim"],
            nama=data["nama"],
            kelas=data["kelas"],
            aktif=data.get("aktif", True),
        )

    def __str__(self) -> str:
        status = "Aktif" if self.aktif else "Nonaktif"
        return f"[{self.nim}] {self.nama} - Kelas {self.kelas} ({status})"