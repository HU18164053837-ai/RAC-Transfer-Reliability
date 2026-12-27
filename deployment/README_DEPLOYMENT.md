# RAC strength reference models

Use Python 3.12.16 with the recorded dependencies. Run from deployment/. Load joblib files only from a trusted source. Check the supplied SHA-256 manifest before use.

```sh
python -m pip install -r requirements.txt
python predict_and_recalibrate.py --model ExtraTrees --mixes example_new_mixes.csv --target 45 --out zero.csv
python predict_and_recalibrate.py --model ExtraTrees --mixes example_new_mixes.csv --anchors example_anchors.csv --target 45 --out local.csv
```

Choose ExtraTrees, LightGBM, GPR or MLP. Each row is one mixture. Use density (kg/m³), crushing and absorption (%), cement, fly_ash, slag, water, sand, coarse and sp (kg/m³), and rar (RCA replacement, 0–100%). Supply 1, 2, 3 or 5 separate representative trials from the same local source with an additional target column (measured strength in MPa). Keep trial rows out of the candidate CSV. The examples are DB109 training rows for interface checks only. They cannot reproduce the held-out comparison in Table 5.

All reference predictors use the 1,736 main records, seed 2026121628 and the original grouped selection over 99 components. GPR has a single specification. Its redundant Cholesky factor is reconstructed on load. The neural ensemble averages ten seeds. The saved LightGBM regressors include both quantiles. These are not the 25 validation models. No manuscript benchmark uses their fitted predictions.

calibration_params.json stores all 25 calibration records per model and arithmetic means for each endpoint correction and variance component. At k = 0 all calibration sources contribute. Positive k uses the fixed eligible pool and farthest-point trials. The CLI multiplies the mean measured minus predicted trial residual by k tau²/(k tau² + sigma²) using the mean priors, then applies the matching mean corrections. It reports zero-shot and optional EB points, central 90% residual and CQR intervals (pooled and source-balanced), crossed CQR sets flagged empty, and the source-balanced one-sided residual lower bound. Pass means lower bound at least target. Scores and bounds are in MPa. Row numbers start at one. These are illustrative transferred corrections without a prospective coverage guarantee. Confirm candidates by testing before use.

Underlying records from Mendeley Data 10.17632/3xvfyycp8d.1 (Zhang et al.) and historical training workflow inputs from 10.17632/wc898ff5pj.2 (Fan and Zhang), CC BY 4.0. See the repository README for provenance.
