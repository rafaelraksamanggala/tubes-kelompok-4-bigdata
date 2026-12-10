"""Demo satu halaman: isi data laminat, dapatkan perkiraan G_Ic propagation."""
import base64
import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from gic_model import FEATURE_SETS, LABELS, TARGET, make_pipeline

HERE = Path(__file__).parent
INK, MUTED, ACCENT = "#17232f", "#5c6670", "#b4460f"
UNKNOWN = "tidak dilaporkan"
RARE_ROWS = 5
DOSE_BY_TYPE = {
    "nanopengisi": "kadar_wt_persen",
    "veil/nanoserat polimer": "berat_areal_gsm",
    "pengubah matriks (karet/termoplastik)": "kadar_wt_persen",
    "film termoplastik": "tebal_film_um",
    "lapisan resin/adhesif": "tebal_film_um",
    "jahitan": "jarak_jahit_mm",
}
# Skema DCB: dua lengan dibuka gaya P, retak sepanjang a di bidang tengah.
SPECIMEN_SVG = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 120" font-family="sans-serif">
  <path d="M60 30 C 170 40, 230 56, 300 58 L 600 58" fill="none" stroke="{INK}" stroke-width="7"/>
  <path d="M60 90 C 170 80, 230 64, 300 62 L 600 62" fill="none" stroke="{INK}" stroke-width="7"/>
  <path d="M60 28 L 60 4 M 52 14 L 60 4 L 68 14" fill="none" stroke="{ACCENT}" stroke-width="3"/>
  <path d="M60 92 L 60 116 M 52 106 L 60 116 L 68 106" fill="none" stroke="{ACCENT}" stroke-width="3"/>
  <path d="M60 60 L 300 60" stroke="{MUTED}" stroke-width="1" stroke-dasharray="5 4"/>
  <text x="78" y="14" font-size="15" fill="{INK}">P</text>
  <text x="78" y="55" font-size="14" fill="{INK}">a (retak)</text>
  <text x="330" y="40" font-size="15" fill="{INK}">laminat yang masih utuh</text>
