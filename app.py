import os
import json
import math
import sqlite3
from datetime import datetime
import pandas as pd
import streamlit as st
from groq import Groq
from io import BytesIO
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (  
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.textlabels import Label
from xml.sax.saxutils import escape
# =========================================================
# SEJARAH BEAT AI - Versi individu dengan dashboard animasi
# =========================================================

st.set_page_config(
    page_title="SEJARAH BEAT AI",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_NAME = "sejarah_beat.db"
MODEL_GROQ = "openai/gpt-oss-120b"

# ------------------------- NOTA TAMADUN -------------------------

NOTA_TAMADUN = {
    "Mesopotamia": {
        "lokasi": "Lembah Sungai Tigris dan Euphrates, Asia Barat (kawasan Iraq moden).",
        "pengenalan": """
Mesopotamia bermaksud kawasan di antara dua sungai, iaitu Sungai Tigris dan Sungai Euphrates.
Kawasan ini mempunyai tanah aluvium yang subur hasil mendapan sungai. Keadaan tersebut
menggalakkan kegiatan pertanian dan pembentukan petempatan kekal. Antara pusat bandar
awal yang penting ialah Ur, Uruk dan Lagash. Perkembangan petempatan menjadi bandar
mendorong kemunculan organisasi politik, ekonomi, sosial dan keagamaan yang lebih tersusun.
""",
        "pemerintahan": """
Mesopotamia terkenal dengan kemunculan negara kota. Setiap negara kota mempunyai
pemerintah, kawasan pertanian, tembok pertahanan dan pusat keagamaan sendiri. Pemerintah
bertanggungjawab mengurus pentadbiran, keselamatan, pengairan dan kegiatan ekonomi.
Dalam beberapa zaman, pemerintah menggunakan gelaran raja dan mengukuhkan kuasa melalui
sokongan golongan agama serta tentera. Empayar seperti Akkad dan Babylon kemudiannya
menyatukan wilayah yang lebih luas di bawah satu pemerintahan.
""",
        "masyarakat": """
Masyarakat Mesopotamia mempunyai susunan sosial yang berhierarki. Golongan pemerintah
dan pendeta berada pada kedudukan tinggi, diikuti pegawai, pedagang, artisan, petani dan
buruh. Hamba turut wujud dalam sesetengah masyarakat. Pembahagian tugas ini menunjukkan
masyarakat semakin kompleks apabila bandar, institusi agama dan kegiatan perdagangan
berkembang.
""",
        "ekonomi": """
Pertanian merupakan asas ekonomi Mesopotamia. Penduduk menanam barli, gandum dan
tanaman lain dengan bantuan sistem pengairan yang menyalurkan air sungai ke kawasan
pertanian. Mereka juga menternak haiwan, menghasilkan tembikar, tekstil dan barangan
logam. Kedudukan Mesopotamia yang menjadi persimpangan laluan darat dan sungai
menggalakkan perdagangan dengan kawasan lain. Oleh sebab kekurangan bahan mentah
tertentu seperti kayu dan batu, penduduk menjalankan pertukaran barangan.
""",
        "sumbangan": """
Sumbangan utama Mesopotamia termasuk penciptaan sistem tulisan kuneiform yang pada
peringkat awal digunakan untuk merekod urusan ekonomi dan pentadbiran. Tulisan ini
kemudiannya digunakan dalam karya sastera, undang-undang dan ilmu pengetahuan.
Masyarakat Mesopotamia turut membangunkan sistem nombor berasaskan 60, yang
pengaruhnya masih dapat dilihat dalam pembahagian 60 minit sejam dan 60 saat seminit.
Mereka menghasilkan perkembangan dalam matematik, astronomi, seni bina dan
perundangan. Kod Hammurabi dari Babylon menjadi contoh penting pengumpulan undang-undang
bertulis, walaupun peraturan dan hukumannya berbeza mengikut kedudukan sosial.
""",
        "fakta": [
            "Mesopotamia terletak di antara Sungai Tigris dan Sungai Euphrates.",
            "Kuneiform ialah sistem tulisan yang berkembang di Mesopotamia.",
            "Masyarakatnya membangunkan sistem pengairan dan negara kota.",
            "Kod Hammurabi dikaitkan dengan pemerintahan Babylon.",
            "Sistem nombor berasaskan 60 mempengaruhi pembahagian masa."
        ]
    },
    "Mesir Purba": {
        "lokasi": "Lembah dan delta Sungai Nil, Afrika Timur Laut.",
        "pengenalan": """
Tamadun Mesir Purba berkembang di sepanjang Sungai Nil. Banjir tahunan sungai membawa
mendapan lumpur yang menyuburkan tanah dan membolehkan pertanian dijalankan secara
berterusan. Sungai Nil juga menjadi laluan pengangkutan dan perdagangan. Keadaan geografi
yang dikelilingi gurun di banyak bahagian membantu memberikan perlindungan semula jadi,
manakala sungai menjadi nadi kehidupan masyarakat.
""",
        "pemerintahan": """
Mesir Purba diperintah oleh firaun yang dianggap mempunyai kedudukan suci dan kuasa
politik serta keagamaan. Pemerintahan berpusat membolehkan kerajaan mengurus kutipan
cukai, tenaga buruh, pertanian, pembinaan monumen dan pertahanan. Pentadbiran dibantu
oleh wazir, jurutulis, pegawai wilayah dan golongan pendeta. Mesir melalui beberapa
zaman kerajaan utama, termasuk Kerajaan Lama, Kerajaan Pertengahan dan Kerajaan Baharu.
""",
        "masyarakat": """
Masyarakat Mesir Purba tersusun secara hierarki. Firaun berada di puncak, diikuti
golongan bangsawan, pegawai, pendeta dan jurutulis. Tukang mahir, pedagang dan petani
membentuk sebahagian besar masyarakat. Buruh pula terlibat dalam pelbagai kerja,
termasuk pembinaan. Jurutulis mempunyai peranan penting kerana kebolehan membaca dan
menulis diperlukan untuk merekod cukai, hasil pertanian, arahan kerajaan dan kegiatan
keagamaan.
""",
        "ekonomi": """
Pertanian menjadi kegiatan ekonomi utama dengan tanaman seperti gandum dan barli.
Penduduk menggunakan Sungai Nil untuk pengairan, pengangkutan dan perdagangan.
Penternakan, pembuatan tembikar, tekstil, perhiasan dan pertukangan turut berkembang.
Kerajaan mengurus hasil pertanian dan mengumpulkan cukai untuk menyokong pentadbiran,
tentera serta projek pembinaan. Mesir juga berdagang dengan wilayah Nubia, Levant dan
kawasan Mediterranean bagi mendapatkan bahan mentah serta barangan mewah.
""",
        "sumbangan": """
Mesir Purba terkenal dengan tulisan hieroglif yang digunakan pada monumen, makam dan
dokumen. Masyarakatnya menghasilkan kemajuan dalam matematik, perubatan, astronomi dan
kalendar. Pengetahuan geometri membantu kerja ukur tanah serta pembinaan. Piramid dan
kuil menunjukkan kemahiran seni bina, kejuruteraan dan organisasi tenaga kerja.
Masyarakat Mesir turut mengembangkan teknik mumifikasi yang berkait dengan kepercayaan
tentang kehidupan selepas mati. Papirus digunakan sebagai bahan untuk menulis.
""",
        "fakta": [
            "Sungai Nil menjadi sumber utama pertanian dan pengangkutan Mesir Purba.",
            "Firaun ialah pemerintah tertinggi Mesir Purba.",
            "Hieroglif merupakan sistem tulisan Mesir Purba.",
            "Piramid menunjukkan kemajuan seni bina dan kejuruteraan.",
            "Masyarakat Mesir mengembangkan ilmu perubatan, matematik dan astronomi."
        ]
    },
    "Indus": {
        "lokasi": "Lembah Sungai Indus, khususnya kawasan Pakistan dan barat laut India moden.",
        "pengenalan": """
Tamadun Indus berkembang di lembah Sungai Indus dan kawasan sekitarnya. Antara
petempatan bandar terpenting ialah Harappa dan Mohenjo-Daro. Bandar-bandar ini
menunjukkan perancangan yang teratur, termasuk jalan yang tersusun, kawasan kediaman
dan sistem saliran. Perkembangan tamadun ini banyak bergantung pada pertanian,
perdagangan dan pengurusan sumber air.
""",
        "pemerintahan": """
Bukti arkeologi menunjukkan bandar-bandar Indus mempunyai perancangan dan piawaian
pembinaan yang seragam. Walau bagaimanapun, bentuk pemerintahan dan identiti pemerintah
tamadun ini masih belum dapat dipastikan sepenuhnya kerana tulisan Indus belum berjaya
ditafsirkan. Tiada bukti jelas yang membolehkan ahli sejarah menyimpulkan bahawa
pemerintahan mereka sama seperti kerajaan beraja di Mesir atau Mesopotamia.
""",
        "masyarakat": """
Masyarakat Indus tinggal di bandar dan kawasan pertanian. Mereka terdiri daripada
petani, pedagang, tukang dan pengusaha pelbagai barangan. Penemuan rumah, alat
pertukangan, manik, meterai dan tembikar menunjukkan kegiatan masyarakat yang pelbagai.
Piawaian saiz bata dan alat timbang pula mencadangkan wujudnya aturan bersama dalam
pembinaan serta perdagangan.
""",
        "ekonomi": """
Pertanian menjadi asas ekonomi dengan tanaman seperti gandum, barli dan kapas.
Penduduk turut menternak haiwan dan menghasilkan tembikar, barang kemas serta manik.
Meterai yang ditemui di tapak arkeologi menunjukkan kegiatan perdagangan dan urusan
barangan. Hubungan perdagangan dipercayai berlaku dengan kawasan lain termasuk
Mesopotamia. Sungai dan laluan darat membantu pergerakan manusia serta barangan.
""",
        "sumbangan": """
Antara pencapaian paling menonjol ialah perancangan bandar yang sistematik. Mohenjo-Daro
dan Harappa mempunyai jalan yang tersusun, sistem perparitan dan saliran yang maju,
serta penggunaan bata dengan ukuran yang hampir seragam. Masyarakat Indus juga
menghasilkan meterai, tembikar, perhiasan dan sistem ukuran. Tulisan Indus ditemui pada
meterai dan objek lain, tetapi sehingga kini masih belum dapat dibaca dengan pasti.
Oleh itu, tafsiran tentang bahasa dan pentadbiran mereka perlu dibuat secara berhati-hati.
""",
        "fakta": [
            "Harappa dan Mohenjo-Daro ialah bandar penting Tamadun Indus.",
            "Bandar Indus mempunyai sistem saliran dan perancangan jalan yang teratur.",
            "Pertanian dan perdagangan menyokong ekonomi masyarakat Indus.",
            "Tulisan Indus masih belum dapat ditafsirkan dengan pasti.",
            "Bata dengan ukuran seragam digunakan dalam pembinaan."
        ]
    },
    "Huang He": {
        "lokasi": "Lembah Sungai Huang He atau Sungai Kuning di utara China.",
        "pengenalan": """
Tamadun awal China berkembang di lembah Sungai Huang He. Sungai ini membawa mendapan
tanah halus berwarna kekuningan yang menyuburkan kawasan pertanian, tetapi banjirnya
juga boleh membawa kemusnahan. Petempatan pertanian berkembang menjadi masyarakat
yang lebih tersusun. Antara dinasti awal yang sering dibincangkan ialah Xia, Shang
dan Zhou, dengan bukti arkeologi yang sangat penting khususnya bagi Dinasti Shang.
""",
        "pemerintahan": """
Sistem pemerintahan China awal berkembang melalui dinasti. Raja mempunyai kuasa
politik, ketenteraan dan keagamaan. Semasa Dinasti Zhou, konsep Mandat dari Syurga
digunakan untuk menjelaskan bahawa pemerintah memperoleh hak memerintah selagi
menjalankan tanggungjawab dengan baik. Jika pemerintah zalim atau gagal menjaga
kesejahteraan rakyat, pemerintahannya boleh dianggap kehilangan mandat tersebut.
Pentadbiran turut melibatkan golongan bangsawan dan pegawai.
""",
        "masyarakat": """
Masyarakat China awal mempunyai susunan sosial yang merangkumi pemerintah, golongan
bangsawan, petani, artisan dan pedagang. Keluarga serta penghormatan kepada nenek
moyang memainkan peranan penting dalam kehidupan sosial dan keagamaan. Petani
menyumbang hasil makanan, manakala artisan menghasilkan peralatan gangsa, tembikar
dan barangan harian. Golongan pemerintah menggunakan hasil pertanian dan sokongan
masyarakat untuk mengekalkan kuasa.
""",
        "ekonomi": """
Pertanian merupakan asas ekonomi dengan penanaman bijirin seperti sekoi di utara
China. Penternakan dan pembuatan barangan turut dijalankan. Kemahiran menghasilkan
gangsa berkembang, khususnya untuk bekas ritual, senjata dan peralatan. Sungai
membekalkan air dan tanah subur, tetapi masyarakat juga perlu menangani risiko
banjir. Perdagangan dan pertukaran barangan menghubungkan kawasan petempatan yang
berbeza.
""",
        "sumbangan": """
Tamadun China awal menyumbang kepada perkembangan teknologi gangsa, tulisan dan
amalan ritual. Tulang oracle dari zaman Shang mempunyai tulisan yang digunakan
dalam proses ramalan dan menjadi bukti penting perkembangan tulisan Cina awal.
Kemahiran pertukangan gangsa menghasilkan bekas dan peralatan yang rumit. Konsep
Mandat dari Syurga pada zaman Zhou pula memberi asas pemikiran tentang tanggungjawab
moral pemerintah. Perkembangan pertanian dan pengurusan sungai turut membentuk
kehidupan masyarakat China.
""",
        "fakta": [
            "Tamadun Huang He berkembang di lembah Sungai Kuning di utara China.",
            "Dinasti Shang meninggalkan bukti tulisan pada tulang oracle.",
            "Masyarakat China awal terkenal dengan kemahiran menghasilkan gangsa.",
            "Dinasti Zhou memperkenalkan konsep Mandat dari Syurga.",
            "Pertanian menjadi asas ekonomi masyarakat di lembah Huang He."
        ]
    }
}

# ------------------------- DATABASE -------------------------

def sediakan_database():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS rekod (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_kumpulan TEXT,
            tajuk_lagu TEXT,
            subtopik TEXT,
            markah INTEGER,
            fakta INTEGER,
            kelengkapan INTEGER,
            kreativiti INTEGER,
            susunan INTEGER,
            tarikh TEXT
        )
    """)
    sedia = {row[1] for row in cur.execute("PRAGMA table_info(rekod)").fetchall()}
    

    tambahan = {
        "kekuatan": "TEXT",
        "semakan_fakta": "TEXT",
        "cadangan": "TEXT",
        "nama_murid": "TEXT",
        "kelas": "TEXT",
        "tamadun": "TEXT",
        "lirik": "TEXT",
        "percubaan": "INTEGER DEFAULT 1"
    }

    for nama, jenis in tambahan.items():
        if nama not in sedia:
            cur.execute(f"ALTER TABLE rekod ADD COLUMN {nama} {jenis}")

    conn.commit()
    conn.close()

sediakan_database()

# ------------------------- REKA BENTUK -------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=DM+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background:
      radial-gradient(circle at 12% 8%, rgba(194,143,65,.16), transparent 25%),
      radial-gradient(circle at 88% 20%, rgba(116,75,35,.12), transparent 25%),
      linear-gradient(135deg, #f7f0df 0%, #eee1c6 48%, #f8f2e5 100%);
    color: #342416;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.block-container { padding-top: 1.4rem; max-width: 1250px; }
h1, h2, h3 { color: #4b2e18; }
.hero {
    position: relative; overflow: hidden; padding: 2.2rem 1.5rem;
    border: 1px solid rgba(220,178,104,.7); border-radius: 24px;
    background: linear-gradient(115deg, #2c1b12 0%, #59371d 55%, #8a5a2b 100%);
    color: #fff4d8; text-align: center;
    box-shadow: 0 15px 35px rgba(67,39,17,.22);
    animation: fadeUp .9s ease both;
}
.hero:before, .hero:after {
    content: "✦"; position: absolute; color: rgba(255,220,151,.45);
    font-size: 2rem; animation: float 5s ease-in-out infinite;
}
.hero:before { left: 8%; top: 18%; }
.hero:after { right: 9%; bottom: 15%; animation-delay: 1.5s; }

.hero h1 {
    background: linear-gradient(
        90deg,
        #fff0bd,
        #e7b85c,
        #fff8dc,
        #d99a36,
        #fff0bd
    );
    background-size: 200% auto;
    color: transparent;
    background-clip: text;
    -webkit-background-clip: text;
    font-family: 'Cinzel', serif;
    letter-spacing: 4px;
    font-size: clamp(1.8rem, 4vw, 3.2rem);
    margin: 0;
    animation: titleShimmer 5s linear infinite;
    text-shadow: 0 0 20px rgba(255,207,119,.2);
}

@keyframes titleShimmer {
    to {
        background-position: 200% center;
    }
}

.hero p { color: #f5e6c8; font-size: 1.03rem; margin: .65rem 0 0; }
@keyframes fadeUp { from {opacity:0; transform:translateY(18px)} to {opacity:1; transform:translateY(0)} }
@keyframes float { 0%,100% {transform:translateY(0) rotate(0)} 50% {transform:translateY(-13px) rotate(18deg)} }
@keyframes shimmer { 0% {background-position:-200% 0} 100% {background-position:200% 0} }
.section-label {
    display:inline-block; padding:.38rem .8rem; border-radius:999px;
    background:#ead5ad; color:#6a421f; font-weight:700; font-size:.78rem;
    letter-spacing:1px; text-transform:uppercase; margin-bottom:.5rem;
}
.info-card {
    background:rgba(255,250,239,.88); border:1px solid #dec79f;
    border-radius:18px; padding:1.05rem 1.15rem; margin:.3rem 0 .8rem;
    box-shadow:0 6px 18px rgba(82,53,23,.07);
}
.note-card {
    background:#fffaf0; border-left:5px solid #b7833e; border-radius:12px;
    padding:1rem 1.15rem; margin:.65rem 0; line-height:1.72;
}
div.stButton > button {
    border-radius:13px; border:1px solid #b88b4e; background:linear-gradient(120deg,#fff7e7,#ead5ad);
    color:#4a2c16; font-weight:700; min-height:3rem; transition:all .22s ease;
}
div.stButton > button:hover {
    transform:translateY(-3px); box-shadow:0 8px 18px rgba(89,55,29,.2);
    border-color:#8e5d2b; color:#3a2111;
}
div[data-testid="stFormSubmitButton"] button {
    background:linear-gradient(110deg,#5a351c,#9b682f,#5a351c);
    background-size:200% 100%; color:#fff5df; border:0;
    animation:shimmer 5s linear infinite;
}
div[data-testid="stMetric"] {
    background:#fff9ec; border:1px solid #e3cfaa; border-radius:15px;
    padding:12px 14px; box-shadow:0 5px 14px rgba(75,46,24,.06);
}
[data-testid="stSidebar"] { background:linear-gradient(180deg,#2d1c13,#56371f); }
[data-testid="stSidebar"] * { color:#f8edda !important; }
.stProgress > div > div > div > div { background:#a87536; }

/* Kad tamadun interaktif */
div[data-testid="stVerticalBlockBorderWrapper"] {
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    border-radius: 16px;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-6px);
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
}

/* Gambar kad */
div[data-testid="stImage"] img {
    height: 180px;
    width: 100%;
    object-fit: cover;
    border-radius: 12px;
    transition: transform 0.3s ease;
}

/* Animasi kemunculan */
div[data-testid="stVerticalBlockBorderWrapper"] {
    animation: cardAppear 0.7s ease;
}

@keyframes cardAppear {
    from {
        opacity: 0;
        transform: translateY(15px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
</style>
""", unsafe_allow_html=True)
def bina_graf_pdf(tajuk, label_data, nilai_data, maksimum):
    lukisan = Drawing(480, 250)

    carta = VerticalBarChart()
    carta.x = 55
    carta.y = 55
    carta.height = 150
    carta.width = 390

    carta.data = [nilai_data]
    carta.categoryAxis.categoryNames = label_data
    carta.categoryAxis.labels.boxAnchor = "ne"
    carta.categoryAxis.labels.angle = 25
    carta.categoryAxis.labels.fontSize = 8

    carta.valueAxis.valueMin = 0
    carta.valueAxis.valueMax = maksimum
    carta.valueAxis.valueStep = maksimum / 5

    carta.bars[0].fillColor = colors.HexColor("#254D3A")
    carta.bars[0].strokeColor = colors.HexColor("#254D3A")

    lukisan.add(carta)

    label = Label()
    label.setOrigin(240, 225)
    label.text = tajuk
    label.fontName = "Helvetica-Bold"
    label.fontSize = 11
    label.textAnchor = "middle"

    lukisan.add(label)

    return lukisan
def paparan_hero():
    st.markdown("""
    <div class="hero">
      <h1>SEJARAH BEAT AI</h1>
      <p>✦ Meneroka Tamadun Dunia Melalui Irama ✦</p>
      <p style="font-size:.82rem;letter-spacing:2px;">BELAJAR • BERKARYA • MENILAI</p>
    </div>
    """, unsafe_allow_html=True)


def paparan_nota(nama):
    nota = NOTA_TAMADUN[nama]

    st.markdown(f"## 📜 Nota Pembelajaran: {nama}")
    st.caption(f"📍 Lokasi utama: {nota['lokasi']}")

    bahagian = [
        ("🌍 Pengenalan dan latar belakang", "pengenalan"),
        ("👑 Sistem pemerintahan", "pemerintahan"),
        ("👥 Organisasi masyarakat", "masyarakat"),
        ("💰 Kegiatan ekonomi", "ekonomi"),
        ("🏛️ Sumbangan dan pencapaian", "sumbangan")
    ]

    for tajuk, kunci in bahagian:
        with st.expander(
            tajuk,
            expanded=(kunci == "pengenalan")
        ):
            st.markdown(
                f"<div class='note-card'>{nota[kunci].strip()}</div>",
                unsafe_allow_html=True
            )

    with st.expander("⭐ FAKTA MENARIK TENTANG TAMADUN"):
        st.markdown(
            """
            <div class='info-card'>
                <h4>💡 Tahukah Anda?</h4>
                <p>Kenali fakta penting berikut untuk membantu
                menghasilkan lirik lagu sejarah yang tepat.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        for i, fakta in enumerate(nota["fakta"], start=1):
            st.markdown(
                f"**{i}.** {fakta}"
            )
# ------------------------- SIDEBAR -------------------------

paparan_hero()
with st.sidebar:
    st.markdown("## 🎵 SEJARAH BEAT AI")
    peranan = st.radio("Pilih ruang", ["Murid", "Guru"], horizontal=False)
    st.markdown("---")
    st.caption("Platform pembelajaran sejarah berasaskan kreativiti dan kecerdasan buatan.")

# ------------------------- RUANG MURID -------------------------

if peranan == "Murid":
    st.markdown("<div class='section-label'>Ruang pembelajaran</div>", unsafe_allow_html=True)
    st.markdown("## Pilih tamadun untuk mula meneroka")
    st.write("Klik salah satu kad di bawah. Nota rujukan guru akan dipaparkan secara automatik.")

    
    if "tamadun_dipilih" not in st.session_state:
        st.session_state.tamadun_dipilih = "Mesopotamia"

    gambar_emoji = {
        "Mesopotamia": "🏛️",
        "Mesir Purba": "𓂀",
        "Indus": "🏺",
        "Huang He": "🐉"
    }

    penerangan_ringkas = {
        "Mesopotamia": "Tulisan kuneiform, negara kota dan Kod Hammurabi.",
        "Mesir Purba": "Sungai Nil, firaun, hieroglif dan piramid.",
        "Indus": "Bandar terancang, saliran dan perdagangan.",
        "Huang He": "Dinasti awal, tulisan oracle dan gangsa."
    }

    
    gambar_tamadun = {
        "Mesopotamia": "https://commons.wikimedia.org/wiki/Special:FilePath/Ziggurat_of_Ur.jpg",
        "Mesir Purba": "https://commons.wikimedia.org/wiki/Special:FilePath/Great_Pyramid_of_Giza.jpg",
        "Indus": "https://commons.wikimedia.org/wiki/Special:FilePath/Mohenjo-daro.jpg",
       "Huang He": "https://commons.wikimedia.org/wiki/Special:FilePath/Hukou_Waterfall.jpg"
    }

    cols = st.columns(4)

    for i, nama in enumerate(NOTA_TAMADUN.keys()):
        with cols[i]:
            with st.container(border=True):
                st.image(
                    gambar_tamadun[nama],
                    use_container_width=True
                )
                st.markdown(
                    f"<div style='text-align:center; padding:12px;'>"
                    f"<div style='font-size:55px;'>{gambar_emoji[nama]}</div>"
                    f"<h3>{nama}</h3>"
                    f"<p style='min-height:65px;'>{penerangan_ringkas[nama]}</p>"
                    f"</div>",
                    unsafe_allow_html=True
                )

                if st.button(
                    "Pilih Tamadun",
                    key=f"pilih_{nama}",
                    use_container_width=True
                ):
                    st.session_state.tamadun_dipilih = nama
                    st.rerun()

    tamadun = st.session_state.tamadun_dipilih
    st.markdown("---")
    paparan_nota(tamadun)

    st.markdown("---")
    st.markdown("## 🎤 Hasilkan lagu sejarah")
    st.info(f"Tamadun yang dipilih: **{tamadun}**. Nota di atas akan digunakan sebagai rujukan penilaian AI.")
    with st.form("borang_murid"):
        nama_murid = st.text_input("Nama penuh murid", placeholder="Masukkan nama seperti dalam rekod")
        kelas = st.text_input("Kelas", placeholder="Contoh: 2 Bestari")
        tajuk_lagu = st.text_input("Tajuk lagu", placeholder="Masukkan tajuk lagu sejarah")
        lirik = st.text_area("Lirik lagu", height=260, max_chars=12000,
                             placeholder="Tampal lirik lagu sejarah yang telah dihasilkan di sini...")
        hantar = st.form_submit_button("✨ Hantar lirik untuk penilaian AI", use_container_width=True)

    if hantar:
        if not nama_murid.strip() or not kelas.strip() or not tajuk_lagu.strip() or not lirik.strip():
            st.warning("Sila lengkapkan nama, kelas, tajuk lagu dan lirik.")
        else:
            api_key = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY", ""))
            if not api_key:
                st.error("GROQ_API_KEY belum ditetapkan. Sila semak fail .streamlit/secrets.toml.")
            else:
                with st.spinner("AI sedang meneliti fakta sejarah, kelengkapan, kreativiti dan susunan lirik..."):
                    try:
                        client = Groq(api_key=api_key)
                        nota_penuh = "\n\n".join(
                            [f"{k.upper()}:\n{v}" for k, v in NOTA_TAMADUN[tamadun].items() if isinstance(v, str)]
                        )
                        prompt = f"""
Anda ialah penilai pendidikan Sejarah. Nilai lirik murid berdasarkan nota rujukan di bawah.
Jangan mereka fakta. Jika fakta tidak dapat disahkan daripada nota, nyatakan bahawa murid perlu menyemaknya.
Berikan skor integer mengikut had: fakta 40, kelengkapan 25, kreativiti 20, susunan 15.
Jumlah markah mestilah jumlah empat skor tersebut dan tidak melebihi 100.
Nilai secara adil, membina dan sesuai untuk murid sekolah.

ARAHAN MAKLUM BALAS:
- Setiap bahagian maklum balas mestilah SATU perenggan yang lengkap.
- Setiap perenggan mengandungi kira-kira 80 hingga 120 patah perkataan.
- Berikan huraian yang khusus berdasarkan lirik sebenar murid.
- Sertakan contoh daripada lirik apabila sesuai.
- Elakkan komen umum, berulang atau terlalu ringkas.
- Gunakan Bahasa Melayu yang gramatis, jelas dan mudah difahami murid.
- Jangan mereka contoh lirik atau fakta yang tidak diberikan.

NOTA RUJUKAN:
{nota_penuh}

TAMADUN: {tamadun}
NAMA MURID: {nama_murid}
KELAS: {kelas}
TAJUK LAGU: {tajuk_lagu}
LIRIK:
{lirik}

Pulangkan JSON sahaja dengan struktur:
{{
 "fakta": 0,
 "kelengkapan": 0,
 "kreativiti": 0,
 "susunan": 0,
 "kekuatan": "Maklum balas kekuatan",
 "semakan_fakta": "Semakan fakta sejarah",
 "cadangan": "Cadangan penambahbaikan"
}}
"""
                      
                        
                        response = client.chat.completions.create(
                            model=MODEL_GROQ,
                            messages=[
                                {
                                    "role": "system",
                                    "content": (
                                        "Anda penilai pendidikan Sejarah. "
                                        "Pulangkan JSON yang sah sahaja. "
                                        "Lengkapkan semua medan yang diminta. "
                                        "Jangan gunakan Markdown."
                                    )
                                },
                                {
                                    "role": "user",
                                    "content": prompt
                                }
                            ],
                            temperature=0.2,
                            max_completion_tokens=6000,
                            reasoning_effort="low",
                            reasoning_format="hidden",
                            response_format={"type": "json_object"}
                        )

                        kandungan = response.choices[0].message.content

                        if not kandungan:
                            raise ValueError("AI tidak menghasilkan keputusan.")

                        hasil = json.loads(kandungan)

                        if not isinstance(hasil, dict):
                            raise ValueError("Format JSON penilaian tidak sah.")


                        if not isinstance(hasil, dict):
                            raise ValueError("Format JSON penilaian tidak sah.")  
                        had = {"fakta": 40, "kelengkapan": 25, "kreativiti": 20, "susunan": 15}
                        skor = {}
                        for k, maksimum in had.items():
                            skor[k] = max(0, min(maksimum, int(hasil.get(k, 0))))
                        jumlah = sum(skor.values())
                        tarikh = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                        
                        conn = sqlite3.connect(DB_NAME)
                        cur = conn.cursor()

                        cur.execute("""
                            SELECT COUNT(*) FROM rekod
                            WHERE nama_murid = ?
                            AND kelas = ?
                            AND tajuk_lagu = ?
                            AND tamadun = ?
                        """, (
                            nama_murid.strip(),
                            kelas.strip(),
                            tajuk_lagu.strip(),
                            tamadun
                        ))

                        
                        bilangan = cur.fetchone()[0]

                        if bilangan >= 2:
                            conn.close()
                            st.warning(
                                "Anda telah mencapai maksimum dua percubaan bagi lagu ini."
                            )
                        else:
                            percubaan = bilangan + 1

                            cur.execute("""
                                INSERT INTO rekod
                                (nama_kumpulan, tajuk_lagu, subtopik, markah,
                                 fakta, kelengkapan, kreativiti, susunan,
                                 tarikh, kekuatan, semakan_fakta, cadangan,
                                 nama_murid, kelas, tamadun, lirik, percubaan)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                None, tajuk_lagu, tamadun, jumlah,
                                skor["fakta"], skor["kelengkapan"],
                                skor["kreativiti"], skor["susunan"], tarikh,
                                str(hasil.get("kekuatan", "")),
                                str(hasil.get("semakan_fakta", "")),
                                str(hasil.get("cadangan", "")),
                                nama_murid.strip(), kelas.strip(),
                                tamadun, lirik, percubaan
                            ))

                            conn.commit()
                            conn.close()

                            
                            st.session_state["keputusan_terkini"] = {
                                "nama": nama_murid.strip(),
                                "kelas": kelas.strip(),
                                "tajuk": tajuk_lagu,
                                "tamadun": tamadun,
                                "markah": jumlah,
                                "skor": skor,
                                "kekuatan": str(hasil.get("kekuatan", "")),
                                "semakan_fakta": str(hasil.get("semakan_fakta", "")),
                                "cadangan": str(hasil.get("cadangan", "")),
                                "tarikh": tarikh
                            }

                            st.success(
                                f"Penilaian Percubaan {percubaan} berjaya dan rekod telah disimpan!"
                            )

                    except Exception as e:
                        st.error(f"Penilaian tidak berjaya: {e}")

    st.markdown("---")
    st.markdown("### 🔍 Semak keputusan terdahulu")
    st.caption("Masukkan maklumat yang sama seperti semasa menghantar lirik untuk mendapatkan semula keputusan.")

    with st.form("semak_keputusan_lama"):
        nama_semak = st.text_input("Nama penuh murid", key="nama_semak")
        kelas_semak = st.text_input("Kelas", key="kelas_semak")
        tajuk_semak = st.text_input("Tajuk lagu", key="tajuk_semak")
        tamadun_semak = st.selectbox(
            "Tamadun",
            list(NOTA_TAMADUN.keys()),
            key="tamadun_semak"
        )

        semak = st.form_submit_button("📂 Muatkan keputusan")

    if semak:
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT markah, fakta, kelengkapan, kreativiti,
                   susunan, tarikh, kekuatan, semakan_fakta,
                   cadangan, tajuk_lagu, tamadun, nama_murid, kelas
            FROM rekod
            WHERE nama_murid = ?
            AND kelas = ?
            AND tajuk_lagu = ?
            AND tamadun = ?
            ORDER BY id DESC
            LIMIT 1
        """, (
            nama_semak.strip(),
            kelas_semak.strip(),
            tajuk_semak.strip(),
            tamadun_semak
        ))

        rekod_lama = cur.fetchone()
        conn.close()

        if rekod_lama:
            st.session_state["keputusan_terkini"] = {
                "markah": rekod_lama[0],
                "skor": {
                    "fakta": rekod_lama[1],
                    "kelengkapan": rekod_lama[2],
                    "kreativiti": rekod_lama[3],
                    "susunan": rekod_lama[4]
                },
                "tarikh": rekod_lama[5],
                "kekuatan": rekod_lama[6] or "",
                "semakan_fakta": rekod_lama[7] or "",
                "cadangan": rekod_lama[8] or "",
                "tajuk": rekod_lama[9],
                "tamadun": rekod_lama[10],
                "nama": rekod_lama[11],
                "kelas": rekod_lama[12]
            }
            st.success("Keputusan berjaya dimuatkan semula!")
        else:
            st.warning("Rekod tidak dijumpai. Sila semak semula maklumat.")

    
    if "keputusan_terkini" in st.session_state:
        r = st.session_state["keputusan_terkini"]

        st.markdown("---")
        st.markdown(
            "<h2 style='text-align:center;'>🏆 KEPUTUSAN PENILAIAN AI</h2>",
            unsafe_allow_html=True
        )
        st.caption("Laporan pencapaian lirik lagu sejarah murid")

        # Paparan markah utama
        with st.container(border=True):
            st.markdown(
                f"<h3 style='text-align:center;'>{r['tajuk']}</h3>"
                f"<p style='text-align:center;'>"
                f"{r['nama']} · {r['kelas']} · {r['tamadun']}"
                f"</p>",
                unsafe_allow_html=True
            )

            st.markdown(
                f"<h1 style='text-align:center;'>{r['markah']} "
                f"<span style='font-size:22px;'>/ 100</span></h1>",
                unsafe_allow_html=True
            )

            st.progress(r["markah"] / 100)

            if r["markah"] >= 80:
                st.success("Cemerlang! Lirik menunjukkan pencapaian yang sangat baik.")
            elif r["markah"] >= 60:
                st.info("Baik! Teruskan usaha untuk meningkatkan kualiti lirik.")
            else:
                st.warning("Teruskan usaha. Teliti maklum balas AI untuk penambahbaikan.")

        st.markdown("### 📊 Analisis berdasarkan rubrik")

        kategori = [
            ("Fakta Sejarah", "fakta", 40),
            ("Kelengkapan Isi", "kelengkapan", 25),
            ("Kreativiti", "kreativiti", 20),
            ("Susunan Lirik", "susunan", 15)
        ]

        cols = st.columns(4)

        for col, (label, kunci, maksimum) in zip(cols, kategori):
            with col:
                with st.container(border=True):
                    st.metric(
                        label,
                        f"{r['skor'][kunci]}/{maksimum}"
                    )
                    st.progress(r["skor"][kunci] / maksimum)

        st.markdown("### 📝 Maklum Balas Penilaian AI")

        with st.container(border=True):
            st.markdown("#### 💡 Kekuatan lirik")
            st.write(r["kekuatan"])

        with st.container(border=True):
            st.markdown("#### 🔎 Semakan fakta sejarah")
            st.write(r["semakan_fakta"])

        with st.container(border=True):
            st.markdown("#### 🚀 Cadangan penambahbaikan")
            st.write(r["cadangan"])
           
        
        # PERBANDINGAN DUA PERCUBAAN
        st.markdown("---")
        st.markdown("## 📈 Perkembangan Pencapaian Murid")

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT id, markah, fakta, kelengkapan,
                   kreativiti, susunan, percubaan
            FROM rekod
            WHERE nama_murid = ?
            AND kelas = ?
            AND tajuk_lagu = ?
            AND tamadun = ?
            ORDER BY id DESC
        """, (
            r["nama"],
            r["kelas"],
            r["tajuk"],
            r["tamadun"]
        ))

        semua_rekod = cur.fetchall()
        conn.close()

        rekod_percubaan = {}

        for rekod in semua_rekod:
            nombor = rekod[6]
            if nombor in (1, 2) and nombor not in rekod_percubaan:
                rekod_percubaan[nombor] = rekod

        if 1 in rekod_percubaan and 2 in rekod_percubaan:

            pertama = rekod_percubaan[1]
            kedua = rekod_percubaan[2]

            beza = kedua[1] - pertama[1]

            st.markdown("### 🏆 Perbandingan Markah")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Percubaan 1", f"{pertama[1]}/100")

            with col2:
                st.metric(
                    "Percubaan 2",
                    f"{kedua[1]}/100",
                    delta=f"{beza:+} markah"
                )

            if beza > 0:
                st.success(
                    f"Tahniah! Markah meningkat sebanyak {beza} markah."
                )
            elif beza == 0:
                st.info("Markah kekal. Teruskan usaha!")
            else:
                st.warning(
                    f"Markah menurun sebanyak {abs(beza)} markah. "
                    "Teliti semula maklum balas AI."
                )

            st.markdown("### 📊 Perkembangan Mengikut Aspek")

            nama_aspek = [
                ("Fakta Sejarah", 2, 40),
                ("Kelengkapan Isi", 3, 25),
                ("Kreativiti", 4, 20),
                ("Susunan Lirik", 5, 15)
            ]

            for nama_aspek_item, indeks, maksimum in nama_aspek:
                awal = pertama[indeks]
                akhir = kedua[indeks]
                perubahan = akhir - awal

                st.write(f"**{nama_aspek_item}**")
                st.progress(max(0, min(akhir / maksimum, 1)))
                st.caption(
                    f"Percubaan 1: {awal}/{maksimum} | "
                    f"Percubaan 2: {akhir}/{maksimum} | "
                    f"Perubahan: {perubahan:+} markah"
                )

        else:
            st.info(
                "Perbandingan akan dipaparkan selepas kedua-dua "
                "percubaan selesai."
            )
        
        # SEJARAH REKOD PERCUBAAN
        st.markdown("---")
        st.markdown("## 📚 Sejarah Rekod Percubaan Murid")
        st.caption("Semak semula keputusan dan maklum balas bagi setiap percubaan.")

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT id, markah, fakta, kelengkapan, kreativiti,
                   susunan, tarikh, kekuatan, semakan_fakta,
                   cadangan, percubaan
            FROM rekod
            WHERE nama_murid = ?
            AND kelas = ?
            AND tajuk_lagu = ?
            AND tamadun = ?
            ORDER BY id DESC
        """, (
            r["nama"],
            r["kelas"],
            r["tajuk"],
            r["tamadun"]
        ))

        sejarah_rekod = cur.fetchall()
        conn.close()

        rekod_terpilih = {}

        for rekod in sejarah_rekod:
            nombor = rekod[10]
            if nombor in (1, 2) and nombor not in rekod_terpilih:
                rekod_terpilih[nombor] = rekod

        for nombor in (1, 2):
            if nombor in rekod_terpilih:
                rekod = rekod_terpilih[nombor]

                with st.expander(f"📄 Lihat Rekod Percubaan {nombor}"):
                    st.metric("Markah Keseluruhan", f"{rekod[1]}/100")
                    st.caption(f"Tarikh penilaian: {rekod[6]}")

                    st.markdown("#### 📊 Markah Mengikut Rubrik")
                    st.write(f"Fakta Sejarah: {rekod[2]}/40")
                    st.write(f"Kelengkapan Isi: {rekod[3]}/25")
                    st.write(f"Kreativiti: {rekod[4]}/20")
                    st.write(f"Susunan Lirik: {rekod[5]}/15")

                    st.markdown("#### 💡 Kekuatan Lirik")
                    st.write(rekod[7] or "Tiada maklum balas.")

                    st.markdown("#### 🔎 Semakan Fakta Sejarah")
                    st.write(rekod[8] or "Tiada maklum balas.")

                    st.markdown("#### 🚀 Cadangan Penambahbaikan")
                    st.write(rekod[9] or "Tiada maklum balas.")

 

        laporan = f"""SEJARAH BEAT AI - LAPORAN PENILAIAN
