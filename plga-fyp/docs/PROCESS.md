# Project process: predicting PLGA degradation for bone tissue engineering

## 1. Aim
Build a machine-learning model that predicts percentage mass loss of PLGA over time from formulation
(lactide:glycolide ratio, molecular weight, end group, time), then test the prediction experimentally
on commercial 50:50 PLGA thin films in PBS at 37 C for about eight weeks.

## 2. How the data was obtained
- Plan A, the Wang et al. dataset (Materials Genome Engineering Advances, 2026; 484 points, 30 studies):
  no dataset link or list of source studies is published, and the journal page carries a change-history
  note indicating retraction. It was not used and should not be cited as a data source without checking
  the publisher page.
- Pipeline demonstration: a synthetic dataset (329 rows) simulated from a simplified hydrolysis model was
  used only to test the code. It is labelled SYNTHETIC and is not used for any result below.
- Real data used: S1 Dataset of Robles-Bykbaev et al., PLoS ONE 13(10): e0204004 (2018), CC BY 4.0.
  Seven Purac PLGA grades (50:50 at Mw 17, 44 and 153 kg/mol; 75:25 ester and acid-terminated; poly-DL-lactide
  ester and acid-terminated), two replicates each, in PBS pH 7.4 at 37 C, sampled about every 3 days for
  up to 12 weeks. Row counts per grade and replicate match those stated in the paper.
- Preparation (`src/ingest_robles.py`): mass loss in grams converted to percent of the 0.3 g initial mass;
  small negative values (water uptake, weighing noise) set to 0; 10 rows with no mass value dropped, leaving
  211 rows. Measured pH is kept in the table but is not a model input, because it is a result of degradation.

## 3. How the model was built
- Inputs: lactide %, initial Mw, end group (ester or acid), time in weeks. Target: mass loss %.
- Models compared (`src/train.py`): polynomial ridge, random forest, gradient boosting, Gaussian process.
- Two validations. Leave-one-formulation-out predicts a grade the model has never seen (hard, primary).
  Replicate-holdout predicts one replicate from the other of the same grade (easier).
- Predictions are forced to start at zero and not decrease.

| Model | R2 unseen grade | RMSE (%) | MAE (%) | R2 replicate | RMSE replicate (%) |
|---|---|---|---|---|---|
| Ridge (poly deg 2) | -0.21 | 40.3 | 27.5 | 0.90 | 11.4 |
| Random Forest | 0.32 | 30.2 | 20.3 | 0.84 | 14.6 |
| Gradient Boosting (best) | 0.40 | 28.3 | 18.1 | 0.90 | 11.3 |
| Gaussian Process | 0.27 | 31.1 | 22.6 | 0.93 | 9.9 |

Reading: with seven grades the models describe each grade's curve well but extrapolate poorly to unseen
formulations. The experiment is the real test, and the error band shown for a new commercial grade is the
wide unseen-grade band (about plus or minus 28 percentage points).

## 4. The interface
`ui/index.html` is a static page (no server) with the model comparison, the predicted curve with a selectable
error band for a chosen LA:GA ratio and Mw, and a table to enter measured weekly mass loss to get RMSE, MAE and
the share of points inside the band. It is deployed on Netlify from the `ui` folder (`netlify.toml`).

## 5. Experimental validation plan
Commercial 50:50 PLGA (record supplier, grade, Mw, end group and inherent viscosity from the certificate) is cast
into thin films. At least five films per timepoint are immersed in PBS at 37 C and removed weekly for eight weeks.
Each is rinsed, dried to constant mass and weighed; wet mass and PBS pH are logged. Measured mean mass loss is
compared with the prediction for the same Mw and end group.

## 6. Limitations
- One source study, seven grades, one temperature and one pH: the model is narrow. More curves from the
  literature (other geometries, pH and temperatures) should be added, each with its source recorded.
- Specimens in the source were polymer in vials, not thin films; surface-area-to-volume effects are not modelled.
- Mass-loss definitions differ between papers.
- Neat 50:50 PLGA degrades too quickly and is too weak for load-bearing bone, so relevance is as a scaffold
  matrix, often combined with hydroxyapatite or tricalcium phosphate.
