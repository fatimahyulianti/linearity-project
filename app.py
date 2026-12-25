import base64
import io
from pathlib import Path
from urllib.parse import quote

import numpy as np
import plotly.graph_objects as go
import streamlit as st
import sympy as sp
from PIL import Image, ImageDraw, ImageFont, ImageOps

st.set_page_config(page_title="Linear Algebra Studio", layout="wide")

# ===== DATA TIM: (nama lengkap, nickname, student ID, nomor absen) =====
TEAM = [
    ("Alfonius Nathaniel P.", "Nathan", "004202500136", 2),
    ("Fatimah Yulianti", "Fatim", "004202500118", 12),
    ("Muhammad Fakhri A.", "Fakhri", "004202500017", 22),
    ("Yardikal Habi", "Yudha", "004202500094", 32),
]


TEAM_CLASS = "Class 2"
TEAM_MAJOR = "Industrial Engineering"
TEAM_BATCH = "Batch 2025"


# ===== 0. DESIGN =====
st.html("""<style>
.block-container {max-width: 1180px; padding-top: 3.5rem; padding-bottom: 3rem;}
h1 {letter-spacing: -.02em;} .katex-display {overflow-x: auto; overflow-y: hidden; padding: .25rem 0;}
.st-key-hero, [class*="st-key-head_"] {background: #14213D; border-radius: 12px; padding: 1.5rem 1.75rem;}
.st-key-hero *, [class*="st-key-head_"] * {color: #FFFFFF;}
[class*="st-key-card_"] {background: #FFFFFF;}
.stButton button, .stDownloadButton button {min-height: 2.75rem; border-radius: 8px; font-weight: 600;}
.st-key-v_op div:has(> button), .st-key-t_kind div:has(> button) {display: flex; flex-wrap: wrap; gap: .5rem;}
.st-key-v_op button, .st-key-t_kind button {min-height: 2.5rem; padding: 0 1.1rem; margin: 0;
  border-radius: 999px !important; border-width: 1px !important;}
[class*="st-key-card_"] [data-testid="stPageLink-NavLink"] {background: #0072B2; justify-content: center;
  min-height: 2.75rem; border-radius: 8px;}
[class*="st-key-card_"] [data-testid="stPageLink-NavLink"] * {color: #FFFFFF; font-weight: 600;}
[class*="st-key-card_"] {border-radius: 12px; padding: 1.25rem;}
h2, h3 {letter-spacing: -.01em;} p, li {line-height: 1.6;}
[data-testid="stSidebarNavLink"] {border-radius: 8px; padding: .45rem .7rem; margin: .1rem 0;}
[data-testid="stMetricValue"] {font-weight: 700; color: #009E73;}
[class*="st-key-card_"] hr {margin: .5rem 0;}
@media (max-width: 640px) {
  .block-container {padding-left: 1rem; padding-right: 1rem;} h1 {font-size: 1.7rem;}
  .st-key-hero, [class*="st-key-head_"] {padding: 1rem;}
}
</style>""")

OP_INFO = {
    "Addition": ("Join two vectors head to tail.", r"\mathbf{a}+\mathbf{b}"),
    "Subtraction": ("Find the difference between two vectors.", r"\mathbf{a}-\mathbf{b}"),
    "Scalar multiplication": ("Stretch, shrink or reverse a vector.", r"k\,\mathbf{a}"),
    "Dot product": ("Measure how much two vectors point the same way.", r"\mathbf{a}\cdot\mathbf{b}"),
    "Cross product": ("Build a vector perpendicular to two 3D vectors.", r"\mathbf{a}\times\mathbf{b}"),
    "Magnitude": ("Measure the length of a vector.", r"\lVert\mathbf{a}\rVert"),
    "Angle": ("Find the angle between two vectors.", r"\theta=\angle(\mathbf{a},\mathbf{b})"),
    "Projection": ("Cast the shadow of one vector onto another.", r"\operatorname{proj}_{\mathbf{b}}\mathbf{a}"),
}
TRANSFORM_INFO = {
    "Rotation": ("Turn the image around its centre.", r"R(\theta)"),
    "Scaling": ("Resize along the x and y axes.", r"S(s_x,s_y)"),
    "Reflection": ("Mirror across a line through the centre.", r"F(\varphi)"),
    "Shearing": ("Slant the image horizontally or vertically.", r"H(k_x,k_y)"),
    "Translation": ("Move the image without changing its shape.", r"T(t_x,t_y)"),
}


def header(area, title, info):
    with st.container(key=f"head_{area}"):
        st.caption(area.upper())
        st.subheader(title)
        st.write(f"{info[0]}  ${info[1]}$")


# angka kartun untuk banner: (simbol, x, y, ukuran, warna, miring)
DOODLES = [("1", 40, 70, 58, "#FFD166", -14), ("+", 105, 150, 44, "#FF8FAB", 10), ("2", 165, 62, 46, "#7BDFF2", 12),
           ("π", 215, 145, 56, "#B8F2A6", -8), ("3", 285, 80, 62, "#FF8FAB", -10), ("x", 340, 160, 40, "#FFD166", 8),
           ("Σ", 370, 60, 40, "#CDB4FF", 14)]
art = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 200">' + "".join(
    f'<text x="{x}" y="{y}" font-family="Comic Sans MS, Chalkboard SE, cursive" font-size="{size}" '
    f'font-weight="700" fill="{color}" transform="rotate({tilt} {x} {y})">{char}</text>'
    for char, x, y, size, color, tilt in DOODLES) + "</svg>"
st.html("""<style>
.st-key-hero {position: relative; overflow: hidden; min-height: 210px; justify-content: center;}
.st-key-hero p, .st-key-hero h1 {max-width: 58%; position: relative; z-index: 1;}
.st-key-hero::after {content: ""; position: absolute; top: 0; bottom: 0; right: 1rem; width: 40%;
  background: url("data:image/svg+xml,""" + quote(art) + """") center / contain no-repeat;
  animation: bob 4s ease-in-out infinite; pointer-events: none;}
@keyframes bob {50% {transform: translateY(-8px);}}
@media (max-width: 640px) {
  .st-key-hero p, .st-key-hero h1 {max-width: 100%;}
  .st-key-hero::after {opacity: .18; width: 100%; right: 0;}
}
@media (prefers-reduced-motion: reduce) {.st-key-hero::after {animation: none;}}
</style>""")


def team_photo(number, absen):
    """Foto bulat dari folder team/ (foto1.jpg, dst). Kalau belum ada, tampil nomor."""
    folder = Path(__file__).parent / "team"
    found = [f for f in folder.glob("*") if f.stem.lower() == f"foto{number}"
             and f.suffix.lower() in (".jpg", ".jpeg", ".png")]
    size = (400, 400)
    try:
        photo = ImageOps.fit(ImageOps.exif_transpose(Image.open(found[0])).convert("RGBA"), size)
    except (IndexError, OSError):
        photo = Image.new("RGBA", size, "#DCE8F5")
        ImageDraw.Draw(photo).text((200, 200), str(absen), fill="#14213D", anchor="mm",
                                   font=ImageFont.load_default(size=150))
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 399, 399), fill=255)
    photo.putalpha(mask)
    return photo


st.html("""<style>
.avatar {position: relative; width: 100%; max-width: 190px; aspect-ratio: 1; margin: .5rem auto;}
.avatar img {position: absolute; inset: 9%; width: 82%; height: 82%; border-radius: 50%;}
.avatar .ring {position: absolute; inset: 2%; border-radius: 50%; border: 4px dashed; animation: spin 18s linear infinite;}
.avatar .badge {position: absolute; right: 0; bottom: 4%; min-width: 2.8rem; height: 2.8rem; border-radius: 50%;
  display: flex; align-items: center; justify-content: center; border: 3px solid #FFF; color: #14213D;
  font: 700 1.25rem "Comic Sans MS", "Chalkboard SE", cursive; animation: wiggle 2.5s ease-in-out infinite;}
@keyframes spin {to {transform: rotate(360deg);}}
@keyframes wiggle {50% {transform: translateY(-6px) rotate(10deg);}}
@media (prefers-reduced-motion: reduce) {.avatar * {animation: none !important;}}
</style>""")


def avatar(number, absen):
    color = ["#FFD166", "#FF8FAB", "#7BDFF2", "#B8F2A6"][(number - 1) % 4]
    data = base64.b64encode(to_png(team_photo(number, absen))).decode()
    return (f'<div class="avatar"><div class="ring" style="border-color:{color}"></div>'
            f'<img src="data:image/png;base64,{data}" alt="Foto anggota {number}">'
            f'<span class="badge" style="background:{color}">{absen}</span></div>')


st.html("""<style>
.brand {display: flex; flex-wrap: wrap; align-items: center; gap: .9rem; position: relative; z-index: 1;}
.brand .group {background: #FFD166; color: #14213D !important; border-radius: 999px; padding: .25rem .9rem;
  font-weight: 700; font-size: .85rem; transform: rotate(-4deg);}
.brand .word {font: 800 clamp(2rem, 5vw, 3.2rem) "Comic Sans MS", "Chalkboard SE", cursive; letter-spacing: .06em;}
.brand .word span {display: inline-block; animation: hop 3s ease-in-out infinite;}
@keyframes hop {10% {transform: translateY(-7px);} 20% {transform: translateY(0);}}
@media (prefers-reduced-motion: reduce) {.brand .word span {animation: none;}}
</style>""")


def brand():
    colors = ["#FFD166", "#FF8FAB", "#7BDFF2", "#B8F2A6", "#CDB4FF"]
    letters = "".join(f'<span aria-hidden="true" style="color:{colors[i % 5]};animation-delay:{i * .12:.2f}s">{c}</span>'
                      for i, c in enumerate("LINEARITY"))
    return (f'<div class="brand"><span class="word" role="img" aria-label="Linearity">{letters}</span>'
            '<span class="group">GROUP 2</span></div>')


# ===== 1. MATEMATIKA VEKTOR =====
EPS = 1e-12
A, B, R = r"\color{#0072B2}", r"\color{#D55E00}", r"\color{#009E73}"


def num(x):
    x = float(x)
    return "0" if abs(x) < EPS else f"{x:.6g}"


def tex(v, color=""):
    return "{" + color + r"\begin{pmatrix}" + r"\\".join(map(num, v)) + r"\end{pmatrix}}"


