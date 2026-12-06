import math
import random
from datetime import datetime, timedelta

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
    
    def hitung_biaya(self, tarif_per_jam):
        if self.waktu_masuk is None:
            return 0, 0
        waktu_awal = datetime.strptime(self.waktu_masuk, "%Y-%m-%d %H:%M:%S")
        selisih_detik = (datetime.now() - waktu_awal).total_seconds()
        durasi_jam = max(1, math.ceil(selisih_detik / 3600))
        total_biaya = durasi_jam * tarif_per_jam
        return durasi_jam, total_biaya

    def hitung_durasi_detik(self):
        if self.waktu_masuk is None:
            return 0
        waktu_awal = datetime.strptime(self.waktu_masuk, "%Y-%m-%d %H:%M:%S")
        return max(0, int((datetime.now() - waktu_awal).total_seconds()))

    def format_durasi_timer(self):
        total_detik = self.hitung_durasi_detik()
        jam = total_detik // 3600
        sisa_detik = total_detik % 3600
        menit = sisa_detik // 60
        detik = sisa_detik % 60
        return f"{jam:02d}j {menit:02d}m {detik:02d}d"
    
    def to_dict(self):
        return {
            "kode_slot": self.kode_slot,
            "kendaraan": self.kendaraan,
            "waktu_masuk": self.waktu_masuk
        }

class ZonaParkir:
    def __init__(self, nama_zona, prefix, kapasitas, tarif_per_jam=2000):
        self.nama_zona = nama_zona
        self.prefix = prefix
        self.tarif_per_jam = tarif_per_jam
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
                durasi_jam, total_biaya = s.hitung_biaya(self.tarif_per_jam)
                plat, waktu_masuk = s.kosongkan_slot()
                waktu_keluar_dt = datetime.now()
                waktu_keluar = waktu_keluar_dt.strftime("%Y-%m-%d %H:%M:%S") 
                waktu_awal_dt = datetime.strptime(waktu_masuk, "%Y-%m-%d %H:%M:%S")  
                total_detik = max(0, int((waktu_keluar_dt - waktu_awal_dt).total_seconds())) 
                jam_aktual = total_detik // 3600 
                menit_aktual = (total_detik % 3600) // 60 
                durasi_aktual_teks = f"{jam_aktual} jam {menit_aktual} menit"
                waktu_keluar = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                return True, {
                    "Plat Nomor": plat,
                    "Zona": self.nama_zona,
                    "Slot": s.kode_slot,
                    "Waktu Masuk": waktu_masuk,
                    "Durasi": durasi_aktual_teks,
                    "Waktu Keluar": waktu_keluar,
                    "Biaya": f"Rp{total_biaya:,}".replace(",", ".")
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
            menit_mundur = random.randint(65, 250)
            waktu_simulasi = datetime.now() - timedelta(minutes=menit_mundur)
            s.waktu_masuk = waktu_simulasi.strftime("%Y-%m-%d %H:%M:%S")
        return jumlah_isi