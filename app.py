import base64
import io
import time
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import streamlit as st
from PIL import Image, ImageDraw, ImageOps

st.set_page_config(page_title="Linear Algebra Final Project", page_icon="📐", layout="wide")


TEMA = {"⚪ Real Madrid": ("#1d4ed8", "#1e3a8a", "#d4a72c"),
        "🔴 Manchester United": ("#dc2626", "#7f1d1d", "#f59e0b"),
        "🔵 Barcelona": ("#a50044", "#004d98", "#edbb00"),
        "🩵 Manchester City": ("#0284c7", "#075985", "#7dd3fc")}
x, y, z = TEMA[st.sidebar.selectbox("⚽ Pick your club", list(TEMA), key="vibe")]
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
h1 {{background:linear-gradient(90deg,{x},{y},{z}); color:#0f172a !important; border-radius:999px;
    text-align:center; box-shadow:0 8px 22px {y}88}}
[data-testid="stAlert"] {{background:{y}66; border:2px dashed {x}; border-radius:20px}}
[data-testid="stNumberInput"], [data-testid="stSlider"], [data-testid="stFileUploader"]
    {{background:{z}33; border-radius:20px; padding:.6rem; transition:transform .2s}}
[data-testid="stNumberInput"]:hover, [data-testid="stSlider"]:hover {{transform:translateY(-3px)}}
.stButton button {{background:linear-gradient(90deg,{x},{y}); color:#0f172a; border:0;
    border-radius:999px; transition:transform .2s}}