</svg>
"""

st.set_page_config(page_title="Perkiraan G_Ic DCB Mode I", layout="wide")
# Streamlit memasang lang="en" dan kontrol setinggi 40px; sasaran sentuh minimal 44px.
st.html("""<style>
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [role="group"],
[data-testid="stNumberInputContainer"] { min-height: 44px; }
[data-testid="stSelectbox"] [role="group"], [data-testid="stSelectbox"] [role="combobox"] { cursor: pointer; }
[data-testid="stNumberInput"] [data-testid="stTooltipHoverTarget"] button { width: 44px; height: 44px; margin: -14px 0; }
[data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"],
[data-testid="stElementToolbar"] { display: none; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: #5c6670; opacity: 1; }
</style>""")
st.html("<script>document.documentElement.lang = 'id'</script>", unsafe_allow_javascript=True)


@st.cache_data
def load():
    data = pd.read_csv(HERE / "data" / "data_bersih.csv")
    summary = json.loads((HERE / "outputs" / "ringkasan.json").read_text(encoding="utf-8"))
    return data, summary


@st.cache_resource
def train(name, feature_set, log_target):
    data, _ = load()
    return make_pipeline(name, feature_set, log_target).fit(data, data[TARGET])


def choose(column, label, default):
    options = sorted(data[column].astype(str).unique())
    index = options.index(default) if default in options else 0
    return st.selectbox(label, options, index=index)


def optional_number(column):
    low, high = data[column].min(), data[column].max()
    value = st.number_input(
        LABELS[column], min_value=0.0, value=None, placeholder=UNKNOWN,
        help=f"Rentang di data: {low:g} sampai {high:g}. Kosongkan bila tidak diketahui.",
    )
    return np.nan if value is None else value


try:
    data, summary = load()
    config = summary["model"]
    with st.spinner("Melatih model dari data bersih..."):
        model = train(config["nama"], config["fitur"], config["log"])
except FileNotFoundError as error:
    st.error(f"File {Path(error.filename).name} belum ada. Jalankan semua sel tubes_gic_dcb.ipynb, lalu muat ulang halaman ini.")
    st.stop()
except (KeyError, ValueError) as error:
    st.error(f"Data bersih tidak cocok dengan model ({error}). Jalankan ulang notebook, lalu muat ulang halaman ini.")
    st.stop()

features = FEATURE_SETS[config["fitur"]]

st.title("Seberapa tangguh laminat ini terhadap delaminasi?", anchor=False)
st.write(
    "Perkiraan **G_Ic propagation** (DCB Mode I interlaminar) dari data "
    f"{summary['n_dipakai']} rekaman, {summary['n_sumber']} sumber. "
    f"Baru {summary['n_terverifikasi']} rekaman terverifikasi, jadi anggap ini **hasil awal**."
)
st.markdown(
    '<img width="640" height="120" style="max-width:100%;height:auto" '
    'alt="Skema spesimen DCB: dua lengan ditarik berlawanan, retak merambat di antara lapisan" '
    f'src="data:image/svg+xml;base64,{base64.b64encode(SPECIMEN_SVG.strip().encode()).decode()}">',
    unsafe_allow_html=True,
)

form, result = st.columns([1.1, 1], gap="large")
row = {}

with form:
    st.subheader("Laminat", anchor=False)
    left, right = st.columns(2)
    with left:
        row["jenis_serat"] = choose("jenis_serat", LABELS["jenis_serat"], "Carbon")
        row["arsitektur"] = choose("arsitektur", LABELS["arsitektur"], "UD")
        row["jenis_toughener"] = choose("jenis_toughener", LABELS["jenis_toughener"], "tidak ada")
    with right:
        row["jenis_matriks"] = choose("jenis_matriks", LABELS["jenis_matriks"], "Epoxy")
        row["metode_manufaktur"] = choose("metode_manufaktur", LABELS["metode_manufaktur"], "Autoclave")
        dose = DOSE_BY_TYPE.get(row["jenis_toughener"])
        for column in ("kadar_wt_persen", "berat_areal_gsm", "tebal_film_um", "jarak_jahit_mm"):
            row[column] = 0.0
        if dose:
            row[dose] = optional_number(dose)

    st.subheader("Cara uji", anchor=False)
    left, right = st.columns(2)
    with left:
        row["standar_uji"] = choose("standar_uji", LABELS["standar_uji"], "ASTM D5528")
        row["definisi_prop"] = choose("definisi_prop", LABELS["definisi_prop"], "rata-rata rentang rambat")
    with right:
        row["metode_reduksi"] = choose("metode_reduksi", LABELS["metode_reduksi"], "MBT")

    extras = [c for c in features if c in ("vf_persen", "suhu_curing_c", "waktu_curing_menit",
                                           "tebal_2h_mm", "lebar_b_mm", "a0_mm")]
    if extras:
        st.subheader("Angka tambahan (boleh kosong)", anchor=False)
        columns = st.columns(2)
        for i, column in enumerate(extras):
            with columns[i % 2]:
                row[column] = optional_number(column)

estimate = float(model.predict(pd.DataFrame([row]))[0])
similar = data[(data.jenis_serat == row["jenis_serat"])
               & (data.jenis_matriks == row["jenis_matriks"])
               & (data.jenis_toughener == row["jenis_toughener"])]

with result:
    st.subheader("Perkiraan", anchor=False)
    st.metric("G_Ic propagation", f"{estimate:,.0f} J/m²".replace(",", "."))
    st.write(
        f"Pada jurnal yang tidak ikut dilatih, model rata-rata meleset **{summary['mae_model']:.0f} J/m²** "
        f"(MAE). Menebak median saja meleset {summary['mae_median']:.0f} J/m². "
        f"Hanya {summary['dalam_2x']:.0%} prediksi uji yang berada dalam rentang 2x nilai jurnal."
    )
    full = summary["sensitivitas"][1]
    st.write(
        f"Angka itu bergantung pada pilihan data. Pada semua {full['n']} baris yang layak, "
        f"model yang sama meleset {full['model_terpilih']:.0f} J/m² dan tebakan median {full['median']:.0f} J/m². "
        "Jangan pakai angka ini untuk keputusan desain."
    )

    journals = similar.doi.nunique()
    if len(similar) == 0:
        st.warning("Kombinasi serat, matriks, dan toughener ini tidak ada di data. Angka di atas hanya tebakan kasar.")
    elif len(similar) < RARE_ROWS or journals < 2:
        st.warning(f"Data untuk kombinasi ini sangat sedikit: {len(similar)} rekaman dari {journals} sumber.")
    else:
        st.info(f"Ada {len(similar)} rekaman dari {journals} sumber dengan serat, matriks, dan toughener yang sama.")

    outside = [LABELS[c] for c, v in row.items()
               if isinstance(v, float) and not np.isnan(v) and v != 0
               and not data[c].min() <= v <= data[c].max()]
    if outside:
        st.warning("Di luar rentang data latih: " + ", ".join(outside) + ".")

    st.write("**Posisi di antara data jurnal** (skala logaritmik)")
    points = data[[TARGET, "test_id", "doi"]].assign(kelompok="semua data")
    points.loc[similar.index, "kelompok"] = "serupa"
    points = pd.concat([points, pd.DataFrame(
        {TARGET: [round(estimate)], "test_id": ["perkiraan"], "doi": ["model"], "kelompok": ["perkiraan"]})])
    domain = [0.8 * min(data[TARGET].min(), estimate), 1.2 * max(data[TARGET].max(), estimate)]
    x = alt.X(f"{TARGET}:Q", scale=alt.Scale(type="log", domain=domain, nice=False), title="G_Ic propagation (J/m²)", axis=alt.Axis(values=[30, 100, 200, 500, 1000, 2000, 3000]))
    tooltip = ["test_id", alt.Tooltip(f"{TARGET}:Q", title="J/m²"), "doi"]
    base = alt.Chart(points)
    ticks = base.transform_filter(alt.datum.kelompok != "perkiraan").mark_tick(thickness=1.5, size=34).encode(
        x=x, tooltip=tooltip,
        color=alt.condition(alt.datum.kelompok == "serupa", alt.value(INK), alt.value("#b6bcc2")),
    )
    marker = base.transform_filter(alt.datum.kelompok == "perkiraan").mark_tick(color=ACCENT, thickness=5, size=62, opacity=1).encode(
        x=x, tooltip=tooltip)
    st.altair_chart((ticks + marker).properties(height=90), width="stretch")
    st.caption("Garis jingga: perkiraan model. Garis gelap: rekaman serupa. Garis abu: rekaman lain.")

    if len(similar):
        st.write("**Rekaman serupa dari jurnal**")
        shown = similar[["test_id", "toughener_asli", TARGET, "terverifikasi", "doi"]].rename(columns={
            "toughener_asli": "toughener", TARGET: "G_Ic (J/m²)", "terverifikasi": "diverifikasi"})
        shown["diverifikasi"] = np.where(shown["diverifikasi"], "ya", "belum")
        st.dataframe(shown, hide_index=True, width="stretch")
