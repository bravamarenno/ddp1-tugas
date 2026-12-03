import streamlit as st
from storage import load_data, save_data, init_default_zonas
from analytics import buat_dataframe_kepadatan

# =====================================================================
# TAHAP 1: KONFIGURASI HALAMAN & MEMORI SESI (SESSION STATE)
# =====================================================================
# Step 1: Mengatur judul tab browser dan membuat tampilan halaman melebar penuh
st.set_page_config(page_title="Smart Parking Fasilkom UI", page_icon="🅿️", layout="wide")

# Step 2: Memuat data dari JSON ke session_state supaya data gak hilang saat tombol diklik
if "zonas" not in st.session_state:
    data_zona, data_riwayat = load_data()
    st.session_state.zonas = data_zona
    st.session_state.riwayat = data_riwayat

# Siapkan variabel untuk nyimpen pesan notifikasi di sidebar biar tetap muncul setelah rerun
if "notif_sidebar" not in st.session_state:
    st.session_state.notif_sidebar = None

zonas = st.session_state.zonas

# Step 3: Menampilkan judul utama di bagian paling atas website
st.title("🅿️ Smart Parking Monitor — Fasilkom UI")
st.write("Aplikasi pemantau ketersediaan slot parkir area Fasilkom UI.")


# =====================================================================
# TAHAP 2: SIDEBAR KIRI (PANEL SIMULASI SENSOR GERBANG)
# =====================================================================
st.sidebar.header("Panel Simulasi Gerbang")

# Step 1: Membuat form input untuk memilih masuk/keluar, zona parkir, dan plat nomor
aksi = st.sidebar.radio("Aktivitas:", ["Kendaraan Masuk", "Kendaraan Keluar"])
zona_pilih = st.sidebar.selectbox("Pilih Zona:", list(zonas.keys()))
plat_input = st.sidebar.text_input("Plat Nomor:", placeholder="Contoh: B 1234 UI")

# Rapikan input user jadi huruf besar semua dan hapus spasi berlebih di ujung
plat_bersih = plat_input.upper().strip()

# Step 2: Menjalankan proses saat tombol "Proses Data" ditekan
if st.sidebar.button("Proses Data", type="primary"):
    # Step 2a: Validasi kalau kolom plat nomor masih kosong
    if plat_bersih == "":
        st.session_state.notif_sidebar = ("error", "Plat nomornya diisi dulu ya!")

    # Step 2b: Jalankan fungsi kendaraan masuk
    elif aksi == "Kendaraan Masuk":
        # Cek dulu di seluruh zona biar 1 kendaraan gak parkir di 2 tempat sekaligus
        sudah_parkir = False
        lokasi_lama = ""
        for nama_z, obj_z in zonas.items():
            for s in obj_z.slots:
                if s.kendaraan == plat_bersih:
                    sudah_parkir = True
                    lokasi_lama = f"{nama_z} ({s.kode_slot})"

        if sudah_parkir:
            st.session_state.notif_sidebar = ("error", f"Plat {plat_bersih} udah parkir di {lokasi_lama}!")
        else:
            berhasil, pesan = zonas[zona_pilih].kendaraan_masuk(plat_bersih)
            if berhasil:
                save_data(zonas, st.session_state.riwayat)
                st.session_state.notif_sidebar = ("success", pesan)
            else:
                st.session_state.notif_sidebar = ("error", pesan)

    # Step 2c: Jalankan fungsi kendaraan keluar, catat ke riwayat, dan simpan ke JSON
    elif aksi == "Kendaraan Keluar":
        berhasil, hasil = zonas[zona_pilih].kendaraan_keluar(plat_bersih)
        if berhasil:
            st.session_state.riwayat.insert(0, hasil)  # Taruh di baris paling atas
            save_data(zonas, st.session_state.riwayat)
            st.session_state.notif_sidebar = ("info", f"{plat_bersih} berhasil keluar dari {hasil['Slot']}.")
        else:
            st.session_state.notif_sidebar = ("warning", hasil)

    st.rerun()

# Step 3: Tampilkan pesan hasil aksi terakhir di sidebar
if st.session_state.notif_sidebar is not None:
    jenis, teks = st.session_state.notif_sidebar
    if jenis == "success":
        st.sidebar.success(teks)
    elif jenis == "error":
        st.sidebar.error(teks)
    elif jenis == "info":
        st.sidebar.info(teks)
    elif jenis == "warning":
        st.sidebar.warning(teks)

st.sidebar.divider()
st.sidebar.subheader("Menu Tambahan (Demo)")

# Step 4: Tombol cepat untuk mengisi 5 kendaraan acak saat presentasi
if st.sidebar.button("Simulasi Ramai (+5 Kendaraan)"):
    tambah = zonas[zona_pilih].simulasi_ramai(5)
    if tambah > 0:
        save_data(zonas, st.session_state.riwayat)
        st.session_state.notif_sidebar = ("success", f"Berhasil nambahin {tambah} kendaraan di {zona_pilih}.")
    else:
        st.session_state.notif_sidebar = ("warning", f"{zona_pilih} udah penuh total!")
    st.rerun()

