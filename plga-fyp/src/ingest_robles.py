"""Convert the Robles-Bykbaev et al. 2018 S1 Dataset (PLoS ONE 13(10):e0204004, CC BY 4.0)
into the project's canonical table.

  python src/ingest_robles.py data/raw/pone.0204004.s001.txt

Source file: tab separated, decimal comma, NA for missing. Columns: Time (days), MassLoss
(grams of the 0.3 g initial polymer lost), MassWater, Test (replicate), MolecularWeight (initial,
kg/mol), Polymer, Tg, pH, Viscosity, MolarRatio (lactide %), AcidTermination (YES/NO).
mass_loss_pct = MassLoss / 0.3 * 100, with small negative values (water uptake and weighing
noise) clipped to 0. pH is stored but is a measured response, so train.py does not use it as an input.
"""
import sys
import pandas as pd

INITIAL_G = 0.3
path = sys.argv[1] if len(sys.argv) > 1 else "data/raw/pone.0204004.s001.txt"
out = sys.argv[2] if len(sys.argv) > 2 else "data/curated/plga_real_robles2018.csv"
df = pd.read_csv(path, sep="\t", decimal=",", na_values=["NA"])
n0 = len(df)
df = df.dropna(subset=["MassLoss", "Time"]).copy()
res = pd.DataFrame({
    "study_id": "Robles2018",
    "formulation": df["Polymer"],
    "replicate": df["Test"],
    "la_percent": df["MolarRatio"],
    "ga_percent": 100 - df["MolarRatio"],
    "mw_kda": df["MolecularWeight"],
    "end_group_ester": (df["AcidTermination"].str.upper() == "NO").astype(int),
    "time_days": df["Time"],
    "time_weeks": (df["Time"] / 7).round(3),
    "mass_loss_g": df["MassLoss"],
    "mass_loss_pct_raw": (df["MassLoss"] / INITIAL_G * 100).round(2),
    "ph_measured": df["pH"],
    "temp_c": 37.0,
    "medium": "PBS pH 7.4",
    "source": "Robles-Bykbaev et al. 2018 PLoS ONE 13(10) e0204004 S1 Dataset (CC BY 4.0)",
    "source_doi": "10.1371/journal.pone.0204004",
    "data_origin": "LITERATURE",
})
res["mass_loss_pct"] = res["mass_loss_pct_raw"].clip(0, 100)
res["end_group"] = res["end_group_ester"].map({1: "ester-capped", 0: "acid-terminated"})
res = res.sort_values(["formulation", "replicate", "time_days"])
res.to_csv(out, index=False)
print(f"Read {n0} rows, kept {len(res)} with a mass-loss value. Wrote {out}")
print(res.groupby("formulation").size().to_string())
