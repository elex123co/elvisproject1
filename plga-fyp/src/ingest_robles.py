"""Convert Robles-Bykbaev et al. 2018 (PLoS ONE 13(10):e0204004, CC BY 4.0) S1 Dataset
into the project's canonical schema.

Download S1 Dataset (pone.0204004.s001.txt) from the article page:
  https://doi.org/10.1371/journal.pone.0204004   (Supporting information, S1 Dataset)
and place it in data/raw/ . Run:
  python src/ingest_robles.py data/raw/pone.0204004.s001.txt
The script prints the detected columns first. If a guess is wrong, override with
--time-col / --mass-col / --formulation-col, and use --mass-is-remaining when the
mass column is remaining polymer mass (initial 0.3 g) rather than percent loss.
"""
import argparse, re, sys
import pandas as pd

# Table 1 of the paper (supplier Purac/Corbion; Mw in kg/mol, indicative, vs polystyrene)
FORM = {
    "5002": dict(la=50, mw=17, ester=1), "5004": dict(la=50, mw=44, ester=1),
    "5010": dict(la=50, mw=153, ester=1), "7502": dict(la=75, mw=17, ester=1),
    "7502A": dict(la=75, mw=17, ester=0), "02": dict(la=100, mw=17, ester=1),
    "02A": dict(la=100, mw=17, ester=0),
}
# NOTE: end-group assignment (ester vs acid) follows the "A" = acid-terminated naming in
# Table 1; the uncapped 50:50 grades are verified against the paper before reporting.


def guess(cols, keys):
    for c in cols:
        if any(k in c.lower() for k in keys):
            return c
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--time-col"); ap.add_argument("--mass-col")
    ap.add_argument("--formulation-col"); ap.add_argument("--mass-is-remaining", action="store_true")
    ap.add_argument("--initial-mass", type=float, default=0.3)
    ap.add_argument("--time-unit", choices=["days", "weeks"], default="days")
    ap.add_argument("--out", default="data/curated/plga_real_robles2018.csv")
    a = ap.parse_args()
    df = pd.read_csv(a.path, sep=None, engine="python")
    print("Columns:", list(df.columns)); print(df.head(8).to_string())
    tcol = a.time_col or guess(df.columns, ["time", "day"])
    mcol = a.mass_col or guess(df.columns, ["mass", "loss"])
    fcol = a.formulation_col or guess(df.columns, ["form", "polymer", "type", "name", "tag"])
    print(f"Using time={tcol} mass={mcol} formulation={fcol}")
    if not (tcol and mcol and fcol):
        sys.exit("Could not detect columns; pass --time-col --mass-col --formulation-col")
    out = []
    for i, r in df.iterrows():
        key = re.sub(r"(?i)pdlg|pdl|[^0-9A-Za-z]", "", str(r[fcol])).upper()
        if key not in FORM:
            continue
        f = FORM[key]; m = float(r[mcol])
        loss = (a.initial_mass - m) / a.initial_mass * 100 if a.mass_is_remaining else m
        t = float(r[tcol]) / (7 if a.time_unit == "days" else 1)
        out.append(dict(study_id="Robles2018", formulation=f"PDLG{key}", la_percent=f["la"],
                        ga_percent=100 - f["la"], mw_kda=f["mw"], end_group_ester=f["ester"],
                        time_weeks=round(t, 3), mass_loss_pct=round(loss, 3),
                        ph=7.4, temp_c=37.0, medium="PBS", geometry="powder/pellet in vial",
                        source="Robles-Bykbaev et al. 2018 PLoS ONE e0204004 (S1 Dataset, CC BY 4.0)",
                        data_origin="LITERATURE"))
    res = pd.DataFrame(out)
    print("Rows kept:", len(res), "unmatched formulation rows:", len(df) - len(res))
    res.to_csv(a.out, index=False); print("Wrote", a.out)


if __name__ == "__main__":
    main()
