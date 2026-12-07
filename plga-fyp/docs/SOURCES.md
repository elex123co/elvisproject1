# Data sources for the PLGA mass-loss model

Each row used for modelling must carry its source in the `source` column. Verify every entry
against the original paper before citing it in the report.

## Usable now
1. Robles-Bykbaev Y, Tarrio-Saavedra J, Quintana-Pita S, Diaz-Prado S, Garcia Saban FJ, Naya S.
   Statistical degradation modelling of poly(D,L-lactide-co-glycolide) copolymers for bioscaffold
   applications. PLoS ONE 13(10): e0204004 (2018). doi:10.1371/journal.pone.0204004. CC BY 4.0.
   S1 Dataset (TXT): mass loss, water mass, Mw, Tg and pH vs time, two replicates, PBS pH 7.4, 37 C.
   Formulations (Purac): PDLG 5002 (50:50, 17 kg/mol), 5004 (50:50, 44), 5010 (50:50, 153),
   7502 (75:25, 17), 7502A (75:25 acid), 02 and 02A (poly-DL-lactide).
   Directly relevant: three 50:50 grades. Already ingested (data/raw and data/curated) with src/ingest_robles.py.
2. Xia M. Model data for Nested Machine Learning for Modelling Degradation and Drug Release of
   Bioresorbable Polymers. Mendeley Data, 2024. doi:10.17632/tcf5vdmfhz.1. CC BY 4.0.
   ANN structure, Matlab code and dataset. Download "All files" and inspect for PLGA mass-loss
   columns before use; the record page does not list variables.

## Context only (not enough numeric data to use as rows)
3. Ciocilteu M-V et al. PLGA - the smart biocompatible polymer: kinetic degradation studies and active
   principle release. Curr Health Sci J 49(3):416-422 (2023). doi:10.12865/CHSJ.49.03.15.
   65:35 discs in PBS 37 C; text gives about 10% mass loss at day 10 and 87.5% at day 25 and no Mw.
4. Vey E et al. Degradation mechanism of PLGA 50:50 solvent-cast films in PBS 37 C (Univ. of Manchester).
   Qualitative two-stage description; values are in figures only.

## Caution
5. Wang S et al. Machine learning assisted prediction of degradation behavior of PLGA. Materials Genome
   Engineering Advances 4(2): e70062 (2026). doi:10.1002/mgea.70062. Describes 484 points from 30 studies
   with no dataset link. The journal page shows a Change History entry saying the article was
   retracted; the retraction text could not be read. Check the publisher page before citing it, and do
   not describe it as your dataset source.

## Gaps to fill by hand (extract from figures with WebPlotDigitizer, record page and figure number)
Any additional mass-loss curves for non-50:50 PLGA, different geometries (films, scaffolds) and
other pH values, each with Mw and end group from the paper.
