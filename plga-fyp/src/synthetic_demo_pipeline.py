"""PLGA degradation: synthetic data generation, model comparison, prediction export.

IMPORTANT: the dataset produced here is SYNTHETIC. It is simulated from a
simplified hydrolysis kinetic model plus study-level bias and noise. It is a
stand-in so the pipeline can be built and tested. Replace data/plga_synthetic.csv
with real curated literature data (e.g. Wang et al. 2026 dataset) before drawing
any scientific conclusion.
"""
import json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

rng = np.random.default_rng(42)
FEATURES = ["la_percent", "mw_kda", "end_group_ester", "geometry_code",
            "sa_to_v_mm_inv", "ph", "temp_c", "time_weeks"]
GEOM = {"film": (0, (8, 25)), "disc": (1, (3, 8)), "scaffold": (2, (1, 4)),
        "rod": (3, (1.5, 4))}


def true_mass_loss(la, mw0, ester, sav, ph, temp, t, study_bias):
    k = 0.30 * np.exp(-0.028 * (la - 50))
    k *= 0.6 if ester else 1.0
    k *= 1 + 0.6 * np.exp(-sav / 3.0)            # autocatalysis in thick bodies
    k *= np.exp(0.07 * (temp - 37)) * (1 + 0.25 * (7.4 - ph))
    k *= study_bias
    mw = mw0 * np.exp(-k * t)
    mw00 = mw0
    mc, s = 3.0, 1.2
    f = lambda m: 1 / (1 + np.exp((m - mc) / s))
    return np.clip(100 * (f(mw) - f(mw00)), 0, 100)


def generate(n_studies=40):
    rows = []
    for sid in range(1, n_studies + 1):
        la = rng.choice([50, 50, 50, 65, 75, 75, 85, 100])
        mw0 = float(np.round(rng.uniform(10, 120), 1))
        ester = int(rng.random() < 0.3)
        gname = rng.choice(list(GEOM), p=[.45, .2, .25, .1])
        gcode, (lo, hi) = GEOM[gname]
        sav = float(np.round(rng.uniform(lo, hi), 2))
        ph = float(rng.choice([7.4, 7.4, 7.4, 7.0, 6.0]))
        temp = float(rng.choice([37, 37, 37, 37, 45]))
        bias = float(np.exp(rng.normal(0, 0.15)))
        k_est = 0.30 * np.exp(-0.028 * (la - 50)) * (0.6 if ester else 1)
        tmax = float(np.clip(5 / k_est, 6, 40))
        npts = int(rng.integers(6, 11))
        times = np.sort(np.round(rng.uniform(0, tmax, npts), 1))
        times[0] = 0.0
        for t in times:
            ml = true_mass_loss(la, mw0, ester, sav, ph, temp, t, bias)
            ml = float(np.clip(ml + rng.normal(0, 2.5), 0, 100)) if t > 0 else 0.0
            rows.append(dict(study_id=f"S{sid:02d}", la_percent=la,
                             ga_percent=100 - la, mw_kda=mw0,
                             end_group_ester=ester, geometry=gname,
                             geometry_code=gcode, sa_to_v_mm_inv=sav, ph=ph,
                             temp_c=temp, time_weeks=float(t),
                             mass_loss_pct=round(ml, 2), data_origin="SYNTHETIC"))
    return pd.DataFrame(rows)


df = generate()
df.to_csv("/home/claude/plga/plga_synthetic_dataset.csv", index=False)

X, y, g = df[FEATURES].values, df["mass_loss_pct"].values, df["study_id"].values
gp_kernel = ConstantKernel(100.0) * RBF(length_scale=np.ones(len(FEATURES)) * 5) + WhiteKernel(5.0)
models = {
    "Ridge (poly deg 2)": make_pipeline(StandardScaler(), PolynomialFeatures(2), Ridge(alpha=1.0)),
    "Random Forest": RandomForestRegressor(300, min_samples_leaf=2, random_state=0),
    "Gradient Boosting": GradientBoostingRegressor(n_estimators=300, max_depth=3,
                                                   learning_rate=0.05, subsample=0.8, random_state=0),
    "Gaussian Process": make_pipeline(StandardScaler(),
                                      GaussianProcessRegressor(ConstantKernel(100.0) * RBF(np.ones(len(FEATURES)) * 3) + WhiteKernel(5.0),
                                                               normalize_y=True, n_restarts_optimizer=1, random_state=0)),
}
gkf = GroupKFold(n_splits=len(np.unique(g)))  # leave-one-study-out
results = {}
for name, m in models.items():
    pred = np.zeros_like(y)
    for tr, te in gkf.split(X, y, g):
        m.fit(X[tr], y[tr])
        pred[te] = m.predict(X[te])
    pred = np.clip(pred, 0, 100)
    results[name] = dict(r2=r2_score(y, pred),
                         rmse=float(np.sqrt(mean_squared_error(y, pred))),
                         mae=mean_absolute_error(y, pred))
    print(f"{name:22s} R2={results[name]['r2']:.3f} RMSE={results[name]['rmse']:.2f} MAE={results[name]['mae']:.2f}")

best = max(results, key=lambda k: results[k]["r2"])
print("Best (leave-one-study-out):", best)
bm = models[best]
bm.fit(X, y)

# Prediction grid for the UI: film, SA/V 20, acid end, pH 7.4, 37C
weeks = list(range(0, 13))
grid = {}
for la in [50, 65, 75, 85]:
    for mw in [20, 40, 60, 100]:
        Xg = np.array([[la, mw, 0, 0, 20.0, 7.4, 37.0, w] for w in weeks])
        p = np.clip(bm.predict(Xg), 0, 100); p[0] = 0.0
        p = np.maximum.accumulate(p)  # mass loss cannot decrease
        grid[f"{la}_{mw}"] = [round(float(v), 2) for v in p]

# Feature importance from RF (for the report)
rf = models["Random Forest"].fit(X, y)
imp = dict(zip(FEATURES, [round(float(v), 4) for v in rf.feature_importances_]))

out = dict(results={k: {a: round(b, 4) for a, b in v.items()} for k, v in results.items()},
           best=best, grid=grid, weeks=weeks, importance=imp,
           n_rows=int(len(df)), n_studies=int(df.study_id.nunique()),
           band=round(results[best]["rmse"], 2))
json.dump(out, open("/home/claude/plga/model_output.json", "w"), indent=1)
print(json.dumps(out["importance"]))
print("50:50 Mw40 prediction:", grid["50_40"])
print(df.shape)
