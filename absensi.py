import json
import os
from datetime import datetime
from siswa import Siswa
from datetime import datetime, timedelta, timezone
WIB = timezone(timedelta(hours=7))

class Absensi:
    """Class untuk mengelola daftar siswa, validasi aturan absensi, dan laporan kehadiran."""

    STATUS_VALID = ("Hadir", "Izin", "Sakit", "Alpa")

    def __init__(self, file_penyimpanan: str = "data_absensi.json"):
        self.file_penyimpanan = file_penyimpanan
        self.daftar_siswa: dict[str, Siswa] = {}
        self.data_absensi: dict[str, dict[str, dict]] = {}
        self.muat_dari_file()

    def simpan_ke_file(self):
        payload = {
            "siswa": {nim: s.to_dict() for nim, s in self.daftar_siswa.items()},
            "absensi": self.data_absensi,
        }
        with open(self.file_penyimpanan, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=4)

    def muat_dari_file(self):
        if not os.path.exists(self.file_penyimpanan):
            return
        try:
            with open(self.file_penyimpanan, "r", encoding="utf-8") as f:
                payload = json.load(f)
            self.daftar_siswa = {
                nim: Siswa.from_dict(data)
                for nim, data in payload.get("siswa", {}).items()
            }
            self.data_absensi = payload.get("absensi", {})
        except (json.JSONDecodeError, KeyError, ValueError):
            self.daftar_siswa = {}
            self.data_absensi = {}

    def tambah_siswa(self, siswa: Siswa):
        if not isinstance(siswa, Siswa):
            raise TypeError("Data harus berupa objek dari class Siswa.")
        if siswa.nim in self.daftar_siswa:
            raise ValueError(f"NIM {siswa.nim} sudah terdaftar.")
        self.daftar_siswa[siswa.nim] = siswa
        self.simpan_ke_file()

    def hapus_siswa(self, nim: str):
        if nim not in self.daftar_siswa:
            raise LookupError(f"Siswa dengan NIM {nim} tidak ditemukan.")
        del self.daftar_siswa[nim]
        self.simpan_ke_file()

    def cari_siswa(self, nim: str) -> Siswa:
        if nim not in self.daftar_siswa:
            raise LookupError(f"Siswa dengan NIM '{nim}' tidak ditemukan.")
        return self.daftar_siswa[nim]

    def validasi_tanggal(self, tanggal: str) -> str:
        tgl = tanggal.strip()
        try:
            datetime.strptime(tgl, "%Y-%m-%d")
            return tgl
        except ValueError:
            raise ValueError("Format tanggal salah. Gunakan format YYYY-MM-DD.")

    def catat_absensi(
        self,
        nim: str,
        status: str,
        tanggal: str,
        keterangan: str = "",
        timpa: bool = False,
    ):
        siswa = self.cari_siswa(nim)
        if not siswa.aktif:
            raise ValueError(f"Siswa {siswa.nama} berstatus nonaktif.")

        tgl_valid = self.validasi_tanggal(tanggal)
        status_valid = status.strip().capitalize()
        if status_valid not in self.STATUS_VALID:
            raise ValueError("Status kehadiran tidak valid.")

        ket_bersih = keterangan.strip()
        if status_valid in {"Izin", "Sakit"} and not ket_bersih:
            raise ValueError(f"Keterangan wajib diisi untuk status '{status_valid}'.")

        if tgl_valid not in self.data_absensi:
            self.data_absensi[tgl_valid] = {}

        if siswa.nim in self.data_absensi[tgl_valid] and not timpa:
            raise ValueError(
                f"Absensi {siswa.nama} pada {tgl_valid} sudah tercatat.\n"
                "Centang opsi 'Timpa data jika sudah ada' untuk memperbarui."
            )

        self.data_absensi[tgl_valid][siswa.nim] = {
            "nama": siswa.nama,
            "kelas": siswa.kelas,
            "status": status_valid,
            "keterangan": ket_bersih if ket_bersih else "-",
            "waktu_catat": datetime.now(WIB).strftime("%H:%M:%S"),
        }
        self.simpan_ke_file()

    def rekap_siswa(self, nim: str) -> dict:
        siswa = self.cari_siswa(nim)
        ringkasan = {"Hadir": 0, "Izin": 0, "Sakit": 0, "Alpa": 0}
        for catatan_harian in self.data_absensi.values():
            if siswa.nim in catatan_harian:
                st = catatan_harian[siswa.nim]["status"]
                if st in ringkasan:
                    ringkasan[st] += 1

        total = sum(ringkasan.values())
        persentase = (ringkasan["Hadir"] / total * 100) if total > 0 else 0.0
        return {
            "nim": siswa.nim,
            "nama": siswa.nama,
            "kelas": siswa.kelas,
            "ringkasan": ringkasan,
            "total": total,
            "persentase": round(persentase, 1),
        }