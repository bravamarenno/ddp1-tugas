import random
from datetime import datetime

class SlotParkir:
    def __init__(self, kode_slot, kendaraan=None, waktu_masuk=None):
        self.kode_slot = kode_slot
        self.kendaraan = kendaraan
        self.waktu_masuk = waktu_masuk

    def isi_slot(self, plat_nomor):
        self.kendaraan = plat_nomor
        self.waktu_masuk = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def kosongkan_slot(self):
        plat_keluar = self.kendaraan
        waktu_awal = self.waktu_masuk
        self.kendaraan = None
        self.waktu_masuk = None
        return plat_keluar, waktu_awal

    def to_dict(self):
        return {
            "kode_slot": self.kode_slot,
            "kendaraan": self.kendaraan,
            "waktu_masuk": self.waktu_masuk
        }

class ZonaParkir:
    def __init__(self, nama_zona, prefix, kapasitas):
        self.nama_zona = nama_zona
        self.prefix = prefix
        self.slots = [SlotParkir(f"{prefix}-{i:02d}") for i in range(1, kapasitas + 1)]

    def hitung_kosong(self):
        return sum(1 for s in self.slots if s.kendaraan is None)

    def hitung_terisi(self):
        return sum(1 for s in self.slots if s.kendaraan is not None)

    def kendaraan_masuk(self, plat_nomor):
        for s in self.slots:
            if s.kendaraan == plat_nomor:
                return False, f"Kendaraan {plat_nomor} sudah terparkir di slot {s.kode_slot}!"
        
        for s in self.slots:
            if s.kendaraan is None:
                s.isi_slot(plat_nomor)
                return True, f"Berhasil masuk ke {self.nama_zona} (Slot {s.kode_slot})"
        
        return False, f"{self.nama_zona} PENUH!"

    def kendaraan_keluar(self, plat_nomor):
        for s in self.slots:
            if s.kendaraan == plat_nomor:
                plat, waktu_masuk = s.kosongkan_slot()
                waktu_keluar = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                return True, {
                    "Plat Nomor": plat,
                    "Zona": self.nama_zona,
                    "Slot": s.kode_slot,
                    "Waktu Masuk": waktu_masuk,
                    "Waktu Keluar": waktu_keluar
                }
        return False, f"Kendaraan {plat_nomor} tidak ditemukan di {self.nama_zona}."

    def simulasi_ramai(self, jumlah_kendaraan):
        slot_kosong = [s for s in self.slots if s.kendaraan is None]
        jumlah_isi = min(jumlah_kendaraan, len(slot_kosong))
        huruf = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        
        for s in random.sample(slot_kosong, jumlah_isi):
            angka = random.randint(1000, 9999)
            kode_belakang = "".join(random.choices(huruf, k=3))
            plat_acak = f"B {angka} {kode_belakang}"
            s.isi_slot(plat_acak)
        return jumlah_isi