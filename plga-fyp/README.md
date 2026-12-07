# PLGA degradation predictor (final year project)

    pip install -r requirements.txt
    # 1) put the real S1 dataset in data/raw/ then:
    python src/ingest_robles.py data/raw/pone.0204004.s001.txt
    # 2) train, compare, predict commercial 50:50 PLGA (set Mw from the supplier certificate):
    python src/train.py --data data/curated/plga_real_robles2018.csv --la 50 --mw 44 --end ester
    # 3) rebuild the UI:
    python src/build_ui.py data/curated/plga_real_robles2018.csv

data/synthetic/ is a simulated demo only. train.py refuses it unless --allow-synthetic is set.
See docs/SOURCES.md for sources and caveats.
