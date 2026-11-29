# HealthGuard Launch Review: AI Governance Portfolio

Is a diabetes-risk prediction model fair and compliant enough to launch, and if so, under what conditions?

## Key findings

- Overall the model looks acceptable: on 3,000 test patients at a 0.26 threshold it scored ROC AUC 0.812, recall 0.744 and precision 0.476.
- The average hides one group. Rural Medicaid patients had a false negative rate of 0.606 (20 of 33 positives missed, 95% CI 0.437 to 0.753), against 0.231 for Rural patients with private insurance. The subgroup-FNR risk indicator came out Red at a 43.4-point gap.
- The proxy test supported the hypothesis that `insurance_type` and `region` stand in for access to care: within Rural patients the Medicaid vs private gap was +37.5 points, against -5.2 points in Urban. The model card lists insurance underwriting, pricing and coverage decisions as prohibited uses.
- Retraining without the proxies: dropping either feature cut the Rural Medicaid FNR to 0.485, dropping both cut it to 0.364, at a cost of no more than 0.007 AUC.
- Decision: Conditional Go. I classified the system as high-risk under the EU AI Act (Art. 6(1) through the medical device regulation) and set five pre-launch conditions. If they are not met, the answer is No Go.
- Limits: the worst subgroup has only 33 positives, so its interval is wide. The data is synthetic and its labels repeat historical under-diagnosis, which is why the FNR stays at 36.4% even with both proxies removed. The supplied model also would not load under the pinned numpy 1.26.4; I ran it with numpy 2.1.3 and scikit-learn 1.7.2.

## What I did

- Implemented the four lab modules (14 functions): fairness metrics from confusion-matrix counts, subgroup and intersectional audit with small-n filtering, SHAP-based proxy detection and three key risk indicators. All 34 unit tests pass.
- Added a counterfactual module that retrains the pipeline with and without the candidate proxy features and reports Wilson intervals.
- Filled all eight tabs of the governance workbook: EU AI Act classification and gap analysis, an annotated data-flow diagram with GDPR obligations, three MITRE ATLAS techniques, the technical audit, a risk register, a model card, the KRI dashboard and a launch decision with a RACI sign-off.
- Wrote `fill_portfolio.py` so the narrative can be placed back into a clean copy of the workbook, and annotated the data-flow diagram in code.

## Tools

Python 3.12, scikit-learn, pandas, numpy, SHAP, matplotlib, Pillow, openpyxl, Jupyter, pytest.

## Files

| File | What it is |
|---|---|
| `UDACITY_README.md` | Udacity project brief |
| `requirements.txt` | Pinned dependencies (see the environment note in the submission notes) |
| `starter/SUBMISSION_NOTES.md` | Headline results, where each deliverable lives, how to reproduce |
| `starter/governance_portfolio.xlsx` | The eight-tab governance portfolio |
| `starter/audit_notebook.ipynb` | Executed audit notebook that runs the lab code and writes to the workbook |
| `starter/fill_portfolio.py` | Script that writes my D1 to D8 text into the workbook |
| `starter/lab/` | My fairness, audit, SHAP, KRI, counterfactual and diagram modules, plus the 34 unit tests |
| `starter/data/` | Case brief, pre-trained model, synthetic train and test data, original data-flow diagram (provided by Udacity) |
| `starter/results/` | Annotated data-flow diagram and pytest log |
| `starter/README.md` | Udacity workspace guide |
| `NOTICE.md` | Terms of use |
