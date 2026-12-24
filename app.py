import time

import numpy as np
import plotly.graph_objects as go
import streamlit as st
from PIL import Image, ImageDraw, ImageOps

st.set_page_config(page_title="Linear Algebra Final Project", page_icon="📐", layout="wide")


TEMA = {"🍬 Bubblegum": ("#f9a8d4", "#c4b5fd", "#a5f3fc"),
        "🍵 Matcha": ("#bbf7d0", "#d9f99d", "#99f6e4"),
        "🍑 Peach": ("#fecdd3", "#fed7aa", "#fef08a")}
x, y, z = TEMA[st.sidebar.selectbox("🎨 Pilih vibe", list(TEMA))]
# warna transparan (akhiran 55/66) supaya teks tetap terbaca di tema terang maupun gelap
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@500;700&display=swap');
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label {{font-family:'Quicksand',sans-serif}}
@keyframes muncul {{from {{opacity:0; transform:translateY(18px)}} to {{opacity:1; transform:none}}}}
@keyframes geser {{from {{background-position:0% 50%}} to {{background-position:100% 50%}}}}
.stApp {{background-image:linear-gradient(120deg,{x}55,{y}55,{z}55); background-size:250% 250%;
    animation:geser 10s ease-in-out infinite alternate}}
[data-testid="stHeader"] {{background:transparent}}
[data-testid="stSidebar"] {{background-image:linear-gradient(180deg,{x}66,{y}66)}}
.block-container {{animation:muncul .7s ease}}
h1 {{background:linear-gradient(90deg,{x},{y},{z}); color:#3b2f5c !important; border-radius:999px;
    text-align:center; box-shadow:0 8px 22px {y}88}}
[data-testid="stAlert"] {{background:{y}66; border:2px dashed {x}; border-radius:20px}}
[data-testid="stNumberInput"], [data-testid="stSlider"], [data-testid="stFileUploader"]
    {{background:{z}33; border-radius:20px; padding:.6rem; transition:transform .2s}}
[data-testid="stNumberInput"]:hover, [data-testid="stSlider"]:hover {{transform:translateY(-3px)}}
.stButton button {{background:linear-gradient(90deg,{x},{y}); color:#3b2f5c; border:0;
    border-radius:999px; transition:transform .2s}}
