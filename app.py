import base64
import io
import os
from datetime import datetime, timedelta
from PIL import Image
import pandas as pd
import streamlit as st
from storage import load_data, save_data, init_default_zonas
from analytics import buat_dataframe_kepadatan

# =====================================================================
# TAHAP 1: KONFIGURASI HALAMAN & MEMORI SESI (SESSION STATE)
# =====================================================================
st.set_page_config(page_title="Smart Parking Monitor - Fasilkom UI", page_icon="🅿️", layout="wide")

if "zonas" not in st.session_state:
    data_zona, data_riwayat = load_data()
    st.session_state.zonas = data_zona
    st.session_state.riwayat = data_riwayat

if "notif_sidebar" not in st.session_state:
    st.session_state.notif_sidebar = None

zonas = st.session_state.zonas

@st.cache_data
def get_transparent_image_base64(path):
    if not os.path.exists(path):
        return ""
    img = Image.open(path).convert("RGBA")
    datas = img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata()
    new_data = []
    for item in datas:
        if item[0] > 235 and item[1] > 235 and item[2] > 235:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)
    img.putdata(new_data)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()

def get_image_base64(path):
    image = Image.open(path).convert("RGBA")
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError(f"Navigation icon has no visible pixels: {path}")
    left, top, right, bottom = bounds
    padding = 2
    bounds = (
        max(0, left - padding),
        max(0, top - padding),
        min(image.width, right + padding),
        min(image.height, bottom + padding),
    )
    buffer = io.BytesIO()
    image.crop(bounds).save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")

IMG_MOBIL_B64 = get_transparent_image_base64("assets/mobil.png")
IMG_MOTOR_B64 = get_transparent_image_base64("assets/motor.png")
NAV_ICON_B64 = {
    "Home": get_image_base64("assets/home.png"),
    "Parking Slot": get_image_base64("assets/parking.png"),
    "Parking History": get_image_base64("assets/history.png"),
    "Data & Analytics": get_image_base64("assets/analytics.png"),
}