Nama murid: {r['nama']}
Kelas: {r['kelas']}
Tamadun: {r['tamadun']}
Tajuk lagu: {r['tajuk']}
Tarikh: {r['tarikh']}

MARKAH: {r['markah']}/100
Fakta: {r['skor']['fakta']}/40
Kelengkapan: {r['skor']['kelengkapan']}/25
Kreativiti: {r['skor']['kreativiti']}/20
Susunan: {r['skor']['susunan']}/15

KEKUATAN:
{r['kekuatan']}

SEMAKAN FAKTA:
{r['semakan_fakta']}

CADANGAN:
{r['cadangan']}
"""

        st.markdown("---")
        st.download_button(
            "⬇️ Muat Turun Laporan Penilaian (.txt)",
            laporan,
            file_name=f"Laporan_{r['nama'].replace(' ', '_')}.txt",
            mime="text/plain",
            use_container_width=True
        )



        
        # =====================================
        # SIJIL PENCAPAIAN DIGITAL
        # =====================================

        def jana_sijil(r):
            buffer = BytesIO()
            lebar, tinggi = landscape(A4)
            c = canvas.Canvas(buffer, pagesize=(lebar, tinggi))

            markah = float(r["markah"])

            if markah >= 90:
                gelaran = "PAKAR SEJARAH"
            elif markah >= 80:
                gelaran = "PENGKARYA CEMERLANG"
            elif markah >= 70:
                gelaran = "PENCIPTA KREATIF"
            else:
                gelaran = "PENCINTA SEJARAH"

            hijau = colors.HexColor("#174D36")
            emas = colors.HexColor("#A17A28")
            krim = colors.HexColor("#FFF9EB")

            background_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "sijil_background.png"
            )

            if not os.path.isfile(background_path):
                raise FileNotFoundError(
                    "Fail sijil_background.png tidak dijumpai."
                )

            c.drawImage(
                ImageReader(background_path),
                0, 0,
                width=lebar,
                height=tinggi,
                preserveAspectRatio=False,
                mask="auto"
            )

            def teks(teks_asal, y, saiz, warna=hijau,
                     lebar_maks=450):
                tulisan = str(teks_asal)
                font = "Helvetica-Bold"

                ukuran = stringWidth(tulisan, font, saiz)
                if ukuran > lebar_maks:
                    saiz = saiz * lebar_maks / ukuran

                c.setFont(font, saiz)
                c.setFillColor(warna)
                c.drawCentredString(
                    lebar / 2,
                    tinggi * (1 - y / 100),
                    tulisan
                )

            teks("SIJIL PENCAPAIAN", 34, 20)
            teks("Dengan sukacitanya dianugerahkan kepada", 38, 9)
            teks(r["nama"], 43, 19)
            teks(f"Kelas: {r['kelas']}", 46, 9)
            teks(
                "Atas kejayaan menghasilkan lagu bertemakan sejarah.",
                49, 9
            )

            teks(gelaran, 54, 15, emas)

            butiran = [
                ("TAJUK LAGU", r["tajuk"]),
                ("TAMADUN", r["tamadun"]),
                ("MARKAH", f"{markah:g} / 100"),
                ("TARIKH", r["tarikh"])
            ]

            tinggi_baris = 24
            lebar_jadual = 380
            jadual_atas = tinggi * 0.45
            x = (lebar - lebar_jadual) / 2

            for i, (label, nilai) in enumerate(butiran):
                atas = jadual_atas - i * 25

                c.setFillColor(krim)
                c.setStrokeColor(emas)
                c.setLineWidth(0.7)
                c.rect(
                    x, atas - tinggi_baris,
                    lebar_jadual, tinggi_baris,
                    fill=1, stroke=1
                )

                c.setFillColor(hijau)
                c.setFont("Helvetica-Bold", 8)
                c.drawCentredString(
                    x + 65, atas - 15, str(label)
                )

                nilai = str(nilai)
                saiz = 9
                font = "Helvetica-Bold"
                ukuran = stringWidth(nilai, font, saiz)

                if ukuran > 235:
                    saiz *= 235 / ukuran

                c.setFont(font, saiz)
                c.setFillColor(hijau)
                c.drawCentredString(
                    x + 255, atas - 15, nilai
                )

            teks("SEJARAH BEAT AI", 82, 8)

            c.showPage()
            c.save()
            buffer.seek(0)

            return buffer.getvalue()

        # JANA SIJIL
        sijil = jana_sijil(r)

        st.download_button(
            "🏆 Muat Turun Sijil Pencapaian (PDF)",
            data=sijil,
            file_name=f"Sijil_{r['nama'].replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    
# ------------------------- RUANG GURU -------------------------

else:
    st.markdown("<div class='section-label'>Analitik pembelajaran</div>", unsafe_allow_html=True)
    st.markdown("## 👩‍🏫 Dashboard Guru")
    kata_laluan = st.text_input("Kata laluan guru", type="password")
    password_betul = st.secrets.get("GURU_PASSWORD", os.getenv("GURU_PASSWORD", ""))
    if not password_betul:
        st.warning("Tetapkan GURU_PASSWORD dalam .streamlit/secrets.toml untuk mengaktifkan dashboard guru.")
    elif kata_laluan == password_betul:
        
        conn = sqlite3.connect(DB_NAME)
        
        df = pd.read_sql_query("""
            SELECT id, nama_murid, kelas, tajuk_lagu, tamadun, markah,
                   fakta, kelengkapan, kreativiti, susunan, tarikh,
                   kekuatan, semakan_fakta, cadangan, percubaan
            FROM rekod
            ORDER BY id DESC
        """, conn)
        conn.close()

        
        # ANALITIK UTAMA GURU
        st.markdown("---")
        st.markdown("### 📊 Ringkasan Prestasi Murid")

        if df.empty:
            st.info("Belum ada rekod penilaian murid.")
        else:
            df["markah"] = pd.to_numeric(df["markah"], errors="coerce")
            df = df.dropna(subset=["markah"])
            
            # PENAPIS DASHBOARD GURU
            st.markdown("---")
            st.markdown("### 🔎 Tapis Analisis Murid")

            col_tapis1, col_tapis2 = st.columns(2)

            with col_tapis1:
                pilihan_kelas = st.selectbox(
                    "Pilih Kelas",
                    ["Semua Kelas"] + sorted(
                        df["kelas"].dropna().unique().tolist()
                    )
                )

            if pilihan_kelas != "Semua Kelas":
                df = df[df["kelas"] == pilihan_kelas]

            with col_tapis2:
                pilihan_tamadun = st.selectbox(
                    "Pilih Tamadun",
                    ["Semua Tamadun"] + sorted(
                        df["tamadun"].dropna().unique().tolist()
                    )
                )
            if pilihan_tamadun != "Semua Tamadun":
                df = df[df["tamadun"] == pilihan_tamadun]

            jumlah_penyertaan = len(df)
            jumlah_murid = df["nama_murid"].nunique()
            purata_markah = df["markah"].mean()
            markah_tertinggi = df["markah"].max()

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("👥 Jumlah Murid", jumlah_murid)
            col2.metric("📝 Jumlah Penilaian", jumlah_penyertaan)
            col3.metric("📊 Purata Markah", f"{purata_markah:.1f}/100")
            col4.metric("🏆 Markah Tertinggi", f"{markah_tertinggi:.0f}/100")

            st.markdown("---")
            st.markdown("### 🏛️ Purata Markah Mengikut Tamadun")

            purata_tamadun = (
                df.groupby("tamadun")["markah"]
                .mean()
                .sort_values(ascending=False)
            )

            st.bar_chart(purata_tamadun)

            st.markdown("---")
            st.markdown("### 📈 Analisis Empat Aspek Penilaian")

            aspek = pd.Series({
                "Fakta Sejarah": df["fakta"].mean(),
                "Kelengkapan Isi": df["kelengkapan"].mean(),
                "Kreativiti": df["kreativiti"].mean(),
                "Susunan Lirik": df["susunan"].mean()
            })

            st.bar_chart(aspek)

            # ANALISIS PERKEMBANGAN PERCUBAAN MURID
            st.markdown("---")
            st.markdown("### 📈 Analisis Perkembangan Percubaan Murid")

            rekod_dua_percubaan = df[
                df["percubaan"].isin([1, 2])
            ].copy()

            kumpulan = rekod_dua_percubaan.groupby(
                ["nama_murid", "kelas", "tajuk_lagu", "tamadun", "percubaan"]
            )["markah"].max().unstack()

            if 1 in kumpulan.columns and 2 in kumpulan.columns:
                perbandingan = kumpulan.dropna(subset=[1, 2]).copy()
                perbandingan["Perubahan Markah"] = (
                    perbandingan[2] - perbandingan[1]
                )

                meningkat = (perbandingan["Perubahan Markah"] > 0).sum()
                kekal = (perbandingan["Perubahan Markah"] == 0).sum()
                menurun = (perbandingan["Perubahan Markah"] < 0).sum()

                col1, col2, col3 = st.columns(3)
                col1.metric("📈 Meningkat", int(meningkat))
                col2.metric("➖ Kekal", int(kekal))
                col3.metric("📉 Menurun", int(menurun))

                st.markdown("#### Perbandingan Markah")

                
                graf_percubaan = perbandingan[[1, 2]].copy()

                graf_percubaan.columns = [
                    "Percubaan 1",
                    "Percubaan 2"
                ]

                graf_percubaan.index = [
                    f"Murid {i + 1}"
                    for i in range(len(graf_percubaan))
                ]

                st.bar_chart(graf_percubaan)

                st.markdown("#### Butiran Perubahan Markah")

                paparan_perubahan = perbandingan.reset_index()
                paparan_perubahan = paparan_perubahan[
                    ["nama_murid", "kelas", "tajuk_lagu",
                     "Perubahan Markah"]
                ]

                st.dataframe(
                    paparan_perubahan,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info(
                    "Belum ada murid yang melengkapkan kedua-dua percubaan."
                )

        df_individu = df[
            df["nama_murid"].notna() &
            (df["nama_murid"].astype(str).str.strip() != "")
        ].copy()

        if df_individu.empty:
            st.info("Belum ada rekod penilaian individu.")

        else:
            # PASTIKAN DATA MARKAH DALAM BENTUK NUMERIK
            komponen = ["markah", "fakta", "kelengkapan",
                        "kreativiti", "susunan"]

            for col in komponen:
                df_individu[col] = pd.to_numeric(
                    df_individu[col], errors="coerce"
                )

            purata = round(df_individu["markah"].mean(), 1)
            tertinggi = int(df_individu["markah"].max())
            bil_murid = int(df_individu["nama_murid"].nunique())

            # METRIK UTAMA
            st.markdown("### 📌 Ringkasan pencapaian")

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Jumlah penghantaran", len(df_individu))
            m2.metric("Murid terlibat", bil_murid)
            m3.metric("Purata markah", f"{purata}/100")
            m4.metric("Markah tertinggi", f"{tertinggi}/100")
                        # TAHAP PENGUASAAN MURID
            st.markdown("---")
            st.markdown("### 🎯 Analisis Tahap Penguasaan Murid")

            def tentukan_tahap(markah):
                if markah >= 90:
                    return "Cemerlang"
                elif markah >= 80:
                    return "Sangat Baik"
                elif markah >= 70:
                    return "Baik"
                elif markah >= 60:
                    return "Memuaskan"
                else:
                    return "Perlu Bimbingan"

            df_individu["Tahap Penguasaan"] = (
                df_individu["markah"].apply(tentukan_tahap)
            )

            susunan_tahap = [
                "Cemerlang",
                "Sangat Baik",
                "Baik",
                "Memuaskan",
                "Perlu Bimbingan"
            ]

            taburan_tahap = (
                df_individu["Tahap Penguasaan"]
                .value_counts()
                .reindex(susunan_tahap, fill_value=0)
            )

            st.bar_chart(
                taburan_tahap,
                y_label="Bilangan murid"
            )

            st.dataframe(
                taburan_tahap.rename("Bilangan Murid"),
                use_container_width=True
            )

            st.markdown("---")
                        # KEDUDUKAN MURID
            st.markdown("---")
            st.markdown("### 🏆 Kedudukan Murid")

            kedudukan = (
                df_individu
                .sort_values("markah", ascending=False)
                .drop_duplicates(
                    subset=["nama_murid", "kelas"],
                    keep="first"
                )
                .reset_index(drop=True)
            )

            kedudukan["Kedudukan"] = range(1, len(kedudukan) + 1)

            kedudukan["Tahap Penguasaan"] = (
                kedudukan["markah"].apply(tentukan_tahap)
            )

            kedudukan = kedudukan[
                [
                    "Kedudukan",
                    "nama_murid",
                    "kelas",
                    "tajuk_lagu",
                    "markah",
                    "Tahap Penguasaan"
                ]
            ]

            kedudukan.columns = [
                "Kedudukan",
                "Nama Murid",
                "Kelas",
                "Tajuk Lagu",
                "Markah",
                "Tahap Penguasaan"
            ]

            st.dataframe(
                kedudukan,
                use_container_width=True,
                hide_index=True
            )
            # CARTA 1: PRESTASI MURID
            st.markdown("### 📊 1. Perbandingan prestasi murid")

            prestasi = df_individu[
                ["nama_murid", "kelas", "markah"]
            ].copy()

            prestasi["Label"] = (
                prestasi["nama_murid"] +
                " (" + prestasi["kelas"].fillna("-") + ")"
            )

            prestasi = prestasi.dropna(subset=["markah"])
            prestasi = prestasi.sort_values(
                "markah", ascending=False
            )

            st.bar_chart(
                prestasi.set_index("Label")["markah"],
                y_label="Markah / 100"
            )

            # CARTA 2: ANALISIS RUBRIK
            st.markdown("### 📚 2. Analisis pencapaian komponen rubrik")

            maksimum = {
                "Fakta": 40,
                "Kelengkapan": 25,
                "Kreativiti": 20,
                "Susunan": 15
            }

            lajur = {
                "Fakta": "fakta",
                "Kelengkapan": "kelengkapan",
                "Kreativiti": "kreativiti",
                "Susunan": "susunan"
            }

            purata_aspek = {}

            for nama, kolum in lajur.items():
                purata_aspek[nama] = (
                    df_individu[kolum].mean()
                )

            aspek = pd.DataFrame({
                "Komponen": list(purata_aspek.keys()),
                "Pencapaian (%)": [
                    (purata_aspek[nama] / maksimum[nama]) * 100
                    for nama in purata_aspek
                ]
            }).set_index("Komponen")

            st.bar_chart(
                aspek,
                y_label="Pencapaian (%)"
            )

            # CARTA 3: KEKUATAN DAN KELEMAHAN
            st.markdown("### 🔍 3. Analisis kekuatan dan kelemahan")

            nisbah = {
                nama: (purata_aspek[nama] / maksimum[nama]) * 100
                for nama in maksimum
                if pd.notna(purata_aspek[nama])
            }

            if nisbah:
                aspek_tertinggi = max(nisbah, key=nisbah.get)
                aspek_terendah = min(nisbah, key=nisbah.get)

                a1, a2 = st.columns(2)

                a1.success(
                    f"**Kekuatan utama:** {aspek_tertinggi}\n\n"
                    f"{nisbah[aspek_tertinggi]:.1f}%"
                )

                a2.warning(
                    f"**Perlu ditambah baik:** {aspek_terendah}\n\n"
                    f"{nisbah[aspek_terendah]:.1f}%"
                )

                st.bar_chart(
                    pd.DataFrame({
                        "Pencapaian (%)": nisbah
                    }),
                    y_label="Pencapaian (%)"
                )

                st.info(
                    f"Aspek yang memerlukan perhatian guru ialah "
                    f"**{aspek_terendah}**. Guru boleh memberikan "
                    f"bimbingan tambahan kepada murid dalam aspek ini."
                )

            st.markdown("---")

            # CARTA 4: TREND PRESTASI
            st.markdown("### 📈 4. Trend perkembangan prestasi")

            df_trend = df_individu.copy()

            df_trend["Tarikh"] = pd.to_datetime(
                df_trend["tarikh"], errors="coerce"
            )

            df_trend = df_trend.dropna(
                subset=["Tarikh", "markah"]
            )

            if not df_trend.empty:
                trend = (
                    df_trend.groupby(
                        df_trend["Tarikh"].dt.strftime("%d/%m/%Y")
                    )["markah"]
                    .mean()
                    .reset_index()
                )

                trend.columns = ["Tarikh", "Purata markah"]

                trend = trend.set_index("Tarikh")

                st.line_chart(
                    trend,
                    y_label="Purata markah"
                )

                st.caption(
                    "Trend menunjukkan perubahan purata markah "
                    "mengikut tarikh penghantaran."
                )
            else:
                st.info("Data tarikh belum mencukupi untuk menghasilkan carta.")

            st.markdown("---")

            # REKOD PENGHANTARAN
            st.markdown("### 🗂️ Rekod penghantaran murid")

            paparan = df_individu[
                ["nama_murid", "kelas", "tamadun",
                 "tajuk_lagu", "markah", "tarikh"]
            ].copy()

            paparan.columns = [
                "Nama murid", "Kelas", "Tamadun",
                "Tajuk lagu", "Markah", "Tarikh"
            ]

            st.dataframe(
                paparan,
                use_container_width=True,
                hide_index=True
            )

            # MAKLUM BALAS AI
            pilihan = st.selectbox(
                "Pilih rekod untuk melihat maklum balas AI",
                df_individu.index,
                format_func=lambda i: (
                    f"{df_individu.loc[i, 'nama_murid']} | "
                    f"{df_individu.loc[i, 'tajuk_lagu']} | "
                    f"{df_individu.loc[i, 'markah']}/100"
                )
            )

            rekod = df_individu.loc[pilihan]

            with st.expander(
                "Maklum balas penilaian bagi rekod dipilih",
                expanded=True
            ):
                st.write(
                    "**Kekuatan:**",
                    rekod["kekuatan"] or "Tiada maklum balas."
                )
                st.write(
                    "**Semakan fakta:**",
                    rekod["semakan_fakta"] or "Tiada maklum balas."
                )
                st.write(
                    "**Cadangan:**",
                    rekod["cadangan"] or "Tiada maklum balas."
                )

            # MUAT TURUN CSV
            csv = df_individu.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "⬇️ Muat turun semua rekod individu (CSV)",
                csv,
                file_name="rekod_sejarah_beat_ai.csv",
                mime="text/csv"
            )

            # REKOD LAMA
            rekod_lama = df[
                df["nama_murid"].isna() |
                (df["nama_murid"].astype(str).str.strip() == "")
            ]

            if not rekod_lama.empty:
                with st.expander(
                    f"📁 Rekod lama (format kumpulan): {len(rekod_lama)} rekod"
                ):
                    st.dataframe(
                        rekod_lama[
                            ["nama_kumpulan", "tajuk_lagu",
                             "subtopik", "markah", "tarikh"]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )
             
            # LAPORAN ANALITIK PDF
            st.markdown("---")
            st.markdown("### 📄 Laporan Analitik Guru")

            buffer_pdf = BytesIO()

            dokumen = SimpleDocTemplate(
                buffer_pdf,
                pagesize=landscape(A4),
                rightMargin=30,
                leftMargin=30,
                topMargin=30,
                bottomMargin=30
            )

            gaya = getSampleStyleSheet()
            kandungan = []

            kandungan.append(
                Paragraph(
                    "<b>LAPORAN ANALITIK SEJARAH BEAT AI</b>",
                    gaya["Title"]
                )
            )

            kandungan.append(Spacer(1, 12))

            kandungan.append(
                Paragraph(
                    "Laporan Prestasi dan Perkembangan Pembelajaran Murid",
                    gaya["Heading2"]
                )
            )

            kandungan.append(Spacer(1, 10))

            kandungan.append(
                Paragraph(
                    f"Kelas: {pilihan_kelas} | "
                    f"Tamadun: {pilihan_tamadun}",
                    gaya["Normal"]
                )
            )

            kandungan.append(Spacer(1, 15))

            # RINGKASAN PRESTASI
            data_ringkasan = [
                ["Perkara", "Pencapaian"],
                ["Jumlah penghantaran", str(len(df_individu))],
                ["Jumlah murid", str(bil_murid)],
                ["Purata markah", f"{purata}/100"],
                ["Markah tertinggi", f"{tertinggi}/100"]
            ]

            jadual_ringkasan = Table(
                data_ringkasan,
                colWidths=[250, 250]
            )

            jadual_ringkasan.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#254D3A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]))

            kandungan.append(jadual_ringkasan)
            kandungan.append(Spacer(1, 18))

            # ANALISIS RUBRIK
            kandungan.append(
                Paragraph("ANALISIS KOMPONEN RUBRIK", gaya["Heading2"])
            )

            data_rubrik = [
                ["Komponen", "Markah Maksimum", "Purata Markah", "Pencapaian (%)"]
            ]

            for nama in maksimum:
                purata_komponen = purata_aspek[nama]
                peratus = (
                    purata_komponen / maksimum[nama] * 100
                    if pd.notna(purata_komponen) else 0
                )

                data_rubrik.append([
                    nama,
                    str(maksimum[nama]),
                    f"{purata_komponen:.1f}" if pd.notna(purata_komponen) else "-",
                    f"{peratus:.1f}%"
                ])

            jadual_rubrik = Table(data_rubrik, repeatRows=1)

            jadual_rubrik.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#254D3A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]))

            kandungan.append(jadual_rubrik)
            kandungan.append(Spacer(1, 18))
            # GRAF PURATA PENCAPAIAN KOMPONEN RUBRIK
            label_graf = list(maksimum.keys())

            nilai_graf = [
                (
                    purata_aspek[nama] / maksimum[nama] * 100
                    if pd.notna(purata_aspek[nama]) else 0
                )
                for nama in label_graf
            ]

            kandungan.append(
                bina_graf_pdf(
                    "Purata Pencapaian Komponen Rubrik (%)",
                    label_graf,
                    nilai_graf,
                    100
                )
            )

            kandungan.append(Spacer(1, 18))

            # REKOD PRESTASI MURID
            kandungan.append(
                Paragraph("REKOD PRESTASI MURID", gaya["Heading2"])
            )

            data_murid = [[
                "Nama Murid", "Kelas", "Tamadun",
                "Tajuk Lagu", "Markah", "Tarikh"
            ]]

            for _, baris in df_individu.iterrows():
                data_murid.append([
                    str(baris["nama_murid"]),
                    str(baris["kelas"]),
                    str(baris["tamadun"]),
                    str(baris["tajuk_lagu"]),
                    str(baris["markah"]),
                    str(baris["tarikh"])
                ])

            jadual_murid = Table(
                data_murid,
                repeatRows=1,
                colWidths=[115, 65, 100, 130, 55, 85]
            )

            jadual_murid.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#254D3A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]))

            kandungan.append(jadual_murid)
            # GRAF PRESTASI MARKAH MURID
            prestasi_graf = (
                df_individu
                .groupby("nama_murid")["markah"]
                .mean()
                .sort_values(ascending=False)
                .head(10)
            )

            kandungan.append(Spacer(1, 18))

            kandungan.append(
                bina_graf_pdf(
                    "10 Prestasi Murid Teratas",
                    prestasi_graf.index.tolist(),
                    prestasi_graf.tolist(),
                    100
                )
            )

            dokumen.build(kandungan)

            st.download_button(
                "⬇️ Muat Turun Laporan Analitik PDF",
                data=buffer_pdf.getvalue(),
                file_name="Laporan_Analitik_Sejarah_Beat_AI.pdf",
                mime="application/pdf"
            )                  
    elif kata_laluan:
        st.error("Kata laluan tidak tepat.")

st.markdown("---")
st.markdown("<div style='text-align:center;color:#806442;font-size:.82rem'>SEJARAH BEAT AI · Pembelajaran Sejarah secara kreatif dan bertanggungjawab</div>", unsafe_allow_html=True)