.stButton button:hover {{transform:scale(1.08) rotate(-2deg); color:#3b2f5c}}
[data-testid="stImage"] img {{border-radius:24px; transition:transform .3s}}
[data-testid="stImage"] img:hover {{transform:scale(1.04) rotate(1deg)}}
</style>""", unsafe_allow_html=True)


def panah(daftar, dim):
    """Gambar vektor dari titik asal. daftar = [(nama, vektor, warna)]."""
    fig = go.Figure()
    batas = max(1.0, max(np.abs(v).max() for _, v, _ in daftar)) * 1.2
    for nama, v, warna in daftar:
        if dim == 2:
            fig.add_scatter(x=[0, v[0]], y=[0, v[1]], name=nama, mode="lines+markers",
                            line=dict(color=warna, width=4),
                            marker=dict(symbol="arrow", size=[0, 16], angleref="previous"))
        else:
            fig.add_scatter3d(x=[0, v[0]], y=[0, v[1]], z=[0, v[2]], name=nama,
                              mode="lines+markers", line=dict(color=warna, width=7),
                              marker=dict(size=[0, 6]))
    r = [-batas, batas]
    if dim == 2:
        fig.update_xaxes(range=r)
        fig.update_yaxes(range=r, scaleanchor="x")
    else:
        fig.update_layout(scene=dict(xaxis_range=r, yaxis_range=r, zaxis_range=r,
                                     aspectmode="cube"))
    fig.update_layout(height=550, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(139,92,246,.12)", legend=dict(font=dict(size=16)))
    st.plotly_chart(fig)


def input_vektor(nama, awal, dim, kolom):
    kolom.write(f"**Vektor {nama}**")
    for i, s in enumerate("xyz"[:dim]):
        st.session_state.setdefault(f"{nama}{s}", float(awal[i]))
    return np.array([kolom.number_input(f"{nama}{s}", key=f"{nama}{s}")
                     for i, s in enumerate("xyz"[:dim])])


def acak():
    for k in ["ax", "ay", "az", "bx", "by", "bz"]:
        st.session_state[k] = float(np.random.randint(-9, 10))


def halaman_vektor():
    st.title("✨ Vector Operations and Visualization")
    op = st.selectbox("Operasi", [
        "Vector addition", "Vector subtraction", "Scalar multiplication", "Dot product",
        "Cross product", "Vector magnitude", "Angle between two vectors", "Vector projection"])
    if op == "Cross product":
        dim = 3
        st.info("Cross product hanya untuk vektor 3D.")
    else:
        dim = 2 if st.radio("Dimensi", ["2D", "3D"], horizontal=True) == "2D" else 3

    t1, t2 = st.columns(2)
    t1.button("🎲 Acak vektor", on_click=acak)
    if t2.button("🎉 Rayakan"):
        st.balloons()

    c1, c2 = st.columns(2)
    a = input_vektor("a", [3, 1, 2], dim, c1)
    gambar = [("a", a, "#2563eb")]

    if op == "Scalar multiplication":
        k = c2.number_input("Skalar k", value=2.0)
        st.success(f"k·a = {np.round(k * a, 4).tolist()}")
        gambar.append(("k·a", k * a, "#f43f5e"))
    elif op == "Vector magnitude":
        st.success(f"|a| = {np.linalg.norm(a):.4f}")
    else:
        b = input_vektor("b", [1, 3, 1], dim, c2)
        gambar.append(("b", b, "#10b981"))
        na, nb, dot = np.linalg.norm(a), np.linalg.norm(b), float(a @ b)
        if op == "Vector addition":
            st.success(f"a + b = {(a + b).tolist()}")
            gambar.append(("a + b", a + b, "#f43f5e"))
        elif op == "Vector subtraction":
            st.success(f"a − b = {(a - b).tolist()}")
            gambar.append(("a − b", a - b, "#f43f5e"))
        elif op == "Dot product":
            st.success(f"a · b = {dot:.4f}")
        elif op == "Cross product":
            c = np.cross(a, b)
            st.success(f"a × b = {c.tolist()}  |  luas jajar genjang = {np.linalg.norm(c):.4f}")
            gambar.append(("a × b", c, "#f43f5e"))
        elif op == "Angle between two vectors":
            if na == 0 or nb == 0:
                st.error("Sudut tidak terdefinisi untuk vektor nol.")
            else:
                sudut = np.degrees(np.arccos(np.clip(dot / (na * nb), -1, 1)))
                st.success(f"Sudut = {sudut:.2f}°")
        else:
            if nb == 0:
                st.error("Tidak bisa proyeksi ke vektor nol.")
            else:
                p = dot / nb**2 * b
                st.success(f"Proyeksi a ke b = {np.round(p, 4).tolist()}")
                gambar.append(("proyeksi", p, "#f43f5e"))
    panah(gambar, dim)


def contoh_gambar():
    img = Image.new("RGBA", (400, 300), "#dbeafe")
    d = ImageDraw.Draw(img)
    d.rectangle([120, 140, 280, 260], fill="#f97316")
    d.polygon([(100, 140), (200, 60), (300, 140)], fill="#7c2d12")
    d.rectangle([140, 170, 180, 260], fill="#1e3a8a")
    return img


def transformasi(img, M, perbesar):
    """M bekerja di koordinat matematika: pusat gambar = (0,0), sumbu y ke atas."""
    w, h = img.size
    balik_y = np.diag([1.0, -1.0, 1.0])
    ke_pusat = np.array([[1, 0, -w / 2], [0, 1, -h / 2], [0, 0, 1]])
    T = balik_y @ M @ balik_y @ ke_pusat
    W, H = w, h
    if perbesar:
        sudut = T @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]])
        W, H = np.ceil(2 * np.abs(sudut[:2]).max(axis=1) - 1e-6).astype(int)
    T = np.array([[1, 0, W / 2], [0, 1, H / 2], [0, 0, 1]]) @ T
    # PIL butuh pemetaan balik (output -> input)
    data = np.linalg.inv(T)[:2].ravel()
    return img.transform((int(W), int(H)), Image.Transform.AFFINE, tuple(data),
                         resample=Image.Resampling.BILINEAR)


def halaman_transformasi():
    st.title("🪄 Geometric Transformations")
    file = st.file_uploader("Upload gambar", type=["png", "jpg", "jpeg"])
    if file:
        img = ImageOps.exif_transpose(Image.open(file)).convert("RGBA")
        img.thumbnail((600, 600))
    else:
        img = contoh_gambar()
        st.caption("Belum ada upload, pakai gambar contoh.")

    jenis = st.selectbox("Transformasi",
                         ["Rotation", "Scaling", "Reflection", "Shearing", "Translation"])
    M = np.eye(3)
    if jenis == "Rotation":
        deg = st.slider("Sudut (derajat, berlawanan jarum jam)", -180, 180, 30)
        t = np.radians(deg)
        M[:2, :2] = [[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]
        param = f"θ = {deg}°"
    elif jenis == "Scaling":
        sx = st.slider("Skala x", 0.1, 3.0, 1.5)
        sy = st.slider("Skala y", 0.1, 3.0, 1.0)
        M[0, 0], M[1, 1] = sx, sy
        param = f"sx = {sx:.2f}, sy = {sy:.2f}"
    elif jenis == "Reflection":
        sumbu = st.radio("Cermin terhadap", ["Sumbu x", "Sumbu y", "Garis y = x", "Titik asal"])
        M[:2, :2] = {"Sumbu x": [[1, 0], [0, -1]], "Sumbu y": [[-1, 0], [0, 1]],
                     "Garis y = x": [[0, 1], [1, 0]], "Titik asal": [[-1, 0], [0, -1]]}[sumbu]
        param = sumbu
    elif jenis == "Shearing":
        kx = st.slider("Shear x", -0.9, 0.9, 0.3)
        ky = st.slider("Shear y", -0.9, 0.9, 0.0)
        M[0, 1], M[1, 0] = kx, ky
        param = f"kx = {kx:.2f}, ky = {ky:.2f}"
    else:
        tx = st.slider("Geser x (piksel, + ke kanan)", -300, 300, 80)
        ty = st.slider("Geser y (piksel, + ke atas)", -300, 300, 40)
        M[0, 2], M[1, 2] = tx, ty
        param = f"tx = {tx}, ty = {ty}"

    st.write(f"**Parameter:** {param}")
    baris = r"\\".join(" & ".join(f"{x:.3f}" for x in r) for r in np.round(M, 3) + 0.0)
    st.write("**Matriks transformasi (koordinat homogen):**")
    st.latex(r"\begin{bmatrix}" + baris + r"\end{bmatrix}")

    hasil = transformasi(img, M, perbesar=jenis != "Translation")
    c1, c2 = st.columns(2)
    c1.subheader("Gambar asli")
    c1.image(img)
    c2.subheader("Hasil transformasi")
    layar = c2.empty()
    layar.image(hasil)
    if c2.button("▶ Putar animasi"):
        for t in np.linspace(0, 1, 25):
            Mt = np.eye(3) + t * (M - np.eye(3))
            if jenis == "Rotation":  # putar sudutnya supaya gambar tidak menciut
                r = np.radians(deg * t)
                Mt[:2, :2] = [[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]]
            if abs(np.linalg.det(Mt)) > 0.05:  # matriks singular tidak bisa digambar
                layar.image(transformasi(img, Mt, perbesar=jenis != "Translation"))
                time.sleep(0.06)


TIM = [  # (nama, NIM, file foto), tambah anggota lain di bawah
    ("Muhammad Alfarel Febriyanto", "004202500054", "foto1.jpg"),
]


def halaman_tim():
    st.title("💖 Team Members")
    for kolom, (nama, nim, foto) in zip(st.columns(len(TIM)), TIM):
        try:
            kolom.image(ImageOps.exif_transpose(Image.open(foto)))
        except FileNotFoundError:
            kolom.warning(f"{foto} belum ada")
        kolom.subheader(nama)
        kolom.write(nim)


menu = st.sidebar.radio("Menu", ["Vector Operations", "Geometric Transformations",
                                 "Team Members"])
if menu == "Vector Operations":
    halaman_vektor()
elif menu == "Geometric Transformations":
    halaman_transformasi()
else:
    halaman_tim()