st.markdown("""
<style>
.stApp {
    background-color: #F8FAFC;
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F1F5F9 0%, #FFFFFF 65%);
    border-right: 1px solid #E2E8F0;
}
section[data-testid="stSidebar"] img[alt="Logo"] {
    height: 44px !important;
    width: auto !important;
    max-width: 120px;
    object-fit: contain;
}
header[data-testid="stHeader"]::before {
    content: "Smart Parking Monitor - Fasilkom UI";
    position: absolute;
    top: 50%;
    left: 10rem;
    transform: translateY(-50%);
    max-width: calc(100vw - 310px);
    overflow: hidden;
    color: #0F172A;
    font-size: 1rem;
    font-weight: 700;
    text-overflow: ellipsis;
    white-space: nowrap;
    pointer-events: none;
}
body:has(button[aria-label="Collapse sidebar"]) header[data-testid="stHeader"]::before {
    left: 1.25rem;
    max-width: calc(100vw - 470px);
}
@media (max-width: 760px) {
    body:has(button[aria-label="Collapse sidebar"]) header[data-testid="stHeader"]::before {
        display: none;
    }
}
section[data-testid="stSidebar"][data-collapsed="true"] {
    position: fixed !important;
    top: 60px !important;
    left: 0 !important;
    width: 68px !important;
    min-width: 68px !important;
    height: calc(100vh - 60px) !important;
    transform: translateX(0) !important;
    overflow: hidden !important;
    z-index: 1000;
    box-shadow: 2px 0 12px rgba(15, 23, 42, 0.12);
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stSidebarContent"] {
    box-sizing: border-box;
    width: 68px !important;
    min-width: 68px !important;
    height: calc(100vh - 60px) !important;
    padding: 0 6px !important;
    overflow: hidden !important;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stSidebarHeader"] {
    display: none !important;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stExpander"],
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stDivider"],
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stAlert"] {
    display: none !important;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stSidebarUserContent"] {
    box-sizing: border-box;
    width: 56px !important;
    padding: 8px 0 !important;
    overflow: hidden !important;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stSidebarUserContent"] [data-testid="stElementContainer"]:not(:has(> div[data-testid="stRadio"])) {
    display: none !important;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stElementContainer"]:has(> div[data-testid="stRadio"]),
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stRadio"],
section[data-testid="stSidebar"][data-collapsed="true"] [role="radiogroup"] {
    box-sizing: border-box;
    width: 56px !important;
}
section[data-testid="stSidebar"][data-collapsed="true"] [role="radiogroup"] {
    align-items: center;
    gap: 8px;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stRadioOption"] {
    box-sizing: border-box;
    width: 48px !important;
    min-width: 48px !important;
    justify-content: center;
    padding: 10px !important;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stRadioOption"]::before {
    margin-right: 0;
    background-size: 24px 24px;
}
section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stRadioOption"] > div > [data-testid="stMarkdownContainer"] {
    position: absolute;
    width: 1px;
    height: 1px;
    margin: -1px;
    padding: 0;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border: 0;
}
body:has(section[data-testid="stSidebar"][data-collapsed="true"]) main[data-testid="stMain"] {
    box-sizing: border-box;
    left: 68px !important;
    width: calc(100% - 68px);
}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 7px;
    width: 100%;
}
section[data-testid="stSidebar"] div[data-testid="stElementContainer"]:has(> div[data-testid="stRadio"]) {
    width: 100%;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"] {
    box-sizing: border-box;
    display: flex;
    align-items: center;
    width: 100%;
    height: 48px;
    min-height: 48px;
    flex: 0 0 48px;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 9px 12px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    transition: background-color 0.18s ease, border-color 0.18s ease, transform 0.18s ease, box-shadow 0.18s ease;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"]:hover {
    background: #F1F5F9;
    border-color: #94A3B8;
    transform: translateX(3px);
    box-shadow: 0 4px 10px rgba(15, 23, 42, 0.08);
}
section[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"]:focus-within {
    outline: 2px solid #60A5FA;
    outline-offset: 2px;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"]:has(input[type="radio"]:checked) {
    background: #DBEAFE;
    border-color: #93C5FD;
    box-shadow: inset 3px 0 0 #2563EB, 0 3px 10px rgba(37, 99, 235, 0.08);
    color: #1D4ED8;
    font-weight: 700;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] input[type="radio"] {
    accent-color: #2563EB;
}
section[data-testid="stSidebar"] .stButton > button {
    transition: transform 0.16s ease, box-shadow 0.16s ease, background-color 0.16s ease;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 5px 12px rgba(15, 23, 42, 0.12);
}
section.main [data-testid="stButton"] > button,
section.main [data-testid="stDownloadButton"] > button {
    transition: box-shadow 0.16s ease, background-color 0.16s ease, filter 0.16s ease;
}
section.main [data-testid="stButton"] > button:hover,
section.main [data-testid="stDownloadButton"] > button:hover {
    box-shadow: 0 5px 12px rgba(15, 23, 42, 0.12);
}
section.main [data-testid="stButton"] > button:active,
section.main [data-testid="stDownloadButton"] > button:active {
    filter: brightness(0.96);
}
@keyframes page-enter {
    from { opacity: 0.72; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
}
section.main > div.block-container {
    animation: page-enter 0.24s ease-out;
}
@media (prefers-reduced-motion: reduce) {
    section[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"],
    section.main > div.block-container {
        animation: none;
        transition: none;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"]:hover,
    section[data-testid="stSidebar"] .stButton > button:hover {
        transform: none;
    }
    section[data-testid="stSidebar"] .stButton > button,
    section.main [data-testid="stButton"] > button,
    section.main [data-testid="stDownloadButton"] > button {
        transition: none;
    }
}
.parking-lot {
    background: #334155;
    border-radius: 18px;
    padding: 20px;
    border: 4px solid #CBD5E1;
    box-shadow: 0 8px 20px rgba(15, 23, 42, 0.12);
    margin-top: 8px;
}
.bay-row {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
}
.parking-bay {
    height: 205px;
    background: #475569;
    border-left: 3px solid #F8FAFC;
    border-right: 3px solid #F8FAFC;
    border-radius: 8px;
    padding: 10px 8px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
    color: #F8FAFC;
    transition: transform 0.18s ease, background-color 0.18s ease, box-shadow 0.18s ease;
    box-sizing: border-box;
    user-select: none;
}
.parking-bay:hover {
    background: #52637A;
    transform: translateY(-3px);
    box-shadow: 0 8px 16px rgba(0, 0, 0, 0.35);
}
.bay-top { border-top: 3px solid #F8FAFC; }
.bay-bottom { border-bottom: 3px solid #F8FAFC; }
.wheel-stopper {
    width: 72%;
    height: 7px;
    background: #CBD5E1;
    border-radius: 4px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.45);
    flex-shrink: 0;
}
.road-edge-label {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 3px 8px;
    background: rgba(15, 23, 42, 0.55);
    border-radius: 5px;
    border: 1px solid rgba(248, 250, 252, 0.2);
    flex-shrink: 0;
}
.slot-code {
    color: #F8FAFC;
    font-weight: 800;
    font-size: 0.82rem;
    letter-spacing: 0.6px;
}
.led-indicator {
    width: 10px;
    height: 10px;
    border-radius: 50%;
}
.led-free { background: #10B981; box-shadow: 0 0 8px #10B981; }
.led-busy { background: #EF4444; box-shadow: 0 0 8px #EF4444; }
.bay-body {
    flex: 1;
    width: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 4px;
}
.vehicle-area {
    height: 76px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.vehicle-img {
    height: 74px;
    width: auto;
    object-fit: contain;
    filter: drop-shadow(0 5px 6px rgba(0, 0, 0, 0.55));
}
.rotate-down { transform: rotate(180deg); }
.rotate-up { transform: rotate(0deg); }
.plat-badge {
    background: #0F172A;
    color: #FFFFFF;
    font-weight: 800;
    font-size: 0.8rem;
    padding: 2px 8px;
    border-radius: 4px;
    letter-spacing: 0.5px;
    border: 1px solid #94A3B8;
}
.timer-pill {
    font-family: monospace;
    font-size: 0.72rem;
    color: #FDE047;
    background: rgba(15, 23, 42, 0.75);
    padding: 2px 6px;
    border-radius: 4px;
}
.empty-mark {
    font-size: 1.7rem;
    font-weight: 800;
    color: rgba(248, 250, 252, 0.16);
    border: 2px dashed rgba(248, 250, 252, 0.2);
    width: 44px;
    height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}
.empty-text {
    color: #86EFAC;
    font-weight: 700;
    font-size: 0.8rem;
    letter-spacing: 0.5px;
}
.empty-sub {
    color: #CBD5E1;
    font-size: 0.68rem;
    opacity: 0.75;
}
.asphalt-road {
    background: #1E293B;
    height: 36px;
    border-radius: 8px;
    margin: 12px 0;
    display: flex;
    align-items: center;
    padding: 0 24px;
}
.road-dashed-line {
    width: 100%;
    border-top: 3px dashed #FACC15;
    opacity: 0.85;
}
</style>
""", unsafe_allow_html=True)

