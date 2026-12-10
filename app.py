"""Demo prediksi G_Ic propagation (DCB Mode I), MT5022 Kelompok 4.

Wizard 4 langkah: isi data laminat, lalu lihat grafik prediksi.
Semua angka hasil dibaca dari data/ dan outputs/ (hasil notebook).
"""
import base64
import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from gic_model import FEATURE_SETS, LABELS, TARGET, make_pipeline

HERE = Path(__file__).parent
INK, MUTED, FAINT, LINE, ACCENT, PANEL, BG = (
    "#17232f", "#5c6670", "#b6bcc2", "#e3e7ea", "#b4460f", "#f3f5f6", "#e6eaed")
LOG_TICKS = [30, 100, 300, 1000, 3000, 10000]
DOSE_COLS = ["kadar_wt_persen", "berat_areal_gsm", "tebal_film_um", "jarak_jahit_mm"]
DOSE_BY_TYPE = {
    "nanopengisi": "kadar_wt_persen",
    "veil/nanoserat polimer": "berat_areal_gsm",
    "pengubah matriks (karet/termoplastik)": "kadar_wt_persen",
    "film termoplastik": "tebal_film_um",
    "lapisan resin/adhesif": "tebal_film_um",
    "jahitan": "jarak_jahit_mm",
}
EXTRA = ["vf_persen", "suhu_curing_c", "waktu_curing_menit", "tebal_2h_mm", "lebar_b_mm", "a0_mm"]
DEFAULTS = {
    "jenis_serat": "Carbon", "jenis_matriks": "Epoxy", "arsitektur": "UD", "jenis_toughener": "tidak ada",
    "metode_manufaktur": "Autoclave", "standar_uji": "ASTM D5528", "metode_reduksi": "MBT",
    "definisi_prop": "rata-rata rentang rambat",
}
STEPS = [
    ("Bahan", ["jenis_serat", "jenis_matriks", "arsitektur", "jenis_toughener"]),
    ("Proses dan uji", ["metode_manufaktur", "standar_uji", "metode_reduksi", "definisi_prop"]),
    ("Spesimen dan curing", EXTRA),
    ("Hasil prediksi", []),
]
SHOW = {"NR": "Tidak dilaporkan", "tidak ada": "Tidak ada", "tidak jelas": "Tidak jelas"}


def num(x, digits=0):
    """Angka gaya Indonesia: titik ribuan, koma desimal."""
    return f"{x:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def persen(x):
    """Dibulatkan setengah ke atas, sama dengan angka di slide."""
    return f"{int(x * 100 + 0.5)}%"


def pretty(v):
    v = str(v)
    return SHOW.get(v, v[:1].upper() + v[1:])


st.set_page_config(page_title="Prediksi G_Ic | Kelompok 4", layout="centered")

LOGO = f"""<svg xmlns="http://www.w3.org/2000/svg" width="34" height="22" viewBox="0 0 34 22">
<path d="M2 3 C 10 4, 14 9, 18 10.4 L 32 10.4" fill="none" stroke="{ACCENT}" stroke-width="2.6" stroke-linecap="round"/>
<path d="M2 19 C 10 18, 14 13, 18 11.6 L 32 11.6" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/></svg>"""

