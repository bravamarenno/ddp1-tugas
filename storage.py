import json
import os
from models import ZonaParkir, SlotParkir

DATA_FILE = "parking_data.json"

def init_default_zonas():
    return {
        "Motor Gedung Baru": ZonaParkir("Motor Gedung Baru", "GB", 20),
        "Motor Gedung Lama": ZonaParkir("Motor Gedung Lama", "GL", 15),
        "Mobil Fasilkom": ZonaParkir("Mobil Fasilkom", "MB", 10)
    }

def save_data(zonas, riwayat):
    data = {
        "zonas": {},
        "riwayat": riwayat
    }
    for nama, zona in zonas.items():
        data["zonas"][nama] = {
            "prefix": zona.prefix,
            "slots": [s.to_dict() for s in zona.slots]
        }
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def load_data():
    if not os.path.exists(DATA_FILE):
        zonas = init_default_zonas()
        save_data(zonas, [])
        return zonas, []
    
    with open(DATA_FILE, "r") as f:
        raw = json.load(f)
    
    zonas = {}
    for nama, z_data in raw["zonas"].items():
        zona_obj = ZonaParkir(nama, z_data["prefix"], 0)
        zona_obj.slots = [
            SlotParkir(s["kode_slot"], s["kendaraan"], s["waktu_masuk"])
            for s in z_data["slots"]
        ]
        zonas[nama] = zona_obj
    return zonas, raw.get("riwayat", [])
