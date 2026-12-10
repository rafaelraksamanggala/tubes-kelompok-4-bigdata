"""Fitur dan pipeline model G_Ic, dipakai bersama oleh notebook dan demo."""
import numpy as np
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET = "gic_prop_jm2"

CAT_FEATURES = [
    "jenis_serat", "jenis_matriks", "jenis_toughener", "arsitektur",
    "metode_manufaktur", "standar_uji", "metode_reduksi", "definisi_prop",
]
# Satu kolom per satuan supaya wt%, g/m2, mikrometer, dan mm tidak tercampur.
DOSE_FEATURES = ["kadar_wt_persen", "berat_areal_gsm", "tebal_film_um", "jarak_jahit_mm"]
EXTRA_FEATURES = [
    "vf_persen", "suhu_curing_c", "waktu_curing_menit",
    "tebal_2h_mm", "lebar_b_mm", "a0_mm",
]
FEATURE_SETS = {
    "inti": CAT_FEATURES + DOSE_FEATURES,
    "inti+tambahan": CAT_FEATURES + DOSE_FEATURES + EXTRA_FEATURES,
}
LABELS = {
    "jenis_serat": "Jenis serat",
    "jenis_matriks": "Jenis matriks",
    "jenis_toughener": "Jenis toughener",
    "arsitektur": "Arsitektur serat",
    "metode_manufaktur": "Metode manufaktur",
    "standar_uji": "Standar uji",
    "metode_reduksi": "Metode reduksi data",
    "definisi_prop": "Cara nilai propagation diambil",
    "kadar_wt_persen": "Kadar toughener (wt%)",
    "berat_areal_gsm": "Berat areal veil (g/m2)",
    "tebal_film_um": "Tebal film/interleaf (mikrometer)",
    "jarak_jahit_mm": "Jarak jahitan (mm)",
    "vf_persen": "Fraksi volume serat, Vf (%)",
    "suhu_curing_c": "Suhu curing (C)",
    "waktu_curing_menit": "Waktu curing (menit)",
    "tebal_2h_mm": "Tebal spesimen 2h (mm)",
    "lebar_b_mm": "Lebar spesimen b (mm)",
    "a0_mm": "Panjang retak awal a0 (mm)",
}


def make_estimator(name):
    # Hyperparameter ditetapkan di awal, tidak disetel terhadap data uji.
    if name == "median":
        return DummyRegressor(strategy="median")
    if name == "ridge":
        return Ridge(alpha=1.0)
    if name == "random_forest":
        return RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, max_features=0.5, random_state=0
        )
    if name == "gradient_boosting":
        return GradientBoostingRegressor(
            n_estimators=200, learning_rate=0.03, max_depth=2,
            min_samples_leaf=5, subsample=0.8, random_state=0,
        )
    raise ValueError(f"model tidak dikenal: {name}")


def make_pipeline(model_name, feature_set, log_target):
    features = FEATURE_SETS[feature_set]
    numeric = [f for f in features if f not in CAT_FEATURES]
    categorical = [f for f in features if f in CAT_FEATURES]
    number_steps = Pipeline([
        ("impute", SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True)),
        ("scale", StandardScaler()),
    ])
    preprocess = ColumnTransformer([
        ("angka", number_steps, numeric),
        ("kategori", OneHotEncoder(handle_unknown="ignore"), categorical),
    ])
    pipe = Pipeline([("pre", preprocess), ("model", make_estimator(model_name))])
    if log_target:
        return TransformedTargetRegressor(regressor=pipe, func=np.log, inverse_func=np.exp)
    return pipe
