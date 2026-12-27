# Closing the Cross-Source Reliability Gap in Recycled Aggregate Concrete Strength Prediction: Multi-Model Conformal Audits, Low-Carbon Mix Exclusion, and Few-Shot Anchor Recalibration

**Shiqi Sun and Yi Hu** · Research materials for the *Structures* manuscript

## Study

- We evaluated ExtraTrees, LightGBM, Gaussian process regression and a neural-network ensemble in five repeats of five component-disjoint folds. The 1,736 RAC mixtures represent 115 publications and 99 connected components. A separate 586-row historical cohort supported a bidirectional transfer stress test.
- We compared coverage, interval width and interval score, then checked which publications lost access to predictions. At 80% Joint retention, sources with larger supplementary cementitious material (SCM) fractions had lower retention. This is a composition association. The data contain no direct carbon inventory.
- At 45 MPa, the lower endpoints of pooled two-sided conformalized quantile intervals recovered only 0–9.13% of measured feasible mixtures. We report false-pass rates separately from feasible yield.
- In 59 eligible publications, five empirical Bayes (EB) trial anchors raised feasible yield under one-sided source-balanced residual bounds from 5.56–10.54% to 24.00–31.04% on matched remaining records. The trial comparison holds the scored rows constant within each anchor count.

## Data and attribution