st.html(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');
.stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp h1, .stApp h2, .stApp h3,
[data-baseweb="select"] * {{ font-family: "IBM Plex Sans", "Segoe UI", system-ui, sans-serif; }}
.stApp {{ background: {BG}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ max-width: 980px; padding-top: 3rem; padding-bottom: 3rem; }}
[data-testid="stElementToolbar"], [data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] {{ display: none; }}

/* kartu utama */
.st-key-card {{ background: #fff; border-radius: 18px; padding: 14px; box-shadow: 0 1px 2px rgba(23,35,47,.06), 0 12px 40px rgba(23,35,47,.08); }}
.st-key-side {{ background: {PANEL}; border-radius: 12px; padding: 22px 16px 18px; min-height: 560px; }}
.st-key-main {{ padding: 18px 16px 6px 8px; min-height: 560px; display: flex; flex-direction: column; }}
.st-key-body {{ min-height: 452px; }}
.brand {{ display: flex; align-items: center; gap: 10px; margin: 0 0 26px 4px; }}
.side-title {{ font-size: 1.28rem; line-height: 1.3; color: {INK}; font-weight: 500; margin: 0 0 22px 4px; }}

/* daftar langkah */
[class*="st-key-nav"] button {{ justify-content: flex-start; width: 100%; border: none; background: transparent;
  color: {MUTED}; min-height: 40px; padding: 0 10px; border-radius: 8px; box-shadow: none; }}
[class*="st-key-nav"] button p {{ font-size: .92rem; }}
[class*="st-key-nav"] button > div {{ justify-content: flex-start; width: 100%; }}
[class*="st-key-nav"] button:hover {{ background: #e8ecee; color: {INK}; }}
[class*="st-key-nav"] {{ margin-bottom: -10px; }}
.done button {{ color: {INK} !important; }}

.live {{ margin: 28px 4px 0; padding-top: 14px; border-top: 1px solid {LINE}; }}
.live small {{ color: {MUTED}; font-size: .8rem; }}
.live div {{ font-size: 1.5rem; font-weight: 600; color: {INK}; font-variant-numeric: tabular-nums; }}
.live span {{ font-size: .85rem; color: {MUTED}; font-weight: 400; margin-left: 4px; }}

/* form */
.stApp label p {{ color: {MUTED} !important; font-size: .84rem !important; }}
[data-baseweb="select"] > div, [data-testid="stNumberInputContainer"] {{ min-height: 44px; background: #fff; border-color: {LINE}; }}
[data-baseweb="select"] {{ cursor: pointer; }}
.step-head {{ font-size: .84rem; color: {MUTED}; margin: 0 0 2px; }}
.step-name {{ font-size: 1.15rem; color: {INK}; font-weight: 600; margin: 0 0 14px; }}

/* tombol bawah */
.st-key-next button {{ background: {INK}; border-color: {INK}; color: #fff; min-height: 40px; padding: 0 16px; }}
.st-key-next button:hover {{ background: #0f1a24; border-color: #0f1a24; color: #fff; }}
.st-key-back button, .st-key-reset button {{ min-height: 40px; border-color: {LINE}; color: {INK}; background: #fff; }}

/* hasil */
.res-num {{ font-size: 2.8rem; font-weight: 600; color: {INK}; line-height: 1; font-variant-numeric: tabular-nums; }}
.res-num span {{ font-size: 1rem; color: {MUTED}; font-weight: 400; margin-left: 6px; }}
.res-sub {{ color: {MUTED}; font-size: .9rem; margin-top: 8px; }}
.res-sub b {{ color: {INK}; font-weight: 600; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }}
.chip {{ font-size: .8rem; padding: 4px 10px; border-radius: 999px; background: {PANEL}; color: {INK}; }}
.chip.warn {{ background: #fbeee6; color: #8a3409; }}
[data-testid="stCaptionContainer"] {{ opacity: 1; }}
[data-testid="stCaptionContainer"] p {{ font-size: .78rem; color: {MUTED}; }}
.chart-title {{ font-size: .86rem; color: {INK}; font-weight: 600; margin: 18px 0 0; }}

@media (max-width: 640px) {{
  .block-container {{ padding-top: 1rem; }}
  .st-key-side, .st-key-main {{ min-height: 0; }}
}}
</style>""")
st.html("<script>document.documentElement.lang = 'id'</script>", unsafe_allow_javascript=True)


@alt.theme.register("kel4", enable=True)
def chart_theme():
    return alt.theme.ThemeConfig({"config": {
        "font": "IBM Plex Sans, Segoe UI, system-ui, sans-serif",
        "view": {"stroke": None},
        "locale": {"number": {"decimal": ",", "thousands": ".", "grouping": [3], "currency": ["", ""]}},
        "axis": {"labelColor": MUTED, "titleColor": MUTED, "gridColor": "#eef1f3", "domainColor": FAINT,
                 "tickColor": FAINT, "labelFontSize": 11, "titleFontSize": 11, "titleFontWeight": 400},
    }})


def show(chart, height="content", desc=None):
    st.altair_chart(chart, width="stretch", height=height, theme=None, alt=desc)


@st.cache_data
def load():
    data = pd.read_csv(HERE / "data" / "data_bersih.csv")
    summary = json.loads((HERE / "outputs" / "ringkasan.json").read_text(encoding="utf-8"))
    return data, summary


@st.cache_resource
def train(name, feature_set, log_target):
    data, _ = load()
    return make_pipeline(name, feature_set, log_target).fit(data, data[TARGET])


try:
    data, S = load()
    config = S["model"]
    with st.spinner("Menyiapkan model..."):
        model = train(config["nama"], config["fitur"], config["log"])
except FileNotFoundError as error:
    st.error(f"File {Path(error.filename).name} belum ada. Jalankan semua sel tubes_gic_dcb.ipynb, lalu muat ulang.")
    st.stop()
except (KeyError, ValueError) as error:
    st.error(f"Data bersih tidak cocok dengan model ({error}). Jalankan ulang notebook, lalu muat ulang.")
    st.stop()

features = FEATURE_SETS[config["fitur"]]
if not any(c in features for c in EXTRA):
    STEPS = [s for s in STEPS if s[1] is not EXTRA]
LAST = len(STEPS) - 1
st.session_state["step"] = min(st.session_state.get("step", 0), LAST)
ss = st.session_state
ss.setdefault("step", 0)
ss.setdefault("vals", dict(DEFAULTS))
ss.setdefault("gen", 0)
vals = ss.vals


def go(i):
    ss.step = max(0, min(LAST, i))


def reset():
    ss.vals = dict(DEFAULTS)
    ss.step = 0
    # Kunci widget baru, supaya pilihan lama di layar tidak menimpa nilai awal.
    ss.gen += 1


def build_row():
    row = {c: vals.get(c, DEFAULTS.get(c)) for c in DEFAULTS}
    for c in DOSE_COLS:
        row[c] = 0.0
    dose = DOSE_BY_TYPE.get(row["jenis_toughener"])
    if dose:
        v = vals.get(dose)
        row[dose] = np.nan if v is None else v
    for c in EXTRA:
        v = vals.get(c) if c in features else None
        row[c] = np.nan if v is None else v
    return row


def select(col):
    options = sorted(data[col].astype(str).unique())
    current = vals.get(col, DEFAULTS[col])
    vals[col] = st.selectbox(LABELS[col], options, index=options.index(current) if current in options else 0,
                             format_func=pretty, key=f"w{ss.gen}_{col}")


def number(col):
    low, high = data[col].min(), data[col].max()
    vals[col] = st.number_input(LABELS[col], min_value=0.0, value=vals.get(col), placeholder="Opsional",
                                help=f"Rentang di data: {low:g} sampai {high:g}", key=f"w{ss.gen}_{col}")


# Ambil nilai widget terbaru sebelum menghitung, supaya perkiraan tidak tertinggal satu langkah.
for key in list(ss.keys()):
    prefix = f"w{ss.gen}_"
    if key.startswith(prefix):
        vals[key[len(prefix):]] = ss[key]

row = build_row()
estimate = float(model.predict(pd.DataFrame([row]))[0])
similar = data[(data.jenis_serat == row["jenis_serat"]) & (data.jenis_matriks == row["jenis_matriks"])
               & (data.jenis_toughener == row["jenis_toughener"])]

with st.container(key="card"):
    side, main = st.columns([1, 2.35], gap="small")

    with side:
        with st.container(key="side"):
            st.html(f'<div class="brand"><img src="data:image/svg+xml;base64,{base64.b64encode(LOGO.encode()).decode()}" width="34" height="22" alt=""></div><p class="side-title">Prediksi ketangguhan<br>delaminasi G_Ic</p>')
            for i, (name, _) in enumerate(STEPS):
                icon = ":material/check:" if i < ss.step else (":material/arrow_right:" if i == ss.step else None)
                st.button(f"{i + 1}   {name}", key=f"nav{i}", on_click=go, args=(i,), icon=icon, width="stretch")
            st.html(f'<div class="live"><small>Perkiraan saat ini</small><div>{num(estimate)}<span>J/m²</span></div></div>')

    with main:
        with st.container(key="main"):
            with st.container(key="body"):
                name, cols = STEPS[ss.step]
                if ss.step < LAST:
                    st.html(f'<p class="step-head">Langkah {ss.step + 1} dari {LAST}</p><p class="step-name">{name}</p>')

                if STEPS[ss.step][0] == "Bahan":
                    a, b = st.columns(2)
                    with a:
                        select("jenis_serat")
                        select("arsitektur")
                    with b:
                        select("jenis_matriks")
                        select("jenis_toughener")
                    dose = DOSE_BY_TYPE.get(vals["jenis_toughener"])
                    if dose:
                        number(dose)

                elif STEPS[ss.step][0] == "Proses dan uji":
                    a, b = st.columns(2)
                    with a:
                        select("metode_manufaktur")
                        select("metode_reduksi")
                    with b:
                        select("standar_uji")
                        select("definisi_prop")

                elif ss.step < LAST:
                    a, b = st.columns(2)
                    for i, c in enumerate([c for c in EXTRA if c in features]):
                        with (a if i % 2 == 0 else b):
                            number(c)

                else:
                    row = build_row()
                    journals = similar.doi.nunique()
                    outside = [LABELS[c] for c in EXTRA + DOSE_COLS
                               if isinstance(row[c], float) and not np.isnan(row[c]) and row[c] != 0
                               and not data[c].min() <= row[c] <= data[c].max()]
                    chips = [f'<span class="chip">{len(similar)} data serupa dari {journals} jurnal</span>']
                    if len(similar) < 5 or journals < 2:
                        chips = [f'<span class="chip warn">Data serupa sedikit: {len(similar)} dari {journals} jurnal</span>']
                    if outside:
                        chips.append(f'<span class="chip warn">Di luar rentang data: {", ".join(outside)}</span>')
                    chips.append(f'<span class="chip">Rata-rata meleset {num(S["mae_model"])} J/m²</span>')
                    chips.append(f'<span class="chip">Data latih: {S["n_terverifikasi"]} baris terverifikasi, '
                                 f'{S["n_belum"]} belum</span>')

                    top, info = st.columns([3, 1])
                    with top:
                        st.html(
                            f'<p class="step-head">Perkiraan G_Ic propagation</p>'
                            f'<div class="res-num">{num(estimate)}<span>J/m²</span></div>'
                            f'<div class="res-sub">Rentang ½ sampai 2×: <b>{num(estimate / 2)}</b> sampai '
                            f'<b>{num(estimate * 2)}</b> J/m²</div>'
                            f'<div class="res-sub">Saat diuji, {persen(S["dalam_2x"])} hasil asli jatuh di rentang '
                            f'½ sampai 2× tebakannya.</div>'
                            f'<div class="chips">{"".join(chips)}</div>')
                    with info:
                        with st.popover("Akurasi", icon=":material/info:", width="stretch"):
                            st.markdown(
                                f"Diuji pada jurnal yang tidak ikut dilatih:\n\n"
                                f"- Model meleset rata-rata **{num(S['mae_model'])} J/m²**\n"
                                f"- Tebakan nilai tengah meleset **{num(S['mae_median'])} J/m²**\n"
                                f"- **{persen(S['dalam_2x'])}** tebakan jatuh di rentang ½ sampai 2×\n\n"
                                + "".join(
                                    f"Pada {x['n']} baris ({x['data']}): model {num(x['model_terpilih'])}, "
                                    f"tebakan nilai tengah {num(x['median'])} J/m².\n\n"
                                    for x in S.get("sensitivitas", [])[1:2])
                                + f"Hanya pada {S['n_terverifikasi']} baris terverifikasi: model "
                                f"{num(S['terverifikasi_saja']['model'])}, tebakan nilai tengah "
                                f"{num(S['terverifikasi_saja']['median'])} J/m².\n\n"
                                + "Gunakan sebagai gambaran kasar, bukan pengganti uji.")

                    # Grafik 1: posisi perkiraan di antara semua data jurnal
                    st.html(f'<p class="chart-title">Posisi di antara {len(data)} hasil uji jurnal (J/m², skala log)</p>')
                    pts = data[[TARGET, "test_id", "doi"]].assign(kelompok="lain", baris="")
                    pts.loc[similar.index, "kelompok"] = "serupa"
                    domain = [0.8 * min(data[TARGET].min(), estimate / 2), 1.25 * max(data[TARGET].max(), estimate * 2)]
                    x = alt.X(f"{TARGET}:Q", scale=alt.Scale(type="log", domain=domain, nice=False),
                              axis=alt.Axis(values=LOG_TICKS, format=",.0f", grid=False), title=None)
                    yb = alt.Y("baris:N", axis=None, title=None, scale=alt.Scale(paddingInner=0, paddingOuter=0.08))
                    band = alt.Chart(pd.DataFrame({TARGET: [estimate / 2], "atas": [estimate * 2], "baris": [""]})).mark_rect(
                        color=ACCENT, opacity=0.24, cornerRadius=3).encode(x=x, x2="atas:Q", y=yb)
                    ticks = alt.Chart(pts).mark_tick(thickness=1.6, size=34).encode(
                        x=x, y=yb, color=alt.Color("kelompok:N", scale=alt.Scale(domain=["serupa", "lain"], range=[INK, "#dfe3e6"]),
                                             legend=None),
                        tooltip=[alt.Tooltip("test_id", title="ID"), alt.Tooltip(f"{TARGET}:Q", title="J/m²", format=",.0f"),
                                 alt.Tooltip("doi", title="DOI")])
                    mark = alt.Chart(pd.DataFrame({TARGET: [estimate], "baris": [""]})).mark_tick(
                        color=ACCENT, thickness=4, size=44, opacity=1).encode(
                        x=x, y=yb, tooltip=[alt.Tooltip(f"{TARGET}:Q", title="Perkiraan", format=",.0f")])
                    show((band + ticks + mark).properties(height=48), height=80,
                         desc=f"Perkiraan {num(estimate)} J/m² dibanding {len(data)} hasil uji jurnal")
                    st.caption("Jingga: perkiraan dan rentangnya. Gelap: data serupa. Abu: data lain.")

                    # Grafik 2: data serupa per jurnal
                    if len(similar):
                        st.html(f'<p class="chart-title">Data serupa per jurnal</p>')
                        sim = similar[["source_id", "test_id", "toughener_asli", TARGET, "doi"]].copy()
                        order = sim.groupby("source_id")[TARGET].median().sort_values().index.tolist()
                        lo, hi = 0.8 * min(sim[TARGET].min(), estimate / 2), 1.25 * max(sim[TARGET].max(), estimate * 2)
                        xs = alt.X(f"{TARGET}:Q", scale=alt.Scale(type="log", domain=[lo, hi], nice=False),
                                   axis=alt.Axis(values=LOG_TICKS, format=",.0f"), title="J/m² (skala log)")
                        ys = alt.Y("source_id:N", sort=order, title=None)
                        band2 = alt.Chart(pd.DataFrame({TARGET: [estimate / 2], "atas": [estimate * 2]})).mark_rect(
                            color=ACCENT, opacity=0.1).encode(x=xs, x2="atas:Q", y=alt.value(0), y2=alt.value({"expr": "height"}))
                        rule = alt.Chart(pd.DataFrame({TARGET: [estimate]})).mark_rule(color=ACCENT, strokeWidth=2).encode(x=xs)
                        dots = alt.Chart(sim).mark_circle(size=70, color=INK, opacity=0.85).encode(
                            x=xs, y=ys,
                            tooltip=[alt.Tooltip("test_id", title="ID"), alt.Tooltip("toughener_asli", title="Toughener"),
                                     alt.Tooltip(f"{TARGET}:Q", title="J/m²", format=",.0f"), alt.Tooltip("doi", title="DOI")])
                        h = max(90, 26 * sim.source_id.nunique())
                        show((band2 + rule + dots).properties(height=h),
                             desc=f"{len(sim)} data serupa dari {sim.source_id.nunique()} jurnal dibanding perkiraan")
                    else:
                        st.html('<p class="res-sub">Belum ada data dengan serat, matriks, dan toughener ini.</p>')

            st.write("")
            left, gap, b1, b2 = st.columns([1.6, 1.4, 1, 1.15], vertical_alignment="center")
            with left:
                st.button("Mulai ulang", key="reset", on_click=reset, icon=":material/restart_alt:")
            with (b2 if ss.step == LAST else b1):
                if ss.step > 0:
                    st.button("Kembali", key="back", on_click=go, args=(ss.step - 1,),
                              icon=":material/chevron_left:", width="stretch")
            with b2:
                if ss.step < LAST:
                    st.button("Lihat hasil" if ss.step == LAST - 1 else "Lanjut", key="next", on_click=go, args=(ss.step + 1,),
                              icon=":material/chevron_right:", icon_position="right", width="stretch")

# Tandai langkah yang sudah lewat (teks gelap) dan langkah aktif (latar abu).
st.html("<style>" + "".join(
    f".st-key-nav{i} button {{ color: {INK} !important; }}" for i in range(ss.step)) +
    f".st-key-nav{ss.step} button {{ background: #e3e7ea !important; color: {INK} !important; font-weight: 600; }}"
    "</style>")