.stButton button:hover {{transform:scale(1.08) rotate(-2deg); color:#0f172a}}
[data-testid="stImage"] img {{border-radius:24px; transition:transform .3s}}
[data-testid="stImage"] img:hover {{transform:scale(1.04) rotate(1deg)}}
</style>""", unsafe_allow_html=True)
# background: cahaya warna + grid + simbol matematika melayang
simbol = "".join(
    f'<span style="left:{kiri}%;font-size:{ukuran}px;animation-duration:{detik}s;animation-delay:-{i * 3}s">{t}</span>'
    for i, (t, kiri, ukuran, detik) in enumerate([
        ("∑", 6, 60, 22), ("π", 18, 44, 28), ("→", 30, 56, 19), ("[ ]", 43, 50, 31), ("θ", 55, 64, 24),
        ("λ", 67, 48, 20), ("×", 78, 70, 27), ("√", 89, 52, 23), ("Δ", 95, 40, 30)]))
st.markdown(f"""<style>
.stApp {{background-image:
    radial-gradient(circle at 10% 15%, {x}66, transparent 35%),
    radial-gradient(circle at 90% 30%, {y}55, transparent 38%),
    radial-gradient(circle at 45% 95%, {z}66, transparent 42%),
    linear-gradient({y}22 1px, transparent 1px),
    linear-gradient(90deg, {y}22 1px, transparent 1px);
    background-size:100% 100%,100% 100%,100% 100%,36px 36px,36px 36px; animation:none}}
.melayang {{position:fixed; inset:0; overflow:hidden; pointer-events:none; z-index:0}}
.melayang span {{position:absolute; bottom:-90px; color:{y}; opacity:.28; font-weight:700;
    animation:naik linear infinite}}
@keyframes naik {{to {{transform:translateY(-115vh) rotate(360deg)}}}}
</style><div class="melayang">{simbol}</div>""", unsafe_allow_html=True)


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
    kolom.write(f"**Vector {nama}**")
    for i, s in enumerate("xyz"[:dim]):
        st.session_state.setdefault(f"{nama}{s}", float(awal[i]))
    return np.array([kolom.number_input(f"{nama}{s}", key=f"{nama}{s}")
                     for i, s in enumerate("xyz"[:dim])])


def acak():
    for k in ["ax", "ay", "az", "bx", "by", "bz"]:
        st.session_state[k] = float(np.random.randint(-9, 10))


def halaman_vektor():
    st.title("✨ Vector Operations and Visualization")
    op = st.selectbox("Operation", [
        "Vector addition", "Vector subtraction", "Scalar multiplication", "Dot product",
        "Cross product", "Vector magnitude", "Angle between two vectors", "Vector projection"])
    if op == "Cross product":
        dim = 3
        st.info("The cross product is only defined for 3D vectors.")
    else:
        dim = 2 if st.radio("Dimension", ["2D", "3D"], horizontal=True) == "2D" else 3

    t1, t2 = st.columns(2)
    t1.button("🎲 Random vectors", on_click=acak)
    if t2.button("🎉 Celebrate"):
        st.balloons()

    c1, c2 = st.columns(2)
    a = input_vektor("a", [3, 1, 2], dim, c1)
    gambar = [("a", a, "#2563eb")]

    if op == "Scalar multiplication":
        k = c2.number_input("Scalar k", value=2.0)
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
            st.success(f"a × b = {c.tolist()}  |  parallelogram area = {np.linalg.norm(c):.4f}")
            gambar.append(("a × b", c, "#f43f5e"))
        elif op == "Angle between two vectors":
            if na == 0 or nb == 0:
                st.error("The angle is undefined for a zero vector.")
            else:
                sudut = np.degrees(np.arccos(np.clip(dot / (na * nb), -1, 1)))
                st.success(f"Angle = {sudut:.2f}°")
        else:
            if nb == 0:
                st.error("Cannot project onto a zero vector.")
            else:
                p = dot / nb**2 * b
                st.success(f"Projection of a onto b = {np.round(p, 4).tolist()}")
                gambar.append(("projection", p, "#f43f5e"))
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
    file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg"])
    if file:
        img = ImageOps.exif_transpose(Image.open(file)).convert("RGBA")
        img.thumbnail((600, 600))
    else:
        img = contoh_gambar()
        st.caption("No upload yet, using a sample image.")

    jenis = st.selectbox("Transformation",
                         ["Rotation", "Scaling", "Reflection", "Shearing", "Translation"])
    M = np.eye(3)
    if jenis == "Rotation":
        deg = st.slider("Angle (degrees, counter-clockwise)", -180, 180, 30)
        t = np.radians(deg)
        M[:2, :2] = [[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]
        param = f"θ = {deg}°"
    elif jenis == "Scaling":
        sx = st.slider("Scale x", 0.1, 3.0, 1.5)
        sy = st.slider("Scale y", 0.1, 3.0, 1.0)
        M[0, 0], M[1, 1] = sx, sy
        param = f"sx = {sx:.2f}, sy = {sy:.2f}"
    elif jenis == "Reflection":
        sumbu = st.radio("Reflect across", ["x-axis", "y-axis", "Line y = x", "Origin"])
        M[:2, :2] = {"x-axis": [[1, 0], [0, -1]], "y-axis": [[-1, 0], [0, 1]],
                     "Line y = x": [[0, 1], [1, 0]], "Origin": [[-1, 0], [0, -1]]}[sumbu]
        param = sumbu
    elif jenis == "Shearing":
        kx = st.slider("Shear x", -0.9, 0.9, 0.3)
        ky = st.slider("Shear y", -0.9, 0.9, 0.0)
        M[0, 1], M[1, 0] = kx, ky
        param = f"kx = {kx:.2f}, ky = {ky:.2f}"
    else:
        tx = st.slider("Shift x (pixels, + is right)", -300, 300, 80)
        ty = st.slider("Shift y (pixels, + is up)", -300, 300, 40)
        M[0, 2], M[1, 2] = tx, ty
        param = f"tx = {tx}, ty = {ty}"

    st.write(f"**Parameters:** {param}")
    baris = r"\\".join(" & ".join(f"{x:.3f}" for x in r) for r in np.round(M, 3) + 0.0)
    def mat(A):
        isi = r"\\".join(" & ".join(f"{x:.3f}" for x in r) for r in np.round(A, 3) + 0.0)
        return r"\begin{bmatrix}" + isi + r"\end{bmatrix}"

    rumus = {
        "Rotation": r"R(\theta)=\begin{bmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{bmatrix}",
        "Scaling": r"S=\begin{bmatrix}s_x&0\\0&s_y\end{bmatrix}",
        "Reflection": "F=" + mat(M[:2, :2]),
        "Shearing": r"H=\begin{bmatrix}1&k_x\\k_y&1\end{bmatrix}",
        "Translation": r"T=\begin{bmatrix}1&0&t_x\\0&1&t_y\\0&0&1\end{bmatrix}"}
    st.subheader("🧮 Transformation matrix")
    st.write("General formula:")
    st.latex(rumus[jenis])
    st.write("Homogeneous form, with (x, y) measured from the image centre:")
    st.latex(r"\begin{bmatrix}x'\\y'\\1\end{bmatrix}=" + mat(M) +
             r"\begin{bmatrix}x\\y\\1\end{bmatrix}")
    st.write("2×2 linear part:")
    st.latex(mat(M[:2, :2]))
    st.info(f"det = {np.linalg.det(M[:2, :2]) + 0.0:.3f}. |det| is the area scale factor; "
            "a negative sign means the image orientation is flipped.")
    perbesar = jenis != "Translation" and st.checkbox("Enlarge canvas so the result is not cropped", True)

    hasil = transformasi(img, M, perbesar=perbesar)
    c1, c2 = st.columns(2)
    c1.subheader("Original image")
    c1.image(img)
    c2.subheader("Transformed image")
    layar = c2.empty()
    layar.image(hasil)
    if c2.button("▶ Play animation"):
        for t in np.linspace(0, 1, 25):
            Mt = np.eye(3) + t * (M - np.eye(3))
            if jenis == "Rotation":  # putar sudutnya supaya gambar tidak menciut
                r = np.radians(deg * t)
                Mt[:2, :2] = [[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]]
            if abs(np.linalg.det(Mt)) > 0.05:  # matriks singular tidak bisa digambar
                layar.image(transformasi(img, Mt, perbesar=perbesar))
                time.sleep(0.06)


TIM = [  # (nama, NIM, file foto)
    ("Muhammad Alfarel Febriyanto", "004202500054", "foto1.jpg"),
    ("Farrel Nayaka Ivander", "004202500025", "foto2.jpg"),
    ("Ahmad Faqih", "004202500040", "foto3.jpg"),
    ("Wapiq Avin Natapura", "004202500119", "foto4.jpg"),
]


KELOMPOK = "1"

KARTU = """<style>
.hero {background:linear-gradient(120deg,#0f172a,#1e3a8a,#0891b2); border-radius:36px 36px 90px 36px;
    padding:2.8rem 2rem; margin:1rem 0; box-shadow:0 14px 30px #1e3a8a44}
.hero div {color:white; font-size:1.1rem} .hero b {font-size:2.6rem; display:block}
.grid {display:flex; flex-wrap:wrap; gap:1rem; margin:1rem 0}
.kartu {flex:1; min-width:150px; text-align:center; padding:1.2rem; border-radius:34px 10px;
    background:linear-gradient(160deg,#e0f2fe,#e2e8f0); border:1px solid #93c5fd; transition:transform .25s}
.kartu:hover {transform:translateY(-8px)}
.kartu, .kartu b {color:#0f172a}
.kartu i {font-size:2rem; font-style:normal; display:block}
.kartu img {width:120px; height:120px; border-radius:50%; border:4px solid #2563eb}
</style>"""


def foto_bulat(path):
    try:
        img = ImageOps.fit(ImageOps.exif_transpose(Image.open(path)).convert("RGB"), (240, 240))
    except FileNotFoundError:
        return "<i>🧑‍🎓</i>"
    buf = io.BytesIO()
    img.save(buf, "JPEG")
    return f'<img src="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}">'


def data_uri(nama, lebar):
    """Cari file bernama nama.(jpg/jpeg/png/webp), huruf besar/kecil bebas."""
    for f in Path(__file__).parent.iterdir():
        if f.stem.lower() == nama and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            img = ImageOps.exif_transpose(Image.open(f)).convert("RGBA")
            img.thumbnail((lebar, lebar))
            buf = io.BytesIO()
            img.save(buf, "WEBP", quality=95)
            return f"data:image/webp;base64,{base64.b64encode(buf.getvalue()).decode()}"
    return ""


def buka(nama_menu):
    st.session_state.menu = nama_menu


def halaman_home():
    grup = f" · Group {KELOMPOK}" if KELOMPOK else ""
    logo, gedung = data_uri("poto1", 300), data_uri("poto2", 1400)
    latar = (f'style="background-image:linear-gradient(100deg,{x}ee,{y}cc),url({gedung});'
             f'background-size:cover;background-position:center"') if gedung else ""
    img_logo = (f'<img src="{logo}" style="width:130px;background:white;border-radius:22px;padding:10px">'
                if logo else "")
    st.markdown(KARTU + f'<div class="hero" {latar}>{img_logo}'
                f'<div>🎓 President University · Industrial Engineering · Final Project{grup}</div>'
                '<div><b>Linear Algebra Playground</b>Play around with vectors and matrices ✨</div></div>',
                unsafe_allow_html=True)
    fitur = [("🎛️", "Interactive", "Drag sliders, type values"), ("📈", "2D & 3D plots", "Rotate and zoom them"),
             ("🧮", "Instant results", "Calculated live"), ("🖼️", "Image matrices", "Transform your own photo")]
    st.markdown('<div class="grid">' + "".join(
        f'<div class="kartu"><i>{e}</i><b>{j}</b><br>{d}</div>' for e, j, d in fitur) + "</div>",
        unsafe_allow_html=True)
    st.subheader("👥 Our Team")
    foto = data_uri("poto4", 2400)  # foto bareng: poto4
    if foto:
        st.markdown(f'<img src="{foto}" style="display:block;margin:auto;width:100%;max-width:700px;aspect-ratio:4/3;object-fit:cover;object-position:50% 58%;border-radius:28px;border:4px solid #2563eb">',
                    unsafe_allow_html=True)
    else:
        st.info("Group photo coming soon (poto4)")
    st.markdown('<div class="grid">' + "".join(
        f'<div class="kartu"><b>{n}</b><br>{i}</div>' for n, i, _ in TIM) + "</div>",
        unsafe_allow_html=True)
    st.subheader("🚀 Start exploring")
    c1, c2 = st.columns(2)
    c1.button("📐 Open vector menu →", on_click=buka, args=("Vector Operations",))
    c2.button("🪄 Open transformation menu →", on_click=buka, args=("Geometric Transformations",))


IKON = {"Home": "🏠  Home", "Vector Operations": "📐  Vector Operations",
        "Geometric Transformations": "🪄  Transformations"}
st.markdown("""<style>
[data-testid="stSidebar"] [role="radiogroup"] {gap:.7rem; width:100%}
[data-testid="stSidebar"] [role="radiogroup"] label {width:100%; padding:.85rem 1rem; border-radius:18px;
    background:#ffffff66; border:2px solid #93c5fd; transition:all .25s; cursor:pointer}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {display:none}
[data-testid="stSidebar"] [role="radiogroup"] label p {font-weight:700; font-size:1.05rem}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {transform:translateX(8px); box-shadow:0 6px 16px #2563eb55}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background:linear-gradient(90deg,#2563eb,#0891b2); border-color:transparent; transform:translateX(8px)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {color:white !important}
</style>""", unsafe_allow_html=True)
logo_samping = data_uri("poto1", 200)
if logo_samping:
    st.sidebar.markdown(f'<div style="text-align:center"><img src="{logo_samping}" '
                        'style="width:90px;background:white;border-radius:18px;padding:8px"></div>',
                        unsafe_allow_html=True)
st.sidebar.markdown("### ✨ LinAlg Playground")
menu = st.sidebar.radio("Menu", list(IKON), format_func=IKON.get, key="menu",
                        label_visibility="collapsed")
FILE_LOGO = {"⚪ Real Madrid": "madrid", "🔴 Manchester United": "mu",
             "🔵 Barcelona": "barca", "🩵 Manchester City": "city"}
vibe = st.session_state.get("vibe")
logo_klub = data_uri(FILE_LOGO.get(vibe, ""), 200)
if logo_klub:
    st.sidebar.markdown(f'<div style="text-align:center"><img src="{logo_klub}" style="width:110px"></div>',
                        unsafe_allow_html=True)
# klasemen MU (poto3) nongol di atas halaman saat tema MU dipilih
klasemen = data_uri("poto3", 1000) if vibe == "🔴 Manchester United" else ""
if klasemen:
    st.markdown(f"""<div style="text-align:center;margin-bottom:1rem">
<h3>😭 MU check: 17th place, 14 points from 17 games</h3>
<img src="{klasemen}" style="width:100%;border-radius:20px;border:5px solid #dc2626">
<p>Even our vectors have a better direction. 📉</p></div>""", unsafe_allow_html=True)
if menu == "Vector Operations":
    halaman_vektor()
elif menu == "Geometric Transformations":
    halaman_transformasi()
else:
    halaman_home()

# warna klub menimpa semua elemen
st.markdown(f"""<style>
h1 {{background:linear-gradient(90deg,{x},{y}) !important; color:white !important;
    border-bottom:6px solid {z}; box-shadow:0 8px 22px {x}66 !important}}
.hero {{background:linear-gradient(120deg,{x},{y}); border-bottom:8px solid {z}; box-shadow:0 14px 30px {x}55}}
.kartu {{border:2px solid {x}; background:linear-gradient(160deg,#ffffff,#f1f5f9)}}
.stButton button {{background:linear-gradient(90deg,{x},{y}) !important; color:white !important}}
.stButton button p {{color:white !important}}
[data-testid="stSidebar"] [role="radiogroup"] label {{border-color:{x}}}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background:linear-gradient(90deg,{x},{y})}}
[data-testid="stAlert"] {{border-color:{z}}}
</style>""", unsafe_allow_html=True)

st.markdown("---")
st.caption("LinAlg Playground · President University · Industrial Engineering · Group 1  \n"
           "Built with Python, Streamlit, NumPy, Plotly, and Pillow")