# Step 5: Tombol untuk mengosongkan ulang seluruh area parkir
if st.sidebar.button("Reset Semua Parkiran"):
    st.session_state.zonas = init_default_zonas()
    st.session_state.riwayat = []
    st.session_state.notif_sidebar = ("info", "Semua area parkiran udah dikosongkan ulang.")
    save_data(st.session_state.zonas, [])
    st.rerun()


# =====================================================================
# TAHAP 3: RINGKASAN KUOTA & SISTEM REKOMENDASI ZONA OTOMATIS
# =====================================================================
st.subheader("Status Kuota Parkir Saat Ini")
kolom_status = st.columns(3)

# Step 1: Mencari zona mana yang sisa slot kosongnya paling banyak saat ini
zona_paling_kosong = None
max_kosong = -1
for z in zonas.values():
    if z.hitung_kosong() > max_kosong:
        max_kosong = z.hitung_kosong()
        zona_paling_kosong = z

# Step 2: Menampilkan kartu kuota untuk masing-masing zona dan mengecek kepadatan
index_kolom = 0
for nama, zona in zonas.items():
    kosong = zona.hitung_kosong()
    total = len(zona.slots)
    terisi = zona.hitung_terisi()

    kolom_status[index_kolom].metric(
        label=nama,
        value=f"{kosong} / {total} Kosong",
        delta=f"{terisi} Terisi",
        delta_color="inverse"
    )
    index_kolom += 1

    # Step 3: Munculkan peringatan rekomendasi pindah zona jika sisa slot tinggal 2 atau kurang
    if kosong <= 2 and zona_paling_kosong is not None and zona_paling_kosong.nama_zona != nama and max_kosong > 0:
        st.warning(
            f"**{nama} hampir/sudah penuh!** Mending pindah ke **{zona_paling_kosong.nama_zona}** "
            f"(masih ada **{max_kosong} slot** kosong)."
        )

st.divider()


# =====================================================================
# TAHAP 4: FITUR PENCARIAN LOKASI KENDARAAN
# =====================================================================
# Step 1: Membuat kolom input untuk melacak posisi plat nomor tertentu
cari_plat = st.text_input("Cari Lokasi Kendaraan:", placeholder="Ketik plat nomor yang mau dicari...")
cari_bersih = cari_plat.upper().strip()

# Step 2: Telusuri semua zona dan slot untuk mencocokkan plat nomor yang dicari
if cari_bersih != "":
    ketemu = False
    for nama, zona in zonas.items():
        for s in zona.slots:
            if s.kendaraan == cari_bersih:
                st.success(f"Ketemu! **{cari_bersih}** parkir di **{nama}** slot **{s.kode_slot}** (Masuk jam {s.waktu_masuk}).")
                ketemu = True

    if not ketemu:
        st.error(f"Kendaraan dengan plat **{cari_bersih}** gak ada di parkiran Fasilkom.")


# =====================================================================
# TAHAP 5: PETA VISUAL KOTAK SLOT PARKIR (HIJAU & MERAH)
# =====================================================================
st.subheader("Peta Visual Slot Parkir")
tab_zona = st.tabs(list(zonas.keys()))

# Step 1: Menggambar susunan kotak slot parkir di dalam masing-masing tab zona
for tab, (nama, zona) in zip(tab_zona, zonas.items()):
    with tab:
        grid = st.columns(5)  # Membagi tampilan jadi 5 kotak per baris
        for i, slot in enumerate(zona.slots):
            posisi_kolom = i % 5  # Menggunakan sisa bagi 5 agar otomatis turun ke baris baru
            with grid[posisi_kolom]:
                if slot.kendaraan is None:
                    st.success(f"**{slot.kode_slot}**\n\nKOSONG")
                else:
                    st.error(f"**{slot.kode_slot}**\n\n{slot.kendaraan}")

st.divider()


# =====================================================================
# TAHAP 6: GRAFIK KEPADATAN & TABEL RIWAYAT KENDARAAN KELUAR
# =====================================================================
kolom_grafik, kolom_riwayat = st.columns([1, 1.3])

# Step 1: Menampilkan grafik batang kepadatan di kolom sebelah kiri
with kolom_grafik:
    st.subheader("Grafik Kepadatan")
    df_kepadatan = buat_dataframe_kepadatan(zonas)
    st.bar_chart(df_kepadatan.set_index("Zona Parkir")[["Terisi", "Kosong"]])
    st.dataframe(df_kepadatan, hide_index=True)

# Step 2: Menampilkan tabel riwayat kendaraan keluar di kolom sebelah kanan
with kolom_riwayat:
    st.subheader("Riwayat Kendaraan Keluar")
    if len(st.session_state.riwayat) > 0:
        st.dataframe(st.session_state.riwayat, hide_index=True)
    else:
        st.info("Belum ada kendaraan yang keluar parkir.")