1. Zhang, M., Liu, J., Chen, Y., Wang, Y., Kang, B., & Lu, D. (2026). [Databases for synergistic multi-performance optimization of recycled aggregate concrete using explainable machine learning and NSGA-III](https://doi.org/10.17632/3xvfyycp8d.1). Mendeley Data, version 1.
2. Fan, H., & Zhang, S. (2026). [Design of Mechanical Strength, Creep, and Triaxial Shear of Recycled Aggregate Concrete - Data-Driven Method Database](https://doi.org/10.17632/wc898ff5pj.2). Mendeley Data, version 2.

Both compilations use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain attribution and indicate modifications when reusing the data. The [processed inputs](src/inputs/) retain the 87 compiler-flagged rows, reconcile source identifiers, encode recipe links and supply the historical eligibility and split ledgers. The shared historical inputs are cement, fly ash, slag, water, sand and coarse aggregate. No strength conversion was inferred from model errors. The [input manifest](src/inputs/inputs.csv) identifies the exact files used. Code is covered by the [MIT license](LICENSE).

## Reading the tables

Coverage can be averaged by event or by publication. Service counts retained and covered events against all original events in each publication. Blank conditional rates denote empty denominators. The 2,000 bootstrap resamples use connected components and carry the five repeats together. The suffixes `_low` and `_high` identify 95% limits. A negative paired delta means the adapted value was smaller on identical non-anchor rows.

| Article location | Evidence | Result files |
|---|---|---|
| Table 1 | Study design and graph | [design.csv](results/design.csv) |
| Table 2 | Point RMSE and central intervals | [intervals.csv](results/intervals.csv) |
| Table 3 | Retention, service and break-even costs | [selection.csv](results/selection.csv), [costs.csv](results/costs.csv) |
| Table 4 | Matched trial effects and 45 MPa yield | [anchors_paired_deltas.csv](results/anchors_paired_deltas.csv), [screening_after_anchors.csv](results/screening_after_anchors.csv) |
| S1 | Priority diagnostics for DB36, DB82 and DB109. S1 also flags DB8, DB9, DB52 and DB77 for metadata review. Original row reconciliation remains incomplete for all seven. | [priority.csv](results/priority.csv), [shifts.csv](results/shifts.csv) |
| S2 | Calibration and crossing sensitivity | [intervals.csv](results/intervals.csv), [empty_sets.csv](results/empty_sets.csv), [crossing_sensitivity.csv](results/crossing_sensitivity.csv) |
| S3 | Selection, material composition and source shifts | [selection.csv](results/selection.csv), [materials.csv](results/materials.csv), [replacement.csv](results/replacement.csv), [shifts.csv](results/shifts.csv), [quadrants.csv](results/quadrants.csv), [bias_spearman.csv](results/bias_spearman.csv), [priority.csv](results/priority.csv) |
| S4 | Screening, quantile tails and referral costs | [screening.csv](results/screening.csv), [lgbm_cqr_tail_check.csv](results/lgbm_cqr_tail_check.csv), [costs.csv](results/costs.csv) |
| S5 | Calibration eligibility and transfer | [anchor_scal_diagnostics.csv](results/anchor_scal_diagnostics.csv), [anchor_fixed_diagnostics.csv](results/anchor_fixed_diagnostics.csv), [pool_widths.csv](results/pool_widths.csv), [rebound.csv](results/rebound.csv), [anchors.csv](results/anchors.csv), [anchors_pooled.csv](results/anchors_pooled.csv), [anchors_paired_deltas.csv](results/anchors_paired_deltas.csv), [anchor_sources.csv](results/anchor_sources.csv), [trajectory.csv](results/trajectory.csv), [screening_after_anchors.csv](results/screening_after_anchors.csv) |
| S6 | Environment, convergence and provenance | [training_versions.csv](results/training_versions.csv), [mlp_warnings.csv](results/mlp_warnings.csv), [reuse.csv](results/reuse.csv) |

| Figure | Result tables | Publication files |
|---|---|---|
| Fig. 1 | [intervals.csv](results/intervals.csv) | [600 dpi PNG](figures/fig1_interval_cost.png) · [Vector PDF](figures/fig1_interval_cost.pdf) · [Plot data](figures/fig1_interval_cost.csv) |
| Fig. 2 | [materials.csv](results/materials.csv), [shifts.csv](results/shifts.csv) | [600 dpi PNG](figures/fig2_scm_and_shift.png) · [Vector PDF](figures/fig2_scm_and_shift.pdf) · [Plot data](figures/fig2_scm_and_shift.csv) |
| Fig. 3 | [screening.csv](results/screening.csv) | [600 dpi PNG](figures/fig3_screening.png) · [Vector PDF](figures/fig3_screening.pdf) · [Plot data](figures/fig3_screening.csv) |
| Fig. 4 | [costs.csv](results/costs.csv) | [600 dpi PNG](figures/fig4_cost_frontier.png) · [Vector PDF](figures/fig4_cost_frontier.pdf) · [Plot data](figures/fig4_cost_frontier.csv) |
| Fig. 5 | [anchors_paired_deltas.csv](results/anchors_paired_deltas.csv), [screening_after_anchors.csv](results/screening_after_anchors.csv) | [600 dpi PNG](figures/fig5_local_recalibration.png) · [Vector PDF](figures/fig5_local_recalibration.pdf) · [Plot data](figures/fig5_local_recalibration.csv) |
| Fig. S1 | [selection.csv](results/selection.csv) | [600 dpi PNG](figures/figS1_selection.png) · [Vector PDF](figures/figS1_selection.pdf) · [Plot data](figures/figS1_selection.csv) |

[Claim mapping](audit/claim_to_csv_audit.csv) · [Numerical ledger](audit/verified_truth_ledger.md) · [Manuscript audit report](audit/audit_report.txt) · [SHA-256 manifest](audit/SHA256SUMS)

The ledger and audit report preserve the authoring-time record. Resolve its relative data links in [results](results/). The public audit recomputes the numerical mappings without requiring private manuscript files.

## Reproduction

Use Python 3.12.16 (64-bit Windows reference environment). The complete [recorded environment](results/training_versions.csv) includes pip 25.0.1. Core packages are NumPy 2.5.4, pandas 3.1.0, SciPy 1.18.1, scikit-learn 1.9.1, LightGBM 4.6.0, Matplotlib 3.11.2 and Pillow 13.0.0. Install the exact recorded pins where available. Font substitution for Arial or a different rendering backend can affect appearance.

Run from the repository root in a fresh virtual environment. Generated files stay in the ignored `build/` directory. Use a fresh checkout for a clean retraining run because completed run files are cached.

### Fast checks without model fitting

```sh
python -m pip install -r src/requirements.txt
python -X utf8 src/verify_design.py
python src/audit_manuscript.py
python src/rebuild_figures.py
python src/audit_manuscript.py --figures
```

These checks reconstruct the 556 recipe links and 99 components, verify file hashes and all 772 numerical mappings, and compare six rebuilt figure source tables with their published counterparts. Generated images are in `build/figures/`. Published PNGs and PDFs remain in [figures](figures/).

### Full analysis from the processed ledgers

The release entry point fits the four families directly using the specified final settings. Each of the four shard numbers selects a disjoint subset of the 27 runs. Execute all four before calibration. Training uses inner grouped folds for eligible hyperparameters. Local correction recalibrates on held-out publications. The variable and fixed eligibility comparison uses the same learners and target rows in both arms.

```sh
python src/base.py
python src/train.py 0
python src/train.py 1
python src/train.py 2
python src/train.py 3
python src/intervals.py
python src/evaluate.py
python src/anchors.py 0
python src/anchors.py 1
python src/anchors.py 2
python src/anchors.py 3
python src/local_summary.py
python src/finish.py
python src/audit21.py
python src/pool_ablation.py
python src/extract_truth_ledger.py
python -X utf8 src/report21.py
python src/rebuild_figures.py --computed
python src/tests/check.py
python src/tests/paired.py
python src/audit_manuscript.py --computed --figures
```

The last command compares 24 regenerated tables with [results](results/) using relative and absolute tolerances of 1e-9. Three additional files document protocol counts, environment versions and original reuse checksums. Their contents are provenance records. Exact numerical agreement can depend on the numerical libraries and platform. The archived release can also be inspected through the repository tags.

## Reference inference

The [deployment guide](deployment/README_DEPLOYMENT.md) lists units, CLI options and limitations. Run the following from the repository root in the pinned environment.

```sh
cd deployment
python predict_and_recalibrate.py --model ExtraTrees --mixes example_new_mixes.csv --target 45 --out zero.csv
python predict_and_recalibrate.py --model ExtraTrees --mixes example_new_mixes.csv --anchors example_anchors.csv --target 45 --out local.csv
cd ..
```

[Table 2A](results/table2a_base_metrics.csv) and [Fig. S2](figures/figS2_model_diagnostics.pdf) use held-out events. [Table 5](results/table5_db109_worked_example.csv) and its [summary](results/table5_db109_worked_example.json) use the first repeat only. [Fig. S3](figures/figS3_physical_interpretability.pdf) describes full-data fits, including local departures from monotonicity. [Event data](figures/figS2_model_diagnostics.csv) and [all response curves](figures/figS3_physical_interpretability.csv) accompany the figures. The serialized models are separate from every benchmark. Historical mean corrections do not establish coverage on new projects.

For optional regeneration in a disposable checkout after full analysis, run the commands below. They overwrite reference artifacts and diagnostic files. Save the original checkout for integrity checks.

```sh
python src/compute_base_diagnostics.py
python src/extract_worked_example.py
python src/build_deployment_package.py
python src/physical.py
python src/plot_s3.py
```
