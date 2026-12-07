"""Train and compare PLGA mass-loss models with leave-one-study-out CV, then predict a
formulation for experimental validation.

  python src/train.py --data data/curated/plga_real.csv --la 50 --mw 40 --end acid
Synthetic data is refused unless --allow-synthetic is given.
Canonical columns: study_id, la_percent, mw_kda, end_group_ester, time_weeks,
mass_loss_pct, data_origin  (optional: sa_to_v_mm_inv, ph, temp_c, geometry_code).
"""
import argparse, json, warnings
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
warnings.filterwarnings("ignore")

CAND = ["la_percent", "mw_kda", "end_group_ester", "geometry_code", "sa_to_v_mm_inv",
        "temp_c", "time_weeks"]  # pH excluded: it is a measured response, not an input


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--la", type=float, default=50); ap.add_argument("--mw", type=float, default=40)
    ap.add_argument("--end", choices=["acid", "ester"], default="acid")
    ap.add_argument("--allow-synthetic", action="store_true")
    ap.add_argument("--outdir", default="outputs")
    a = ap.parse_args()
    df = pd.read_csv(a.data)
    origin = "SYNTHETIC" if (df.get("data_origin", "").astype(str).str.contains("SYNTH").any()) else "LITERATURE"
    if origin == "SYNTHETIC" and not a.allow_synthetic:
        raise SystemExit("Refusing to train on SYNTHETIC data. Use real data or --allow-synthetic.")
    feats = [c for c in CAND if c in df and df[c].nunique() > 1]
    const = {c: float(df[c].median()) for c in CAND if c in df and df[c].nunique() <= 1}
    print("Features used:", feats, "| held constant:", const)
    X, y, g = df[feats].values, df["mass_loss_pct"].values, df["study_id"].astype(str).values
    ng = len(set(g))
    if ng < 3:
        print(f"NOTE: only {ng} study id(s); primary validation is leave-one-formulation-out.")
        g = (df["formulation"] if "formulation" in df else df["study_id"]).astype(str).values
        ng = len(set(g))
    nf = len(feats)
    models = {
        "Ridge (poly deg 2)": make_pipeline(StandardScaler(), PolynomialFeatures(2), Ridge(alpha=1.0)),
        "Random Forest": RandomForestRegressor(300, min_samples_leaf=2, random_state=0),
        "Gradient Boosting": GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0),
        "Gaussian Process": make_pipeline(StandardScaler(), GaussianProcessRegressor(
            ConstantKernel(100.0) * RBF(np.ones(nf) * 3) + WhiteKernel(5.0), normalize_y=True, random_state=0)),
    }
    res = {}
    for n, m in models.items():
        p = np.zeros_like(y, dtype=float)
        for tr, te in GroupKFold(n_splits=ng).split(X, y, g):
            m.fit(X[tr], y[tr]); p[te] = m.predict(X[te])
        p = np.clip(p, 0, 100)
        res[n] = dict(r2=float(r2_score(y, p)), rmse=float(np.sqrt(mean_squared_error(y, p))), mae=float(mean_absolute_error(y, p)))
        if "replicate" in df:
            gr = (df["formulation"].astype(str) + "_" + df["replicate"].astype(str)).values
            pr = np.zeros_like(y, dtype=float)
            for tr, te in GroupKFold(n_splits=len(set(gr))).split(X, y, gr):
                m.fit(X[tr], y[tr]); pr[te] = m.predict(X[te])
            pr = np.clip(pr, 0, 100)
            res[n].update(r2_rep=float(r2_score(y, pr)), rmse_rep=float(np.sqrt(mean_squared_error(y, pr))))
        print(f"{n:22s} R2={res[n]['r2']:.3f} RMSE={res[n]['rmse']:.2f} MAE={res[n]['mae']:.2f}" + (f" | replicate-holdout R2={res[n]['r2_rep']:.3f} RMSE={res[n]['rmse_rep']:.2f}" if 'r2_rep' in res[n] else ""))
    best = max(res, key=lambda k: res[k]["r2"]); print("Best:", best)
    bm = models[best].fit(X, y)
    weeks = [w / 2 for w in range(0, 25)]  # 0 to 12 weeks in half-week steps
    las = list(range(50, 101, 5))
    mws = [10, 15, 17, 20, 25, 30, 35, 40, 44, 50, 60, 70, 80, 100, 120, 153, 160]
    grid = {}
    for la in las:
        for mw in mws:
            for e in (0, 1):  # end_group_ester: 0 acid-terminated, 1 ester-capped
                rows = []
                for w in weeks:
                    d = dict(const); d.update(la_percent=la, mw_kda=mw, end_group_ester=e, time_weeks=w)
                    for c in feats:
                        d.setdefault(c, float(df[c].median()))
                    rows.append([d[c] for c in feats])
                p = np.clip(bm.predict(np.array(rows)), 0, 100); p[0] = 0; p = np.maximum.accumulate(p)
                grid[f"{la}_{mw}_{e}"] = [round(float(v), 1) for v in p]
    observed = []
    if "formulation" in df:
        for f, gdf in df.groupby("formulation"):
            r0 = gdf.iloc[0]
            observed.append(dict(f=f, la=int(r0.la_percent), mw=float(r0.mw_kda), e=int(r0.end_group_ester),
                                 pts=[[round(float(a), 2), round(float(b), 1), int(c)] for a, b, c in
                                      zip(gdf.time_weeks, gdf.mass_loss_pct, gdf.replicate)]))
    out = dict(results={k: {x: round(v, 4) for x, v in r.items()} for k, r in res.items()}, best=best, grid=grid,
               weeks=weeks, las=las, mws=mws, observed=observed, n_rows=int(len(df)), n_studies=int(len(set(df.study_id))),
               band=round(res[best]["rmse"], 2), band_rep=round(res[best].get("rmse_rep", res[best]["rmse"]), 2),
               origin=origin, fixed="Temperature 37 C, PBS pH 7.4")
    json.dump(out, open(f"{a.outdir}/model_output.json", "w"))
    key = f"{int(a.la)}_{int(a.mw)}_{int(a.end == 'ester')}"
    if key in grid:
        pd.DataFrame({"week": weeks, "predicted_mass_loss_pct": grid[key]}).to_csv(f"{a.outdir}/prediction_for_validation.csv", index=False)
    print("Wrote", a.outdir, "| origin:", origin)


if __name__ == "__main__":
    main()
