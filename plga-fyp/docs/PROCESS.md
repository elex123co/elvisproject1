# Project process: predicting PLGA degradation for bone tissue engineering

## 1. Aim
Build a machine-learning model that predicts percentage mass loss of PLGA over time from its
formulation (lactide:glycolide ratio, molecular weight, end group, time), then test the prediction
experimentally on commercial 50:50 PLGA thin films immersed in PBS at 37 C for about eight weeks.

## 2. How the data was obtained
- The first plan was to use the dataset from Wang et al. (Materials Genome Engineering Advances,
  2026), which reports 484 points from 30 studies. No dataset link or list of source studies is
  published with it, and the journal page carries a change-history note indicating retraction. It
  was therefore not used as a data source and should not be cited as one without checking the
  publisher page.
- A demonstration dataset (329 rows, 40 simulated studies) was generated from a simplified
  hydrolysis model to test the pipeline. It is synthetic, labelled `SYNTHETIC` in every row, and the
  training script refuses to run on it unless explicitly overridden. It is not evidence about real PLGA.
- Real data: the open-access S1 Dataset of Robles-Bykbaev et al., PLoS ONE 13(10): e0204004 (2018),
  CC BY 4.0. It gives mass loss, molecular weight and pH over time for seven PLGA grades (including
  three 50:50 grades at 17, 44 and 153 kg/mol) in PBS pH 7.4 at 37 C. Further sources and their
  limits are listed in `docs/SOURCES.md`.
- `src/ingest_robles.py` converts the file to one table with columns for study, LA %, Mw, end group,
  time (weeks), mass loss (%), pH, temperature and source.

## 3. How the model was built
- Four regression models were compared: polynomial ridge, random forest, gradient boosting and a
  Gaussian process (`src/train.py`).
- Validation is leave-one-study-out (or leave-one-formulation-out when there are too few studies), so
  every score measures prediction on material the model has not seen. Metrics are R-squared, RMSE and MAE.
- Predictions are forced to start at zero and not decrease with time, since mass cannot be regained.
- The best model's cross-validated RMSE is used as the error band around the predicted curve.
- Results (fill in from `outputs/model_output.json` after running):

| Model | R-squared | RMSE (%) | MAE (%) |
|---|---|---|---|
| Ridge (poly deg 2) | | | |
| Random Forest | | | |
| Gradient Boosting | | | |
| Gaussian Process | | | |

## 4. The interface
`ui/index.html` is a single static page (no server) that shows the model comparison, the predicted
curve with its error band for a chosen LA:GA ratio and molecular weight, and a table where the measured
weekly mass loss is entered to get RMSE, MAE and the share of points inside the band. It is deployed on
Netlify from the `ui` folder (`netlify.toml`).

## 5. Experimental validation plan
Commercial 50:50 PLGA (record supplier, grade, Mw, end group and inherent viscosity from the
certificate) is cast into thin films. At least five films per timepoint are immersed in PBS at 37 C and
removed weekly for eight weeks (0 to 8). Each is rinsed, dried to constant mass and weighed. Wet mass
and PBS pH are logged. The measured mean mass loss is compared with the prediction for the same Mw and
end group.

## 6. Limitations
- The real dataset covers few formulations and one condition, so it supports a narrow model; more
  curves from the literature should be digitised from figures with their source recorded.
- Mass-loss definitions and specimen geometry differ between papers.
- One validated formulation cannot show that the model generalises.
- Neat 50:50 PLGA degrades too quickly and is too weak for load-bearing bone, so relevance to bone
  tissue engineering is as a scaffold matrix, often combined with hydroxyapatite or tricalcium phosphate.