def exact(x):
    return sp.Rational(str(float(x)))


def is_zero(v):
    return np.linalg.norm(v) < EPS


def validate(*vectors):
    for v in vectors:
        if not np.all(np.isfinite(v)) or np.any(np.abs(v) > 1e6):
            raise ValueError("Components must be numbers between -1,000,000 and 1,000,000.")


def angle_between(a, b):
    """Radians. atan2 stays accurate near 0 and 180 degrees."""
    if is_zero(a) or is_zero(b):
        raise ValueError("The angle is undefined because a zero vector has no direction.")
    a3, b3 = np.resize(np.append(a, 0), 3), np.resize(np.append(b, 0), 3)
    return float(np.arctan2(np.linalg.norm(np.cross(a3, b3)), np.dot(a, b)))


def projection(a, b):
    if is_zero(b):
        raise ValueError("Projection onto the zero vector is undefined (b · b = 0).")
    return np.dot(a, b) / np.dot(b, b) * b


def solve(op, a, b, k=1.0):
    """Return (result, list of LaTeX steps, plain-language meaning)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    validate(a, b, np.array([k]))
    pairs = list(zip(a, b))
    dot = float(np.dot(a, b))
    dot_terms = " + ".join(f"({num(x)})({num(y)})" for x, y in pairs)
    if op in ("Addition", "Subtraction"):
        s = "+" if op == "Addition" else "-"
        r = a + b if op == "Addition" else a - b
        inner = r"\\".join(f"{num(x)}{s}({num(y)})" for x, y in pairs)
        return r, [rf"\mathbf{{a}}{s}\mathbf{{b}}", tex(a, A) + s + tex(b, B),
                   r"\begin{pmatrix}" + inner + r"\end{pmatrix}=" + tex(r, R)], \
            "Place the arrows head to tail to see the result."
    if op == "Scalar multiplication":
        r = k * a
        note = "k = 0 gives the zero vector." if k == 0 else \
            f"Length is multiplied by {num(abs(k))}" + (" and the direction reverses." if k < 0 else ".")
        return r, [r"k\mathbf{a}", num(k) + tex(a, A) + "=" + tex(r, R)], note
    if op == "Dot product":
        note = "Zero: the vectors are orthogonal." if abs(dot) <= 1e-9 * np.linalg.norm(a) * np.linalg.norm(b) \
            else "Positive: the angle is acute." if dot > 0 else "Negative: the angle is obtuse."
        return dot, [r"\mathbf{a}\cdot\mathbf{b}=\sum_i a_ib_i", dot_terms + "=" + R + num(dot)], note
    if op == "Cross product":
        if a.size != 3 or b.size != 3:
            raise ValueError("The cross product needs two 3D vectors.")
        r = np.cross(a, b)
        x, y, z = map(num, a)
        u, v, w = map(num, b)
        sub = rf"\begin{{pmatrix}}({y})({w})-({z})({v})\\({z})({u})-({x})({w})\\({x})({v})-({y})({u})\end{{pmatrix}}"
        note = "Zero vector: the inputs are parallel or one is zero." if is_zero(r) else \
            f"Perpendicular to a and b (right-hand rule). Parallelogram area = {num(np.linalg.norm(r))}."
        return r, [r"\mathbf{a}\times\mathbf{b}=\begin{pmatrix}a_2b_3-a_3b_2\\a_3b_1-a_1b_3\\a_1b_2-a_2b_1\end{pmatrix}",
                   sub + "=" + tex(r, R), r"\mathbf{b}\times\mathbf{a}=" + tex(-r)], note
    if op == "Magnitude":
        r = float(np.linalg.norm(a))
        root = sp.latex(sp.sqrt(sum(exact(x) ** 2 for x in a)))
        squares = "+".join(f"({num(x)})^2" for x in a)
        return r, [r"\lVert\mathbf{a}\rVert=\sqrt{\sum_i a_i^2}",
                   rf"\sqrt{{{squares}}}={root}\approx{R}{num(r)}"], "The length of the arrow."
    if op == "Angle":
        rad = angle_between(a, b)
        na, nb = np.linalg.norm(a), np.linalg.norm(b)
        cos = float(np.clip(dot / (na * nb), -1, 1))
        return float(np.degrees(rad)), [
            r"\theta=\arccos\frac{\mathbf{a}\cdot\mathbf{b}}{\lVert\mathbf{a}\rVert\,\lVert\mathbf{b}\rVert}",
            rf"\cos\theta=\frac{{{num(dot)}}}{{({num(na)})({num(nb)})}}={num(cos)}",
            rf"\theta={R}{num(np.degrees(rad))}^\circ\;({num(rad)}\text{{ rad}})"], "The smaller angle between the two arrows."
    if op == "Projection":
        r = projection(a, b)
        bb = float(np.dot(b, b))
        return r, [r"\operatorname{proj}_{\mathbf{b}}\mathbf{a}=\frac{\mathbf{a}\cdot\mathbf{b}}{\mathbf{b}\cdot\mathbf{b}}\mathbf{b}",
                   rf"\frac{{{num(dot)}}}{{{num(bb)}}}" + tex(b, B) + "=" + tex(r, R),
                   r"\mathbf{a}-\operatorname{proj}_{\mathbf{b}}\mathbf{a}=" + tex(a - r)], \
            "The shadow of a on the line through b. The remainder is perpendicular to b."
    raise ValueError("Unknown operation.")


# ===== 2. MATRIKS TRANSFORMASI =====
def rotation(deg):
    t = np.radians(deg)
    return np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])


def scaling(sx, sy):
    if sx <= 0 or sy <= 0:
        raise ValueError("Scale factors must be greater than zero.")
    return np.diag([sx, sy, 1.0])


def reflection(line_deg):
    """Reflect across the line through the centre at this angle."""
    t = np.radians(2 * line_deg)
    return np.array([[np.cos(t), np.sin(t), 0], [np.sin(t), -np.cos(t), 0], [0, 0, 1]])


def shearing(kx, ky):
    if abs(1 - kx * ky) < 1e-6:
        raise ValueError("kx · ky = 1 makes the determinant zero: the image collapses to a line.")
    return np.array([[1, kx, 0], [ky, 1, 0], [0, 0, 1.0]])


def translation(tx, ty):
    return np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1.0]])


# ===== 3. PENGOLAHAN GAMBAR =====
Image.MAX_IMAGE_PIXELS = 30_000_000
MAX_SIDE, MAX_OUTPUT = 1600, 16_000_000


def load_image(data):
    if len(data) > 10 * 1024 * 1024:
        raise ValueError("The file is larger than 10 MB.")
    try:
        img = Image.open(io.BytesIO(data))
        if img.format not in ("PNG", "JPEG", "MPO"):
            raise ValueError("unsupported format")
        if img.width * img.height > Image.MAX_IMAGE_PIXELS:
            raise ValueError("too many pixels")
        img = ImageOps.exif_transpose(img).convert("RGBA")
    except Exception as err:
        raise ValueError("This file could not be read. Upload a PNG or JPEG under 30 megapixels.") from err
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    return img


def sample_image():
    img = Image.new("RGBA", (480, 360), "#E8EEF7")
    d = ImageDraw.Draw(img)
    for box in ((150, 60, 200, 300), (150, 60, 340, 110), (150, 160, 290, 205)):
        d.rectangle(box, fill="#0072B2")
    d.ellipse((30, 30, 90, 90), fill="#D55E00")
    return img


def pixel_matrix(size, matrix, fit):
    """Convert a centred, y-up matrix into pixel coordinates. Returns (P, output size)."""
    w, h = size
    flip = np.diag([1.0, -1.0, 1.0])
    centred = flip @ matrix @ flip
    if fit:
        corners = np.array([[x, y, 1] for x in (-w / 2, w / 2) for y in (-h / 2, h / 2)])
        moved = (centred @ corners.T)[:2]
        low, high = moved.min(axis=1), moved.max(axis=1)
        out = np.maximum(np.ceil(high - low - 1e-6), 1)
        place = translation(*-low)
    else:
        out = np.array([w, h], float)
        place = translation(w / 2, h / 2)
    p = place @ centred @ translation(-w / 2, -h / 2)
    s = min(1.0, float(np.sqrt(MAX_OUTPUT / (out[0] * out[1]))))
    p = np.diag([s, s, 1.0]) @ p
    return p, (max(int(out[0] * s), 1), max(int(out[1] * s), 1))


def warp(img, matrix, fit=False):
    p, size = pixel_matrix(img.size, matrix, fit)
    inverse = np.round(np.linalg.inv(p), 9)  # Pillow maps output pixels back to input pixels
    return img.transform(size, Image.Transform.AFFINE, tuple(inverse[:2].ravel()),
                         resample=Image.Resampling.BILINEAR)


def to_png(img):
    buffer = io.BytesIO()
    img.save(buffer, "PNG")
    return buffer.getvalue()


# ===== 4. GRAFIK =====
BLUE, ORANGE, GREEN, INK = "#0072B2", "#D55E00", "#009E73", "#14213D"


def figure(arrows, dim, polygon=None, arc=None):
    points = [p for _, s, e, *_ in arrows for p in (s, e)] + list(polygon if polygon is not None else [])
    reach = float(np.abs(points).max()) * 1.2 or 1.0
    fig = go.Figure()
    Trace = go.Scatter if dim == 2 else go.Scatter3d

    def xyz(seq):
        arr = np.array(seq, float)
        return dict(zip("xyz"[:dim], arr.T))

    if polygon is not None:
        if dim == 2:
            fig.add_trace(go.Scatter(**xyz(list(polygon) + [polygon[0]]), fill="toself", mode="lines",
                                     line_width=0, fillcolor="rgba(0,158,115,.12)", name="Parallelogram"))
        else:
            fig.add_trace(go.Mesh3d(**xyz(polygon), i=[0, 0], j=[1, 2], k=[2, 3], color=GREEN,
                                    opacity=.2, name="Parallelogram"))
    for label, start, end, colour, dashed in arrows:
        line = dict(color=colour, width=3 if dim == 2 else 6, dash="dash" if dashed else "solid")
        extra = {}
        if dim == 2:
            extra["marker"] = dict(symbol="arrow", size=[0, 14], angleref="previous", color=colour)
        fig.add_trace(Trace(**xyz([start, end]), mode="lines+markers" if dim == 2 else "lines",
                            line=line, name=label, **extra))
        fig.add_trace(Trace(**xyz([end]), mode="text", text=[label], textposition="top center",
                            textfont=dict(color=colour, size=13), showlegend=False, hoverinfo="skip"))
        v = np.subtract(end, start)
        length = np.linalg.norm(v)
        if dim == 3 and length > 0:
            u = v / length
            fig.add_trace(go.Cone(x=[end[0]], y=[end[1]], z=[end[2]], u=[u[0]], v=[u[1]], w=[u[2]],
                                  anchor="tip", sizemode="absolute", sizeref=reach * .1,
                                  colorscale=[[0, colour], [1, colour]], showscale=False, hoverinfo="skip"))
    if arc is not None:
        fig.add_trace(Trace(**xyz(arc), mode="lines", line=dict(color=INK, width=2), name="Angle θ"))
    span = [-reach, reach]
    fig.update_layout(height=500, margin=dict(l=0, r=0, t=10, b=0), legend=dict(orientation="h"),
                      paper_bgcolor="white", plot_bgcolor="white", font_color=INK)
    if dim == 2:
        fig.update_xaxes(range=span, title="x", zerolinecolor=INK, gridcolor="#E3E8F0")
        fig.update_yaxes(range=span, title="y", zerolinecolor=INK, gridcolor="#E3E8F0",
                         scaleanchor="x", scaleratio=1)
    else:
        axis = dict(range=span)
        fig.update_layout(scene=dict(xaxis=axis, yaxis=axis, zaxis=axis, aspectmode="cube"))
    fig.update_layout(height=460, uirevision=dim, legend=dict(y=-.12, x=0),
                      hoverlabel=dict(bgcolor="white"))
    if dim == 3:
        fig.update_layout(scene_camera=dict(eye=dict(x=1.5, y=1.5, z=1.1)))
    return fig


# ===== PENJELASAN HASIL =====
SYMBOLS = {"Addition": "➕", "Subtraction": "➖", "Scalar multiplication": "✖️", "Dot product": "•",
           "Cross product": "⨯", "Magnitude": "📏", "Angle": "∠", "Projection": "⤵",
           "Rotation": "↻", "Scaling": "⤢", "Reflection": "⇋", "Shearing": "▱", "Translation": "✥"}


def show(v):
    return "(" + ", ".join(num(x) for x in v) + ")"


def explain(op, a, b, k, r):
    """Return (why this result, how to read the graph, conclusion) using the current numbers."""
    if op == "Addition":
        return ("Matching components are added: " + "; ".join(f"{n}: {num(x)} + ({num(y)}) = {num(z)}" for n, x, y, z in zip("xyz", a, b, r)) + ".",
                "Blue is a, orange is b. The dashed orange arrow is b moved to the tip of a. The green arrow runs from the origin to where you end up.",
                f"a + b = {show(r)}: doing movement a and then movement b equals this single movement.")
    if op == "Subtraction":
        return ("a − b means a + (−b). Each component of b is subtracted: " + "; ".join(f"{n}: {num(x)} − ({num(y)}) = {num(z)}" for n, x, y, z in zip("xyz", a, b, r)) + ".",
                "The dashed orange arrow is −b, which is b pointing the opposite way. Green is the difference.",
                f"a − b = {show(r)}: this is the movement needed to get from the tip of b to the tip of a.")
    if op == "Scalar multiplication":
        return (f"Every component of a is multiplied by k = {num(k)}.",
                "Blue is the original a. The dashed green arrow is k·a, on the same line through the origin.",
                f"k·a = {show(r)}. The length is {num(abs(k))} times the original" + (", pointing the opposite way." if k < 0 else "."))
    if op == "Dot product":
        sign = "zero, so the vectors are perpendicular" if abs(r) < 1e-9 else \
            "positive, so the vectors lean the same way" if r > 0 else "negative, so the vectors lean opposite ways"
        return ("Matching components are multiplied, then added: " + " + ".join(f"({num(x * y)})" for x, y in zip(a, b)) + f" = {num(r)}.",
                "The solid green arrow is the shadow of a on b. A longer shadow in b's direction gives a larger positive dot product. The dashed green line is the leftover part.",
                f"a · b = {num(r)} is {sign}. The answer is a number, not a vector.")
    if op == "Cross product":
        return (f"Each component uses the other two axes. Check: a · (a × b) = {num(np.dot(a, r))} and b · (a × b) = {num(np.dot(b, r))}, so the result is perpendicular to both.",
                "The shaded shape is the parallelogram made by a and b. Green sticks out at a right angle from it, following the right-hand rule. Drag the graph to rotate it.",
                f"a × b = {show(r)}. Its length, {num(np.linalg.norm(r))}, equals the parallelogram's area.")
    if op == "Magnitude":
        return ("This is Pythagoras: square each component (" + ", ".join(num(x * x) for x in a) + f"), add them to get {num(np.dot(a, a))}, then take the square root.",
                "The dashed green steps walk along x, then y (then z). The blue arrow is the straight shortcut.",
                f"The length of a is {num(r)} units.")
    if op == "Angle":
        kind = "a right angle" if abs(r - 90) < 1e-6 else "an acute angle" if r < 90 else "an obtuse angle"
        return (f"The dot product is {num(np.dot(a, b))} and the lengths are {num(np.linalg.norm(a))} and {num(np.linalg.norm(b))}. Dividing gives cos θ, and arccos turns it back into an angle.",
                "The dark curve between the blue and orange arrows is θ. The wider the opening, the larger the angle.",
                f"θ = {num(r)}°, which is {kind}.")
    return (f"The factor (a · b) / (b · b) = {num(np.dot(a, b))} / {num(np.dot(b, b))} says how many copies of b fit in the shadow of a.",
            "Solid green is the projection, lying on the line of b. The dashed green line meets it at a right angle and ends at the tip of a.",
            f"The projection of a onto b is {show(r)}: the part of a that points along b.")


TRANSFORM_TEXT = {
    "Rotation": "Every point keeps its distance from the centre and turns by the same angle. A positive angle turns counterclockwise.",
    "Scaling": "Each x coordinate is multiplied by sx and each y by sy. Above 1 enlarges, below 1 shrinks.",
    "Reflection": "Every point jumps to the other side of the mirror line, at the same distance from it.",
    "Shearing": "Points slide sideways in proportion to their distance from an axis, so rectangles become parallelograms.",
    "Translation": "The same amount is added to every point, so the shape and size stay the same.",
}


# ===== 5. HALAMAN VEKTOR =====
OPS = ["Addition", "Subtraction", "Scalar multiplication", "Dot product",
       "Cross product", "Magnitude", "Angle", "Projection"]
VECTOR_DEFAULTS = {"v_a0": 1.0, "v_a1": 2.0, "v_a2": 3.0, "v_b0": 4.0, "v_b1": 5.0, "v_b2": 6.0, "v_k": 2.0}
EXAMPLES = {
    "Perpendicular": ((1, 0, 0), (0, 1, 0)), "Parallel": ((1, 2, 3), (2, 4, 6)),
    "Opposite": ((1, 1, 0), (-1, -1, 0)), "Zero vector b": ((3, 4, 0), (0, 0, 0)),
}


def load_example():
    name = st.session_state.example
    if name in EXAMPLES:
        for key, values in zip("ab", EXAMPLES[name]):
            for i, x in enumerate(values):
                st.session_state[f"v_{key}{i}"] = float(x)


def reset():
    st.session_state.update(VECTOR_DEFAULTS)
    st.session_state.example = "Choose an example"


def vector_page():
    for key, value in VECTOR_DEFAULTS.items():
        st.session_state.setdefault(key, value)

    st.title("Vector operations")
    st.sidebar.markdown("**Graph colours**  \n:blue[Vector a] · :orange[Vector b] · :green[Result]")
    op = st.segmented_control("Operation", OPS, key="v_op",
                              format_func=lambda o: f"{SYMBOLS[o]}  {o}") or "Addition"
    header("vectors", op, OP_INFO[op])
    controls, graph = st.columns([1, 2], gap="large")

    with controls, st.container(border=True, key="card_vinput"):
        st.markdown("**Inputs**")
        if op == "Cross product":
            dim = 3
            st.caption("The cross product uses 3D vectors.")
        else:
            dim = 2 if st.radio("Dimension", ["3D", "2D"], horizontal=True, key="v_dim") == "2D" else 3

        def vector_input(name, colour):
            st.markdown(rf"Vector $\color{{{colour}}}\mathbf{{{name}}}$")
            return np.array([col.number_input(f"{name} {'xyz'[i]}", -1e6, 1e6, key=f"v_{name}{i}", format="%g")
                             for i, col in enumerate(st.columns(dim))])

        a = vector_input("a", BLUE)
        needs_b = op not in ("Scalar multiplication", "Magnitude")
        b = vector_input("b", ORANGE) if needs_b else np.zeros(dim)
        k = st.number_input("Scalar k", -1e6, 1e6, key="v_k") if op == "Scalar multiplication" else 1.0
        st.selectbox("Example inputs", ["Choose an example", *EXAMPLES], key="example", on_change=load_example)
        st.button("Reset values", on_click=reset, icon=":material/restart_alt:", width="stretch")

    try:
        result, steps, meaning = solve(op, a, b, k)
    except ValueError as err:
        result, steps, meaning = None, [], ""
        graph.warning(str(err), icon=":material/warning:")

    o = np.zeros(dim)
    arrows = [("a", o, a, BLUE, False)]
    if needs_b:
        arrows.append(("b", o, b, ORANGE, False))
    polygon = arc = None

    if result is not None:
        if op == "Addition":
            arrows += [("b shifted", a, result, ORANGE, True), ("a + b", o, result, GREEN, False)]
            polygon = [o, a, result, b]
        elif op == "Subtraction":
            arrows += [("−b", o, -b, ORANGE, True), ("a − b", o, result, GREEN, False)]
        elif op == "Scalar multiplication":
            arrows.append(("k·a", o, result, GREEN, True))
        elif op in ("Projection", "Dot product") and not is_zero(b):
            p = projection(a, b)
            arrows += [("projection", o, p, GREEN, False), ("perpendicular", p, a, GREEN, True)]
        elif op == "Cross product":
            shown, label = result, "a × b"
            if st.toggle("Show unit normal instead of true length") and not is_zero(result):
                shown, label = result / np.linalg.norm(result), "unit normal"
            arrows.append((label, o, shown, GREEN, False))
            polygon = [o, a, a + b, b]
        elif op == "Magnitude":
            corner = o.copy()
            for i in range(dim):
                nxt = corner.copy()
                nxt[i] = a[i]
                arrows.append((f"{'xyz'[i]} part", corner, nxt, GREEN, True))
                corner = nxt
        elif op == "Angle":
            u = a / np.linalg.norm(a)
            w = b - np.dot(b, u) * u
            if np.linalg.norm(w) < 1e-9 * np.linalg.norm(b):  # parallel or opposite
                axis = np.eye(dim)[np.argmin(np.abs(u))]
                w = axis - np.dot(axis, u) * u
            w = w / np.linalg.norm(w)
            radius = .35 * min(np.linalg.norm(a), np.linalg.norm(b))
            arc = [radius * (np.cos(t) * u + np.sin(t) * w) for t in np.linspace(0, np.radians(result), 40)]

    with graph, st.container(border=True, key="card_graph"):
        st.plotly_chart(figure(arrows, dim, polygon, arc), width="stretch")

    if result is not None:
        answer, working = st.columns([1, 2], gap="large")
        with answer, st.container(border=True, key="card_result"):
            st.markdown("**Result**")
            if np.ndim(result):
                st.latex(tex(result, R))
            else:
                st.metric(op, num(result) + ("°" if op == "Angle" else ""))
            st.caption(meaning)
        with working, st.container(border=True, key="card_steps"):
            st.markdown("**Calculation breakdown**")
            for number, line in enumerate(steps, 1):
                st.caption(f"Step {number}")
                st.latex(line)
        why, guide, conclusion = explain(op, a, b, k, result)
        with st.container(border=True, key="card_explain"):
            first, second = st.columns(2, gap="large")
            first.markdown("**🔍 Why this result?**")
            first.write(why)
            second.markdown("**📈 How to read the graph**")
            second.write(guide)
            st.success(f"**Conclusion:** {conclusion}")


# ===== 6. HALAMAN TRANSFORMASI =====
def bmatrix(m):
    rows = r"\\".join("&".join("0" if abs(x) < 1e-9 else f"{x:.4g}" for x in row) for row in m)
    return r"\begin{bmatrix}" + rows + r"\end{bmatrix}"


def use_sample():
    st.session_state.pop("image_bytes", None)
    st.session_state.upload_id += 1  # a new key empties the uploader


def transform_page():
    st.title("Geometric transformations")
    kind = st.segmented_control("Transformation", ["Rotation", "Scaling", "Reflection", "Shearing", "Translation"], key="t_kind",
                                format_func=lambda o: f"{SYMBOLS[o]}  {o}") or "Rotation"
    header("transformations", kind, TRANSFORM_INFO[kind])
    controls, view = st.columns([1, 2], gap="large")

    with controls, st.container(border=True, key="card_tinput"):
        st.markdown("**Image and parameters**")
        st.session_state.setdefault("upload_id", 0)
        upload = st.file_uploader("Upload a PNG or JPEG (up to 10 MB)", type=["png", "jpg", "jpeg"],
                                  key=f"upload_{st.session_state.upload_id}")
        if upload:
            st.session_state.image_bytes = upload.getvalue()
        st.button("Use sample image", on_click=use_sample, icon=":material/image:", width="stretch")
        try:
            data = st.session_state.get("image_bytes")
            img = load_image(data) if data else sample_image()
            if upload and st.session_state.get("loaded") != upload.file_id:
                st.session_state.loaded = upload.file_id
                st.toast("Image loaded", icon=":material/check_circle:")
        except ValueError as err:
            st.error(str(err), icon=":material/error:")
            st.stop()
        matrix = None
        try:
            if kind == "Rotation":
                matrix = rotation(st.slider("Angle in degrees (counterclockwise)", -180, 180, key="t_angle"))
            elif kind == "Scaling":
                lock = st.checkbox("Keep proportions", key="t_lock")
                sx = st.slider("Horizontal factor", 0.1, 3.0, step=0.1, key="t_sx")
                sy = sx if lock else st.slider("Vertical factor", 0.1, 3.0, step=0.1, key="t_sy")
                matrix = scaling(sx, sy)
            elif kind == "Reflection":
                axes = {"x-axis": 0, "y-axis": 90, "Line y = x": 45, "Line y = −x": 135, "Custom line": None}
                angle = axes[st.selectbox("Mirror line", list(axes), key="t_axis")]
                if angle is None:
                    angle = st.slider("Line angle in degrees", 0, 180, key="t_line")
                matrix = reflection(angle)
            elif kind == "Shearing":
                kx = st.slider("Horizontal shear kx", -1.5, 1.5, step=0.05, key="t_kx")
                ky = st.slider("Vertical shear ky", -1.5, 1.5, step=0.05, key="t_ky")
                matrix = shearing(kx, ky)
            else:
                st.session_state["t_tx"] = max(-img.width, min(img.width, st.session_state.get("t_tx", img.width // 5)))
                tx = st.slider("Move right (px)", -img.width, img.width, key="t_tx")
                st.session_state["t_ty"] = max(-img.height, min(img.height, st.session_state.get("t_ty", img.height // 5)))
                ty = st.slider("Move up (px)", -img.height, img.height, key="t_ty")
                matrix = translation(tx, ty)
        except ValueError as err:
            st.warning(str(err), icon=":material/warning:")

        modes = ["Keep original frame", "Fit whole result"]
        st.session_state.setdefault(f"t_fit_{kind}", modes[0 if kind == "Translation" else 1])
        fit = st.radio("Canvas", modes, key=f"t_fit_{kind}") == modes[1]

    with view:
        left, right = st.columns(2)
        before = left.container(border=True, key="card_before")
        after = right.container(border=True, key="card_after")
        before.markdown("**Original**")
        before.caption(f"{img.width} × {img.height} px")
        before.image(img, width="stretch")
        after.markdown("**Transformed**")
        if matrix is None:
            after.write("Change the parameters to see a result.")
        else:
            with st.spinner("Transforming image…"):
                result = warp(img, matrix, fit)
            after.caption(f"{result.width} × {result.height} px")
            after.image(result, width="stretch")
            controls.download_button("Download PNG", to_png(result), f"{kind.lower()}.png", "image/png",
                                     icon=":material/download:", width="stretch")
            if st.toggle("Overlay the original on the result"):
                st.image(Image.blend(warp(img, matrix), img, 0.4), caption="Both in the original frame")
            with st.container(border=True, key="card_why"):
                st.markdown("**🔍 What happened to the image?**")
                st.write(TRANSFORM_TEXT[kind])
                corner = np.array([img.width / 2, img.height / 2, 1.0])
                moved = matrix @ corner
                st.write("Example: measured from the centre, the top-right corner "
                         f"({num(corner[0])}, {num(corner[1])}) moves to ({num(moved[0])}, {num(moved[1])}). "
                         "This is the matrix multiplied by the point, and every pixel follows the same rule.")
            st.subheader("Transformation matrix")
            st.latex("M=" + bmatrix(matrix))
            st.latex(rf"\det M={matrix[0, 0] * matrix[1, 1] - matrix[0, 1] * matrix[1, 0]:.4g}")
            with st.expander("Pixel-coordinate matrix"):
                st.write("Image rows count downward, so the app flips the y-axis and moves the origin to the centre.")
                st.latex("M_{pixel}=" + bmatrix(pixel_matrix(img.size, matrix, fit)[0]))


# ===== 7. BERANDA DAN MENU =====
def home_page():
    with st.container(key="hero"):
        st.html(brand())
        st.title("Linear Algebra Studio")
        st.write("Learn vectors and matrix transformations by changing the numbers "
                 "and seeing the calculation and the picture update together.")
    st.subheader("How it works")
    steps = [("1. Choose", "Pick an operation or a transformation."),
             ("2. Adjust", "Enter components, or upload an image and set the parameters."),
             ("3. Understand", "Read the formula and compare the graph or images.")]
    for i, (column, (title, text)) in enumerate(zip(st.columns(3), steps)):
        with column, st.container(border=True, key=f"card_step{i}", height="stretch"):
            st.markdown(f"**{title}**")
            st.write(text)
    st.subheader("Topics")
    modules = [("Vector operations", OP_INFO, VECTORS, "Open vector operations"),
               ("Geometric transformations", TRANSFORM_INFO, TRANSFORMS, "Open transformations")]
    for column, (title, topics, page, label) in zip(st.columns(2), modules):
        with column, st.container(border=True, key=f"card_{page.url_path}", height="stretch"):
            st.markdown(f"**{title}**")
            st.markdown("\n".join(f"- {name}: ${info[1]}$" for name, info in topics.items()))
            st.page_link(page, label=label, icon=":material/arrow_forward:")
    st.subheader("Meet Linearity · Group 2")
    for i, (column, (name, nickname, student_id, absen)) in enumerate(zip(st.columns(4), TEAM), 1):
        with column, st.container(border=True, key=f"card_member{i}", height="stretch"):
            st.html(avatar(i, absen))
            st.markdown(f"**{name}**")
            st.markdown(f":blue[“{nickname}”]")
            st.caption(f"Student ID: {student_id}  \nClass: {TEAM_CLASS}  \nMajor: {TEAM_MAJOR}  \nBatch: {TEAM_BATCH}")


HOME = st.Page(home_page, title="Home", icon=":material/home:", default=True)
VECTORS = st.Page(vector_page, title="Vector operations", icon=":material/north_east:")
TRANSFORMS = st.Page(transform_page, title="Geometric transformations", icon=":material/transform:")

DEFAULTS = {"v_op": "Addition", "v_dim": "3D", "t_kind": "Rotation", "t_angle": 30, "t_lock": True,
            "t_sx": 1.5, "t_sy": 1.0, "t_axis": "y-axis", "t_line": 30, "t_kx": 0.5, "t_ky": 0.0}
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

# Keep widget values when moving between pages.
for key in list(st.session_state):
    if str(key).startswith(("v_", "t_")):
        st.session_state[key] = st.session_state[key]

st.sidebar.caption("Linearity · Group 2")
st.navigation({"": [HOME], "Modules": [VECTORS, TRANSFORMS]}).run()