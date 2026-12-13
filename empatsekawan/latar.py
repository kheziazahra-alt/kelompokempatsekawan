"""latar.py - Latar belakang kelompok Empat Sekawan."""
import base64

import streamlit as st

# 1. Gambar kecil (SVG) yang nanti diulang memenuhi layar
GAMBAR = """
<svg xmlns="http://www.w3.org/2000/svg" width="420" height="300" font-family="monospace" font-weight="bold">
  <g transform="rotate(-12 210 150)">
    <text x="30" y="80" font-size="34" fill="#00e5ff">EMPAT SEKAWAN</text>
    <text x="90" y="220" font-size="34" fill="#ffd000">EMPAT SEKAWAN</text>
  </g>
  <text x="330" y="60" font-size="44" fill="#7cff5c">&lt;/&gt;</text>
  <text x="30" y="170" font-size="44" fill="#ff7a1a">{ }</text>
  <text x="300" y="170" font-size="28" fill="#b388ff">1010</text>
  <text x="40" y="280" font-size="28" fill="#b388ff">#!@</text>
  <text x="330" y="280" font-size="40" fill="#00e5ff">( )</text>
</svg>
"""


def pasang_latar():
    # 2. Ubah gambar menjadi teks supaya bisa dibaca CSS
    kode = base64.b64encode(GAMBAR.encode()).decode()

    # 3. Pasang ke halaman dengan CSS
    st.markdown(f"""
<style>
/* Lapisan atas: gambar. Lapisan bawah: 4 warna di 4 sudut (4 anggota) */
.stApp {{
  background-color: #0b1020;
  background-image:
    url("data:image/svg+xml;base64,{kode}"),
    radial-gradient(circle at top left, #0066ff, transparent 50%),
    radial-gradient(circle at top right, #8a2be2, transparent 50%),
    radial-gradient(circle at bottom left, #00a86b, transparent 50%),
    radial-gradient(circle at bottom right, #ff6a00, transparent 50%);
  background-attachment: fixed;
}}
[data-testid="stHeader"] {{ background: transparent; }}

/* Kotak isi dibuat gelap supaya tulisan tetap terbaca */
[data-testid="stMainBlockContainer"] {{
  background: #111a30;
  border: 3px solid #00e5ff;
  border-radius: 16px;
  margin-top: 3.5rem;
  margin-bottom: 3rem;
  padding: 2rem;
  width: 75%;
}}

/* Spanduk nama kelompok */
[data-testid="stMainBlockContainer"]::before {{
  content: "EMPAT SEKAWAN";
  display: block;
  text-align: center;
  font-size: 2rem;
  font-weight: 800;
  color: white;
  padding: 0.6rem;
  border-radius: 10px;
  background: linear-gradient(90deg, #0066ff, #8a2be2, #00a86b, #ff6a00);
}}
</style>
""", unsafe_allow_html=True)