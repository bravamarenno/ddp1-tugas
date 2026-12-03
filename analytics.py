import pandas as pd

def buat_dataframe_kepadatan(zonas):
    data = []
    for nama, zona in zonas.items():
        total = len(zona.slots)
        terisi = zona.hitung_terisi()
        kosong = zona.hitung_kosong()
        persentase = round((terisi / total) * 100, 1) if total > 0 else 0
        data.append({
            "Zona Parkir": nama,
            "Terisi": terisi,
            "Kosong": kosong,
            "Kepadatan (%)": persentase
        })
    return pd.DataFrame(data)