st.logo("assets/fasilkom.png", size="large")


# =====================================================================
# TAHAP 2: SIDEBAR NAVIGASI & MENU ADMIN
# =====================================================================
st.sidebar.header("Menu")
halaman_menu = ["Home", "Parking Slot", "Parking History", "Data & Analytics"]
label_halaman_lama = {
    "Dashboard": "Home",
    "Denah Parkir": "Parking Slot",
    "Riwayat Kendaraan": "Parking History",
    "Analitik & Laporan": "Data & Analytics",
}
if st.session_state.get("nav_menu") in label_halaman_lama:
    st.session_state.nav_menu = label_halaman_lama[st.session_state.nav_menu]


halaman = st.sidebar.radio(
    "Menu utama",
    halaman_menu,
    key="nav_menu",
    label_visibility="collapsed",
)

st.markdown(
    f"""
    <style>
    section[data-testid="stSidebar"] [data-testid="stRadioOption"]::before {{
        content: "";
        flex: 0 0 26px;
        width: 26px;
        height: 26px;
        margin-right: 12px;
        background-position: center;
        background-repeat: no-repeat;
        background-size: contain;
    }}
    section[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input[type="radio"][value="0"])::before {{
        background-image: url("data:image/png;base64,{NAV_ICON_B64["Home"]}");
    }}
    section[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input[type="radio"][value="1"])::before {{
        background-image: url("data:image/png;base64,{NAV_ICON_B64["Parking Slot"]}");
    }}
    section[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input[type="radio"][value="2"])::before {{
        background-image: url("data:image/png;base64,{NAV_ICON_B64["Parking History"]}");
    }}
    section[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input[type="radio"][value="3"])::before {{
        background-image: url("data:image/png;base64,{NAV_ICON_B64["Data & Analytics"]}");
    }}
    section[data-testid="stSidebar"] [data-testid="stRadioOption"]::before {{
        background-size: 24px 24px;
    }}
    section[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {{
        display: none;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.html(
    """
    <script>
    if (!window.__smartParkingExpandSidebarOnNav) {
        window.__smartParkingExpandSidebarOnNav = true;
        document.addEventListener("click", (event) => {
            const target = event.target;
            if (!(target instanceof Element)) return;
            const option = target.closest(
                'section[data-testid="stSidebar"][data-collapsed="true"] [data-testid="stRadioOption"]'
            );
            if (!option) return;
            window.setTimeout(() => {
                const expandButton = document.querySelector('button[aria-label="Expand sidebar"]');
                if (expandButton) expandButton.click();
            }, 0);
        }, true);
    }
    </script>
    """,
    unsafe_allow_javascript=True,
)

judul_deskripsi_halaman = {
    "Home": (
        "Home",
        "Ringkasan kapasitas parkir, kondisi setiap zona, dan aktivitas kendaraan terbaru.",
    ),
    "Parking Slot": (
        "Parking Slot",
        "Pantau ketersediaan petak secara langsung dan pilih petak untuk mencatat kendaraan masuk atau keluar.",
    ),
    "Parking History": (
        "Parking History",
        "Cari, saring, dan ekspor catatan kendaraan yang telah keluar dari area parkir.",
    ),
    "Data & Analytics": (
        "Data & Analytics",
        "Tinjau tingkat keterisian, aktivitas kendaraan, pendapatan, dan kapasitas tiap zona.",
    ),
}
judul_halaman, deskripsi_halaman = judul_deskripsi_halaman[halaman]
st.title(judul_halaman)
st.caption(deskripsi_halaman)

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

if "konfirmasi_reset" not in st.session_state:
    st.session_state.konfirmasi_reset = False

st.sidebar.divider()
with st.sidebar.expander("Admin / Demo"):
    zona_demo = st.selectbox("Zona simulasi:", list(zonas.keys()), key="zona_demo")
    if st.button("Simulasi Ramai (+5)", key="simulasi_ramai"):
        tambah = zonas[zona_demo].simulasi_ramai(5)
        if tambah > 0:
            save_data(zonas, st.session_state.riwayat)
            st.session_state.notif_sidebar = ("success", f"Berhasil menambahkan {tambah} kendaraan di {zona_demo}.")
        else:
            st.session_state.notif_sidebar = ("warning", f"{zona_demo} sudah penuh.")
        st.rerun()

    if st.session_state.konfirmasi_reset:
        st.warning("Reset akan mengosongkan semua parkiran dan riwayat. Lanjutkan?")
        kolom_konfirmasi, kolom_batal = st.columns(2)
        if kolom_konfirmasi.button("Ya, reset", type="primary", key="konfirmasi_reset_ya"):
            st.session_state.zonas = init_default_zonas()
            st.session_state.riwayat = []
            st.session_state.konfirmasi_reset = False
            st.session_state.notif_sidebar = ("info", "Semua area parkiran berhasil direset.")
            save_data(st.session_state.zonas, [])
            st.rerun()
        if kolom_batal.button("Batal", key="konfirmasi_reset_batal"):
            st.session_state.konfirmasi_reset = False
            st.rerun()
    elif st.button("Reset Semua Parkiran", key="mulai_reset"):
        st.session_state.konfirmasi_reset = True
        st.rerun()


# =====================================================================
# TAHAP 3: RINGKASAN KUOTA & SISTEM REKOMENDASI ZONA OTOMATIS
# =====================================================================
if halaman == "Home":
    total_slot = sum(len(zona.slots) for zona in zonas.values())
    total_terisi = sum(zona.hitung_terisi() for zona in zonas.values())
    total_kosong = total_slot - total_terisi
    tingkat_terisi = round(total_terisi / total_slot * 100) if total_slot else 0

    st.subheader("Ringkasan area parkir")
    kolom_ringkasan = st.columns(4)
    ringkasan = [
        ("Total Kapasitas", total_slot, "Seluruh slot parkir"),
        ("Kendaraan Terparkir", total_terisi, "Slot yang sedang digunakan"),
        ("Slot Tersedia", total_kosong, "Siap digunakan"),
        ("Keterisian", f"{tingkat_terisi}%", "Kondisi saat ini"),
    ]
    for kolom, (label, nilai, keterangan) in zip(kolom_ringkasan, ringkasan):
        with kolom:
            with st.container(border=True):
                st.metric(label, nilai)
                st.caption(keterangan)

    st.subheader("Kapasitas per zona")
    kolom_zona = st.columns(len(zonas))
    zona_paling_kosong = max(zonas.values(), key=lambda zona: zona.hitung_kosong(), default=None)
    for kolom, (nama, zona) in zip(kolom_zona, zonas.items()):
        total = len(zona.slots)
        terisi = zona.hitung_terisi()
        kosong = zona.hitung_kosong()
        persentase = round(terisi / total * 100) if total else 0
        with kolom:
            with st.container(border=True):
                st.markdown(f"#### {nama}")
                st.progress(persentase, text=f"{persentase}% terisi")
                st.caption(f"{kosong} tersedia dari {total} slot")

    if zona_paling_kosong is not None and total_kosong > 0:
        st.success(
            f"**Rekomendasi:** {zona_paling_kosong.nama_zona} memiliki slot kosong terbanyak "
            f"({zona_paling_kosong.hitung_kosong()} slot)."
        )
    elif total_slot:
        st.warning("Semua zona parkir sedang penuh.")

    st.subheader("Aktivitas kendaraan terbaru")
    if st.session_state.riwayat:
        st.dataframe(pd.DataFrame(st.session_state.riwayat[:5]), hide_index=True, width="stretch")
    else:
        st.info("Belum ada kendaraan yang keluar. Aktivitas terbaru akan muncul di sini.")


# =====================================================================
# TAHAP 4: FITUR PENCARIAN LOKASI KENDARAAN
# =====================================================================
if halaman == "Parking Slot":
    total_slot_denah = sum(len(zona.slots) for zona in zonas.values())
    total_terisi_denah = sum(zona.hitung_terisi() for zona in zonas.values())
    total_kosong_denah = total_slot_denah - total_terisi_denah
    status_kolom = st.columns(3)
    status_kolom[0].metric("Total slot", total_slot_denah)
    status_kolom[1].metric("Kosong", total_kosong_denah)
    status_kolom[2].metric("Terisi", total_terisi_denah)

    st.markdown(
        '<span style="color:#059669;font-weight:700;">● Kosong</span>'
        '&nbsp;&nbsp;&nbsp;'
        '<span style="color:#DC2626;font-weight:700;">● Terisi</span>',
        unsafe_allow_html=True,
    )
    kolom_cari, kolom_filter = st.columns([1.5, 1])
    with kolom_cari:
        cari_plat = st.text_input("Cari Lokasi Kendaraan:", placeholder="Ketik plat nomor yang mau dicari...")
    with kolom_filter:
        filter_status = st.selectbox("Tampilkan petak", ["Semua petak", "Slot kosong", "Slot terisi"])
    cari_bersih = cari_plat.upper().strip()

    if cari_bersih != "":
        ketemu = False
        for nama, zona in zonas.items():
            for s in zona.slots:
                if s.kendaraan == cari_bersih:
                    biaya_berjalan = s.hitung_biaya(zona.tarif_per_jam)[1]
                    timer_teks = s.format_durasi_timer()
                    biaya_format = f"Rp{biaya_berjalan:,}".replace(",", ".")
                    st.success(
                        f"Ketemu! **{cari_bersih}** parkir di **{nama}** slot **{s.kode_slot}** "
                        f"(Masuk: {s.waktu_masuk} | Durasi berjalan: **{timer_teks}** | Estimasi biaya: **{biaya_format}**)."
                    )
                    ketemu = True

        if not ketemu:
            st.error(f"Kendaraan dengan plat **{cari_bersih}** gak ada di parkiran Fasilkom.")


# =====================================================================
# TAHAP 5: PETA VISUAL DENAH PARKIR REALISTIS (KLIK LANGSUNG PETAK)
# =====================================================================
@st.dialog("Detail Petak Parkir")
def dialog_petak_parkir(nama_zona, kode_slot):
    zona_obj = zonas[nama_zona]
    slot_obj = next((s for s in zona_obj.slots if s.kode_slot == kode_slot), None)
    if slot_obj is None:
        return

    if slot_obj.kendaraan is not None:
        durasi_jam, total_biaya = slot_obj.hitung_biaya(zona_obj.tarif_per_jam)
        timer_aktual = slot_obj.format_durasi_timer()
        biaya_str = f"Rp{total_biaya:,}".replace(",", ".")

        st.markdown(f"### Slot **{slot_obj.kode_slot}** ({nama_zona})")
        st.info(
            f"**Plat Nomor:** {slot_obj.kendaraan}\n\n"
            f"**Waktu Masuk:** {slot_obj.waktu_masuk}\n\n"
            f"**Durasi Aktual:** {timer_aktual}\n\n"
            f"**Estimasi Biaya (Bulat {durasi_jam} jam):** {biaya_str}"
        )
        if st.button("🚪 Keluarkan Kendaraan Sekarang", type="primary", width="stretch"):
            berhasil, hasil = zona_obj.kendaraan_keluar(slot_obj.kendaraan)
            if berhasil:
                st.session_state.riwayat.insert(0, hasil)
                save_data(zonas, st.session_state.riwayat)
                st.session_state.notif_sidebar = (
                    "info",
                    f"{hasil['Plat Nomor']} berhasil keluar dari {hasil['Slot']} (Durasi: {hasil['Durasi']}, Biaya: {hasil['Biaya']})."
                )
                st.rerun()
    else:
        st.markdown(f"### Slot **{slot_obj.kode_slot}** — Tersedia")
        st.write(f"Zona: **{nama_zona}** (Tarif: Rp{zona_obj.tarif_per_jam:,}/jam)".replace(",", "."))
        plat_baru = st.text_input("Masukkan Plat Nomor:", placeholder="Contoh: B 1234 UI", key=f"input_{kode_slot}")
        if st.button("✅ Parkirkan di Slot Ini", type="primary", width="stretch"):
            plat_ok = plat_baru.upper().strip()
            if plat_ok == "":
                st.error("Isi plat nomor terlebih dahulu.")
            else:
                sudah_ada = any(s.kendaraan == plat_ok for z in zonas.values() for s in z.slots)
                if sudah_ada:
                    st.error(f"Kendaraan {plat_ok} sudah terparkir di area Fasilkom!")
                else:
                    slot_obj.isi_slot(plat_ok)
                    save_data(zonas, st.session_state.riwayat)
                    st.session_state.notif_sidebar = ("success", f"Berhasil masuk ke {nama_zona} (Slot {slot_obj.kode_slot})")
                    st.rerun()

# CSS agar tombol Streamlit menyatu transparan tepat menutupi kartu petak parkir (tanpa tombol terpisah)
st.markdown("""
<style>
div[data-testid="stVerticalBlock"]:has(> div.element-container .parking-bay-card) {
    position: relative;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .parking-bay-card) > div.element-container:has(button) {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 205px;
    z-index: 10;
    margin: 0 !important;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .parking-bay-card) > div.element-container:has(button) button {
    width: 100% !important;
    height: 205px !important;
    opacity: 0 !important;
    cursor: pointer !important;
    padding: 0 !important;
    margin: 0 !important;
    border: none !important;
}
.parking-bay-card {
    height: 205px;
    background: #475569;
    border-left: 3px solid #F8FAFC;
    border-right: 3px solid #F8FAFC;
    border-radius: 8px;
    padding: 10px 8px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    color: #F8FAFC;
    box-sizing: border-box;
    transition: transform 0.18s ease, background-color 0.18s ease, box-shadow 0.18s ease;
}
div[data-testid="stVerticalBlock"]:has(> div.element-container .parking-bay-card):hover .parking-bay-card {
    background: #52637A;
    transform: translateY(-3px);
    box-shadow: 0 8px 16px rgba(0, 0, 0, 0.35);
}
</style>
""", unsafe_allow_html=True)

def tampilkan_peta_slot(filter_status):
    tab_zona = st.tabs(list(zonas.keys()))

    script_timer = """
    <script>
    function updateTimers() {
        const now = new Date();
        document.querySelectorAll('.timer-pill[data-masuk]').forEach(el => {
            const masukStr = el.getAttribute('data-masuk').replace(' ', 'T');
            const tarif = parseInt(el.getAttribute('data-tarif'), 10);
            const masukDate = new Date(masukStr);
            const totalDetik = Math.max(0, Math.floor((now - masukDate) / 1000));

            const jam = String(Math.floor(totalDetik / 3600)).padStart(2, '0');
            const menit = String(Math.floor((totalDetik % 3600) / 60)).padStart(2, '0');
            const detik = String(totalDetik % 60).padStart(2, '0');

            const jamBulat = Math.max(1, Math.ceil(totalDetik / 3600));
            const biaya = (jamBulat * tarif).toLocaleString('id-ID');

            el.textContent = `⏱ ${jam}j ${menit}m ${detik}d • Rp${biaya}`;
        });
    }
    if (window.parkingTimerInterval) clearInterval(window.parkingTimerInterval);
    window.parkingTimerInterval = setInterval(updateTimers, 1000);
    updateTimers();
    </script>
    """

    for tab, (nama, zona) in zip(tab_zona, zonas.items()):
        with tab:
            is_mobil = "Mobil" in nama
            img_b64 = IMG_MOBIL_B64 if is_mobil else IMG_MOTOR_B64
            slots_zona = zona.slots
            if filter_status == "Slot kosong":
                slots_zona = [slot for slot in slots_zona if slot.kendaraan is None]
            elif filter_status == "Slot terisi":
                slots_zona = [slot for slot in slots_zona if slot.kendaraan is not None]

            st.markdown('<div style="background:#334155; border-radius:18px; padding:20px; border:4px solid #CBD5E1;">', unsafe_allow_html=True)

            if not slots_zona:
                st.info(f"Tidak ada petak yang cocok dengan filter di {nama}.")

            for row_idx in range(0, len(slots_zona), 5):
                baris_slots = slots_zona[row_idx:row_idx + 5]
                is_baris_atas = (row_idx // 5) % 2 == 0
                kelas_bay = "bay-top" if is_baris_atas else "bay-bottom"
                kelas_rotasi = "rotate-down" if is_baris_atas else "rotate-up"

                cols = st.columns(5)
                for col, slot in zip(cols, baris_slots):
                    with col:
                        terisi = slot.kendaraan is not None
                        led_cls = "led-busy" if terisi else "led-free"
                        stopper_html = '<div class="wheel-stopper"></div>'
                        road_edge_label = f'<div class="road-edge-label"><span class="slot-code">{slot.kode_slot}</span><span class="led-indicator {led_cls}"></span></div>'

                        if terisi:
                            timer_slot = slot.format_durasi_timer()
                            _, biaya_slot = slot.hitung_biaya(zona.tarif_per_jam)
                            biaya_str = f"Rp{biaya_slot:,}".replace(",", ".")
                            ikon_html = (
                                f'<img src="data:image/png;base64,{img_b64}" class="vehicle-img {kelas_rotasi}">'
                                if img_b64 else f'<div style="font-size:2rem;">{"🚗" if is_mobil else "🏍️"}</div>'
                            )
                            body_html = f'<div class="bay-body"><div class="vehicle-area">{ikon_html}</div><div class="plat-badge">{slot.kendaraan}</div><div class="timer-pill" data-masuk="{slot.waktu_masuk}" data-tarif="{zona.tarif_per_jam}">⏱ {timer_slot} • {biaya_str}</div></div>'
                        else:
                            body_html = '<div class="bay-body"><div class="vehicle-area"><span class="empty-mark">P</span></div><div class="empty-text">KOSONG</div><div class="empty-sub">Klik petak untuk isi</div></div>'

                        inner_html = f"{stopper_html}{body_html}{road_edge_label}" if is_baris_atas else f"{road_edge_label}{body_html}{stopper_html}"

                        # Render visual kartu petak + tombol transparan tepat di atasnya
                        st.markdown(f'<div class="parking-bay-card {kelas_bay}">{inner_html}</div>', unsafe_allow_html=True)
                        if st.button(f"Buka petak {slot.kode_slot}", key=f"hit_{nama}_{slot.kode_slot}"):
                            dialog_petak_parkir(nama, slot.kode_slot)

                if is_baris_atas and (row_idx + 5) < len(slots_zona):
                    st.markdown('<div class="asphalt-road"><div class="road-dashed-line"></div></div>', unsafe_allow_html=True)

            st.markdown('</div>', unsafe_allow_html=True)

    st.html(script_timer, unsafe_allow_javascript=True)

if halaman == "Parking Slot":
    st.subheader("Slot Parkir Real-Time")
    tampilkan_peta_slot(filter_status)


# =====================================================================
# TAHAP 6: ANALITIK & RIWAYAT KENDARAAN
# =====================================================================
if halaman == "Data & Analytics":
    riwayat = st.session_state.riwayat
    df_kepadatan = buat_dataframe_kepadatan(zonas)
    total_keluar = len(riwayat)
    total_pendapatan = sum(
        int(item.get("Biaya", "Rp0").replace("Rp", "").replace(".", "").replace(",", "").strip() or 0)
        for item in riwayat
    )
    durasi_detik = [
        max(
            0,
            (
                datetime.strptime(item["Waktu Keluar"], "%Y-%m-%d %H:%M:%S")
                - datetime.strptime(item["Waktu Masuk"], "%Y-%m-%d %H:%M:%S")
            ).total_seconds(),
        )
        for item in riwayat
        if item.get("Waktu Keluar") and item.get("Waktu Masuk")
    ]
    rata_rata_detik = int(sum(durasi_detik) / len(durasi_detik)) if durasi_detik else 0
    rata_rata_durasi = f"{rata_rata_detik // 3600}j {(rata_rata_detik % 3600) // 60}m"
    tingkat_terisi = round(
        sum(zona.hitung_terisi() for zona in zonas.values())
        / sum(len(zona.slots) for zona in zonas.values())
        * 100
    ) if any(zona.slots for zona in zonas.values()) else 0

    st.subheader("Ringkasan performa")
    metrik_analitik = st.columns(4)
    metrik_analitik[0].metric("Keterisian saat ini", f"{tingkat_terisi}%")
    metrik_analitik[1].metric("Kendaraan keluar", total_keluar)
    metrik_analitik[2].metric("Pendapatan tercatat", f"Rp{total_pendapatan:,}".replace(",", "."))
    metrik_analitik[3].metric("Rata-rata durasi parkir", rata_rata_durasi)

    kolom_kepadatan, kolom_pendapatan = st.columns(2)
    with kolom_kepadatan:
        st.subheader("Kepadatan per zona")
        st.bar_chart(df_kepadatan.set_index("Zona Parkir")[["Terisi", "Kosong"]])
    with kolom_pendapatan:
        st.subheader("Pendapatan harian")
        if riwayat:
            df_riwayat = pd.DataFrame(riwayat)
            df_riwayat["Tanggal"] = pd.to_datetime(df_riwayat["Waktu Keluar"]).dt.strftime("%Y-%m-%d")
            df_riwayat["Pendapatan"] = df_riwayat["Biaya"].map(
                lambda biaya: int(biaya.replace("Rp", "").replace(".", "").replace(",", "").strip() or 0)
            )
            pendapatan_harian = (
                df_riwayat.groupby("Tanggal", as_index=False)["Pendapatan"]
                .sum()
                .sort_values("Tanggal")
                .set_index("Tanggal")
            )
            st.bar_chart(pendapatan_harian)
        else:
            st.info("Grafik pendapatan akan muncul setelah kendaraan keluar tercatat.")

    st.subheader("Rincian kapasitas")
    st.dataframe(df_kepadatan, hide_index=True, width="stretch")

elif halaman == "Parking History":
    st.subheader("Riwayat Kendaraan Keluar")
    riwayat = st.session_state.riwayat
    zona_opsi = ["Semua zona"] + list(zonas.keys())
    kolom_cari, kolom_zona, kolom_periode = st.columns([1.4, 1, 1])
    with kolom_cari:
        cari_riwayat = st.text_input("Cari plat nomor", placeholder="Contoh: B 1234 UI")
    with kolom_zona:
        zona_riwayat = st.selectbox("Filter zona", zona_opsi)
    with kolom_periode:
        periode_riwayat = st.selectbox(
            "Rentang waktu",
            ["Semua waktu", "Hari ini", "7 hari terakhir", "30 hari terakhir"],
        )

    batas_tanggal = {
        "Hari ini": datetime.now().date(),
        "7 hari terakhir": datetime.now().date() - timedelta(days=6),
        "30 hari terakhir": datetime.now().date() - timedelta(days=29),
    }.get(periode_riwayat)
    cari_riwayat_bersih = cari_riwayat.upper().strip()
    riwayat_terfilter = []
    for item in riwayat:
        if cari_riwayat_bersih and cari_riwayat_bersih not in item.get("Plat Nomor", "").upper():
            continue
        if zona_riwayat != "Semua zona" and item.get("Zona") != zona_riwayat:
            continue
        waktu_keluar = datetime.strptime(item["Waktu Keluar"], "%Y-%m-%d %H:%M:%S")
        if batas_tanggal is not None and waktu_keluar.date() < batas_tanggal:
            continue
        riwayat_terfilter.append(item)

    total_pendapatan_riwayat = sum(
        int(item.get("Biaya", "Rp0").replace("Rp", "").replace(".", "").replace(",", "").strip() or 0)
        for item in riwayat_terfilter
    )
    metrik_riwayat = st.columns(3)
    metrik_riwayat[0].metric("Transaksi ditemukan", len(riwayat_terfilter))
    metrik_riwayat[1].metric(
        "Total pendapatan",
        f"Rp{total_pendapatan_riwayat:,}".replace(",", "."),
    )
    metrik_riwayat[2].metric(
        "Zona terpantau",
        len({item.get("Zona") for item in riwayat_terfilter if item.get("Zona")}),
    )

    kolom_tabel, kolom_ekspor = st.columns([4, 1])
    with kolom_tabel:
        st.caption(f"Menampilkan {len(riwayat_terfilter)} dari {len(riwayat)} transaksi.")
    with kolom_ekspor:
        st.download_button(
            "Unduh CSV",
            data=pd.DataFrame(riwayat_terfilter).to_csv(index=False).encode("utf-8-sig"),
            file_name="riwayat_parkir.csv",
            mime="text/csv",
            disabled=not riwayat_terfilter,
            width="stretch",
        )

    if riwayat_terfilter:
        st.dataframe(pd.DataFrame(riwayat_terfilter), hide_index=True, width="stretch")
    else:
        st.info("Tidak ada transaksi yang cocok. Coba ubah kata pencarian atau filter.")