# PLGA degradation predictor (final year project)

    pip install -r requirements.txt
    python src/ingest_robles.py data/raw/pone.0204004.s001.txt
    python src/train.py --data data/curated/plga_real_robles2018.csv --la 50 --mw 44 --end ester
    python src/build_ui.py data/curated/plga_real_robles2018.csv

Set --mw and --end from the commercial supplier's certificate. Open ui/index.html to view the UI.
See docs/PROCESS.md for the method and results and docs/SOURCES.md for sources and caveats.
