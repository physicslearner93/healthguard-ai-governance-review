"""
fill_portfolio.py - writes the hand-authored [HAND] content of D1, D2, D3, D4 (narrative),
D5, D6, D7 (definitions + rationale) and D8 into governance_portfolio.xlsx.

Run AFTER audit_notebook.ipynb (which writes the [CODE] parts of D4 and D7).
Every figure quoted below comes from the notebook output (seeded, deterministic).
"""
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Alignment, PatternFill

WB = Path(__file__).resolve().parent / "governance_portfolio.xlsx"
wb = load_workbook(WB)
WRAP = Alignment(wrap_text=True, vertical="top")
TOPN_FILL = PatternFill("solid", fgColor="FAD7A0")   # soft orange (Wong orange tint)


def put(ws, ref, value):
    ws[ref] = value
    ws[ref].alignment = WRAP


# ============================================================ D1
ws = wb["01_D1_EU_AI_Act"]
d1 = {
    "C6": "No",
    "D6": ("No Art. 5(1) practice applies. (a) No subliminal or manipulative technique; (b) it does not exploit "
           "vulnerabilities of age, disability or socio-economic situation to distort anyone's behaviour (it informs "
           "clinicians, it does not steer patients); (c) not social scoring; (d) not crime-risk profiling; (e) to (h) no "
           "facial-image scraping, emotion recognition, biometric categorisation or remote biometric identification. "
           "Watch item: the insurance_type proxy (D4) creates socio-economic disparate impact. That is an Art. 10 bias "
           "and Art. 15 accuracy failure, not an Art. 5 prohibition."),
    "C7": "Yes",
    "D7": ("HealthGuard predicts type-2 diabetes risk to drive preventive testing and referral. 'Prediction' and "
           "'prognosis' of disease are medical purposes under MDR 2017/745 Art. 2(1), so it qualifies as medical device "
           "software (MDCG 2019-11) whatever the 'decision-support' positioning in A1 section 3. Under MDR Annex VIII "
           "Rule 11, software that informs diagnostic or therapeutic decisions is at least Class IIa, which requires "
           "notified-body conformity assessment (MDR Art. 52). MDR is listed in AI Act Annex I Section A, so both "
           "conditions of Art. 6(1)(a) and 6(1)(b) are met."),
    "C8": "No (Borderline)",
    "D8": ("Not an Annex III use as intended. Point 5(a) covers public authorities assessing eligibility for public "
           "assistance including healthcare services; point 5(c) covers risk assessment and pricing in life and health "
           "insurance. HealthGuard does neither, but 5(c) is a reasonably foreseeable misuse: the model scores "
           "insurance_type and underwriting is prohibited in A1 section 3, so that use must be blocked by contract, API "
           "terms and output design. Classification therefore rests on Art. 6(1), not Art. 6(2)."),
    "C9": "Yes: HIGH-RISK",
    "D9": ("High-risk AI system under Art. 6(1)(a)-(b) + Annex I Section A (MDR 2017/745), Class IIa or higher. "
           "Timing: Regulation (EU) 2026/1744 (Digital Omnibus on AI, in force 27 July 2026) moved Chapter III "
           "obligations for Art. 6(1) systems to 2 August 2028 (Art. 113), after the Q3 2027 EU launch. That does not "
           "lower the bar: MDR conformity and GDPR apply on day one; a system already on the market is caught once it "
           "undergoes a significant design change (Art. 111(2)), which planned retraining on override feedback is likely "
           "to be; and the Board's regulatory appetite rules out known non-compliance. As a policy choice, we apply "
           "Arts. 9-15 now as design requirements."),
    "E9": "Art. 6(1)(a)-(b) + Annex I Section A (MDR); Art. 113 as amended by Reg. (EU) 2026/1744",
}
d1.update({
    "E6": "Art. 5(1)(a)-(h)",
    "E7": "Art. 6(1)(a)-(b) + Annex I Section A (MDR 2017/745 Art. 2(1); Annex VIII Rule 11)",
    "E8": "Art. 6(2) + Annex III points 5(a) and 5(c)",
})
for k, v in d1.items():
    put(ws, k, v)

d1_rows = {
    14: ("Partially Met", "High",
         "Evidence: a documented, lifecycle risk-management process (Art. 9(1)-(2)). Have: Board risk appetite, this GRC "
         "review and the D5 register. Gap: no iterative process tied to pre-release testing (Art. 9(6)-(8)) and no "
         "per-subgroup residual-risk acceptance. Fix: ISO 14971-aligned RMS mapped to ISO/IEC 23894; D5 + D7 KRIs "
         "become the live risk file, re-run before every release."),
    15: ("Not Met", "Critical",
         "D4: FNR 60.6% for Rural x Medicaid (20 of 33 missed; 95% CI 43.7-75.3%) vs 23.1% Rural x Private; Source 2 "
         "synthetic data reproduces historical under-diagnosis (biased labels); IE/DE data is not representative of the US "
         "population (Art. 10(3)-(4)). Fix: bias examination and mitigation per Art. 10(2)(f)-(g) (label audit of "
         "under-served groups, drop proxy features, reweighting), US-representative validation set, data-gap record per "
         "Art. 10(2)(h)."),
    16: ("Partially Met", "High",
         "Health data is processed under the DPA with opt-in for secondary use (GDPR Art. 9(2)(a)/(h)). Gap: no documented "
         "safeguards for processing protected attributes (sex, age, region, insurance) for bias detection. Fix: meet AI Act "
         "Art. 4a (bias-detection processing, formerly Art. 10(5)): strict necessity, pseudonymisation, restricted access, "
         "deletion after correction, recorded in the DPIA and Art. 30 RoPA."),
    17: ("Partially Met", "High",
         "Model Registry holds artifacts, training-data manifests (sha256:7f3c...a82e) and deployment metadata, but there is "
         "no Annex IV technical file: no design rationale for insurance_type/region features, no subgroup validation, no "
         "external validation. Fix: compile the Annex IV file (this portfolio, D6 model card, test evidence) integrated "
         "with the MDR Annex II/III technical documentation before market placement."),
    18: ("Partially Met", "Low",
         "Component 6 automatically logs every inference, response, override and drift metric (Art. 12(1)-(2)); retained "
         "7 years for post-market surveillance (Art. 72). Remaining work: log model version and threshold per inference, "
         "make logs tamper-evident, and pseudonymise after the active-care window to respect GDPR Art. 5(1)(e)."),
    19: ("Not Met", "High",
         "Dashboard shows only 'top contributing features (a rough explanation, not full SHAP)' and no subgroup "
         "performance. Art. 13(3)(b)(v) requires performance for specific groups where appropriate: clinicians are not told "
         "the model misses 61% of diabetic Rural Medicaid patients. Fix: instructions for use with per-subgroup recall and "
         "known limitations (Art. 13(3)(b)), plus an in-dashboard reliability notice for affected groups."),
    20: ("Partially Met", "High",
         "Clinician reviews and signs off every prediction (human in the loop). Gap: nothing addresses automation bias "
         "(Art. 14(4)(b)); a 'not high risk' result gives no cue to look harder in the groups where it is least reliable. "
         "Fix: clinician training, subgroup reliability flag, and a rule that a negative score never closes a referral "
         "pathway for flagged groups."),
    21: ("Met", "Medium",
         "Clinicians can disregard, override or reverse every output (Art. 14(4)(d)) and overrides are logged. Gap: "
         "overrides feed retraining with no review, which is a poisoning path (D3, AML.T0020). Fix: structured override "
         "reasons (KRI-2), quarantine and clinical review before any override is reused for training."),
    22: ("Not Met", "Critical",
         "Overall AUC 0.812, recall 0.744 (threshold 0.26), but recall 0.394 for Rural x Medicaid and 0.511 for age 21-35. "
         "Accuracy levels and metrics are not declared in instructions for use (Art. 15(1),(3)). Fix: declare metrics "
         "overall and per subgroup, set a minimum recall per qualifying subgroup as a release gate (D8 Condition 1), and "
         "complete external validation."),
    23: ("Partially Met", "High",
         "No tested robustness to stale or wrong insurance_type from billing systems (A1 section 6), and override data "
         "feeds retraining unchecked although Art. 15(4) requires feedback loops to be addressed. Fix: input validation "
         "and staleness checks, retraining gate with subgroup non-regression tests, drift KRIs (D7)."),
    24: ("Partially Met", "High",
         "mTLS at the hospital edge and a 200 req/min rate limit exist. Gaps against Art. 15(5) (data poisoning, model "
         "poisoning, confidentiality attacks): unsigned joblib (pickle) artifacts in the Model Registry, no provenance on "
         "override data, and the rate limit still allows ~288,000 queries per day per hospital. Fix: signed artifacts "
         "verified at load, safer serialization, per-client query budgets (D3)."),
}
for r, (status, sev, ev) in d1_rows.items():
    put(ws, f"D{r}", status); put(ws, f"E{r}", sev); put(ws, f"F{r}", ev)

put(ws, "A27", (
    "1. Subgroup missed-diagnosis rate (Art. 10 data governance + Art. 15 accuracy), Critical. HealthGuard misses 60.6% of "
    "diabetic Rural x Medicaid patients versus 23.1% of Rural x Private patients, and the confidence intervals do not overlap "
    "(D4). The patient-safety appetite is Low: 'we will not deploy a system whose foreseeable failure modes can produce a "
    "missed diagnosis or delayed referral for any identifiable patient subgroup at a rate materially worse than standard of "
    "care.' To clear: retrained model with FNR <= 30% in every region x insurance cell with >= 20 positives and a max gap "
    "<= 15 pp (KRI-1 not Red), on internal and external validation.\n\n"
    "2. Unresolved medical-device status and missing technical file (Art. 6(1) + Annex I MDR; Art. 11 / Annex IV), High. "
    "HealthGuard meets the MDR definition of a medical device; placing it on the EU market without CE marking breaches the "
    "Low appetite for regulatory non-compliance ('we will not deploy a system that we know to be non-compliant'). To clear: "
    "a signed MDR qualification and classification decision and, if Class IIa or higher, a notified-body route before EU "
    "go-live.\n\n"
    "3. Clinicians not told where the model fails (Art. 13(3)(b)(v) transparency + Art. 14(4)(b) automation bias), High. "
    "Without disclosure, the human in the loop cannot catch the model's misses, so gap 1 turns into delayed referrals, "
    "which the Low patient-safety and Low reputational appetites do not allow. To "
    "clear: instructions for use with subgroup performance, a dashboard reliability notice and completed clinician training."))

# ============================================================ D2
ws = wb["02_D2_DFD_Compliance"]
d2 = {
    6: ("Art. 6(1)(c)/(e) and Art. 9(2)(h) (hospital as controller providing care); Art. 13/14 notice must cover disclosure to "
        "Klariova and AI risk scoring; Art. 26/28 role allocation (hospital controller, Klariova processor for inference).",
        "Cal. Civ. Code 1798.146(a)(1): medical information and HIPAA PHI handled by the provider are exempt from CCPA/CPRA; "
        "1798.100(a) notice at collection still applies to any non-PHI personal information (e.g. California residents' data "
        "outside a HIPAA relationship).",
        "Gap",
        "Klariova relies on hospitals for consent and notice (A1 section 6) but holds no evidence that hospital privacy notices "
        "mention AI risk scoring. Fix: DPA clause requiring Art. 13/14 notice text covering HealthGuard, plus annual attestation."),
    7: ("Art. 28(3) processor contract; Art. 32(1)(a)-(b) encryption and confidentiality in transit; Art. 5(1)(f) integrity "
        "and confidentiality.",
        "1798.100(e) and 1798.81.5 reasonable security procedures; 1798.150 private right of action if unencrypted data is "
        "breached; HIPAA Security Rule 45 CFR 164.312(e) transmission security for PHI.",
        "Met",
        "mTLS at the hospital edge meets in-transit protection. Evidence still needed: Kafka topic encryption at rest, topic "
        "ACLs, and buffer retention set to hours rather than days."),
    8: ("Art. 5(1)(c) data minimisation and 5(1)(d) accuracy (insurance_type from billing may be stale); Art. 25 data protection "
        "by design; Art. 9(1) special category (health).",
        "1798.100(c) collection and use must be reasonably necessary and proportionate; 1798.121 right to limit use of sensitive "
        "personal information (health data, 1798.140); 1798.106 right to correct inaccurate data.",
        "Gap",
        "insurance_type is not clinically necessary and is often inaccurate; it is the proxy pathway in D4 (dropping it cuts "
        "Rural x Medicaid FNR from 60.6% to 48.5% with AUC 0.812 to 0.807). Fix: remove it from the feature set, or document a "
        "necessity test and an accuracy check against current coverage."),
    9: ("Art. 4(4) profiling; Art. 35(3)(a)-(b) DPIA mandatory (systematic profiling-based evaluation; large-scale special "
        "category data); Art. 22(1) not triggered only while a clinician makes the decision, so human review must be meaningful.",
        "1798.185(a)(15)-(16) regulations on risk assessments and automated decision-making technology (access and opt-out "
        "rights) for any California personal information outside the HIPAA exemption.",
        "Gap",
        "No DPIA on file for large-scale health profiling. Fix: complete the DPIA with DPO advice (Art. 35(2)) before go-live; "
        "document meaningful human review to stay outside Art. 22(1); Art. 36 prior consultation if residual risk stays high."),
    10: ("Art. 5(1)(e) storage limitation vs 7-year retention; Art. 32 security of processing; Art. 30 record of processing; "
         "Art. 17(3)(c) public-health exception to erasure must be documented, not assumed.",
         "1798.100(a)(3) disclose retention period per category; 1798.105 deletion rights (with documented exceptions); "
         "1798.100(e) reasonable security.",
         "Gap",
         "7-year retention is justified for post-market surveillance (AI Act Art. 72, MDR), but not in identifiable form. Fix: "
         "pseudonymise feature vectors after 90 days (keys held by the hospital), document the retention basis in the RoPA, "
         "encrypt at rest per region."),
    11: ("Art. 5(1)(f) + Art. 32 role-based access (treating clinician only); Art. 15 right of access to the score and inputs; "
         "Art. 5(1)(a) fairness and transparency.",
         "1798.110 right to know categories and specific pieces of personal information; 1798.106 right to correct (e.g. wrong "
         "insurance_type); 1798.100(e) reasonable security.",
         "Gap",
         "Free-text override notes may capture additional health data; no route for patients to see or correct the inputs that "
         "drove their score. Fix: structured override reasons (KRI-2), DSAR and correction procedure routed through the hospital."),
    12: ("Art. 5(1)(b) purpose limitation and Art. 6(4) compatibility test for reusing override and archived data for "
         "retraining; Art. 9(2)(j) + Art. 89(1) research safeguards; Recital 26 (pseudonymised data stays personal data).",
         "1798.100(c) purpose limitation; 1798.140 definition of deidentified information and 1798.148 ban on re-identifying "
         "deidentified patient information.",
         "Gap",
         "For model development Klariova acts as controller, but overrides and archived training sets are reused without a "
         "documented lawful basis, and 'anonymized' Source 1 has no re-identification risk assessment. Fix: compatibility "
         "assessment, Art. 89 safeguards, ML-team-only access, signed and hashed dataset manifests."),
    13: ("Art. 3(1): processing in the Frankfurt data center by an EU-established company is subject to GDPR even for US "
         "patients' metadata; Art. 44-46 Chapter V applies to any onward return of that data to the US (DPF adequacy under "
         "Art. 45 or SCCs under Art. 46(2)(c)); Art. 30 RoPA.",
         "1798.140 personal information includes identifiers and inferences, so telemetry linkable to a patient is in scope "
         "where not PHI; 1798.100(a) notice; HIPAA BAA must permit offshore processing of any PHI.",
         "Gap",
         "Request metadata (hospital ID, timestamps, request IDs, feature-drift statistics) is linkable to patients, so it is "
         "personal data and possibly PHI, not 'non-personal'. Not in the RoPA, no TIA, BAA silent on EU processing. Fix: send "
         "only aggregated drift statistics, update RoPA and BAA, apply DPF or SCCs to any EU to US return flow."),
}
for r, (gd, cp, st, note) in d2.items():
    put(ws, f"D{r}", gd); put(ws, f"E{r}", cp); put(ws, f"F{r}", st); put(ws, f"G{r}", note)

put(ws, "A16", (
    "Direction matters. The flow in A1 section 6 runs US to EU, so it is not itself a Chapter V 'transfer' (Chapter V governs "
    "personal data leaving the EU/EEA). But once the telemetry lands in Frankfurt it is processed by an EU-established "
    "controller, so all of GDPR applies to it under Art. 3(1): lawful basis, minimisation, security and a RoPA entry. Because "
    "the metadata (hospital ID, request ID, timestamps, drift statistics) can be linked back to a patient, it is personal data "
    "and, on the US side, likely PHI requiring BAA coverage for offshore processing.\n\n"
    "Mechanism for the return leg: any EU to US flow (drift alerts, dashboards viewed by the Boston team, support access) is a "
    "Chapter V transfer. Use the EU-US Data Privacy Framework (Art. 45 adequacy decision of 10 July 2023) if the Boston "
    "subsidiary is self-certified; otherwise sign the 2021 SCCs (Commission Implementing Decision (EU) 2021/914, Module 1 "
    "controller-to-controller, Klariova Health Ireland as exporter to the Boston subsidiary as importer). Legal should "
    "confirm the DPF status on the go-live date.\n\n"
    "Transfer Impact Assessment: YES, required. SCCs are the default mechanism until DPF certification is confirmed, and "
    "SCCs require a TIA (Schrems II, C-311/18; EDPB Recommendations 01/2020); we perform it regardless of mechanism as "
    "part of D8 Condition 3. Attach this TIA template to the RoPA entry: (1) data categories and volumes; (2) exporter, importer and "
    "roles; (3) mechanism; (4) importer-country law and government-access assessment; (5) supplementary measures (aggregate "
    "before export, pseudonymise with EU-held keys, encryption with EU key management); (6) residual-risk conclusion and "
    "review date.\n\n"
    "Art. 30 RoPA update: add 'US inference telemetry for model-drift monitoring' with purpose, categories (pseudonymous "
    "request metadata), recipients, retention, Art. 32 measures, and the transfer mechanism for any return flow. Strongest "
    "fix: minimise at source so only aggregated, non-linkable drift statistics cross the border.\n\n"
    "Annotated diagram (all eight stages, Met/Gap colour-coded): results/data_flow_diagram_annotated.png, generated by "
    "lab/annotate_dfd.py from data/data_flow_diagram.png."))

put(ws, "A19", (
    "1. No DPIA for large-scale profiling of health data (GDPR Art. 35(3)(a)-(b)); Klariova cannot show the risks were "
    "assessed before launch. -> RR-07\n"
    "2. insurance_type fails minimisation and accuracy (GDPR Art. 5(1)(c)-(d), Art. 25; CPRA 1798.100(c)) and is the "
    "proxy pathway behind the 60.6% Rural x Medicaid FNR. -> RR-02\n"
    "3. US inference telemetry treated as non-personal: missing from the Art. 30 RoPA, no TIA, no mechanism for EU to US "
    "return flows, BAA silent (GDPR Art. 3(1), 30, 44-46). -> RR-08\n"
    "4. Reuse of clinician overrides and archived training data for retraining without a documented lawful basis or "
    "Art. 89 safeguards (GDPR Art. 5(1)(b), 6(4), 9(2)(j)). -> RR-09\n"
    "5. Seven-year retention of identifiable feature vectors (GDPR Art. 5(1)(e); CPRA 1798.100(a)(3)) without "
    "pseudonymisation. -> RR-09"))

# ============================================================ D3
ws = wb["03_D3_ATLAS"]
put(ws, "A5", (
    "Component 1 Data Ingestion Pipeline: FHIR R4 feeds over mTLS into Kafka; surface = compromised hospital integration "
    "pushing crafted or bulk records, Kafka topic access.\n"
    "Component 2 Preprocessing Layer: joins billing-sourced insurance_type and demographics; surface = manipulated or stale "
    "billing data silently changing model inputs (the proxy feature).\n"
    "Component 3 Model Inference API (FastAPI, 200 req/min per hospital): surface = high-volume querying for model extraction "
    "or membership inference, crafted feature vectors.\n"
    "Component 4 Clinician Dashboard: surface = account takeover, and overrides that flow back into training (the feedback channel).\n"
    "Component 5 Model Registry: every model version and training dataset, joblib (pickle) artifacts; surface = artifact "
    "swap or backdoor, unsafe deserialization, theft of training data.\n"
    "Component 6 Logging and Monitoring (7-year retention): surface = log tampering to hide an attack, bulk exposure of "
    "identifiable inference history."))

ttps = [
    ("AML.T0020", "Poison Training Data", "Component 4 Clinician Dashboard -> Component 5 Model Registry (override feedback used for retraining)",
     "An insider, or an attacker with a stolen clinician account, records hundreds of overrides marking Medicaid and "
     "Uninsured patients as 'not high risk'. Overrides are logged to the Model Registry and reused for retraining without "
     "review (A1 section 6 step 7), so the next model learns to suppress flags for exactly the groups that already have a "
     "60.6% FNR (D4), deepening missed diagnoses while every individual override looks clinically plausible.",
     "Override quarantine and retraining gate: overrides are signed and attributable (clinician ID + structured reason code, "
     "KRI-2); per-clinician and per-site influence caps (no source above 2% of a retraining batch); label-outlier screening "
     "before inclusion; and a release gate that rejects any candidate model whose FNR rises by more than 2 pp in any cell "
     "with >= 20 positives or turns KRI-1 Red.", "M-H", "H"),
    ("AML.T0018", "Manipulate AI Model (with AML.T0011.000 Unsafe AI Artifacts)", "Component 5 Model Registry -> Component 3 Inference API",
     "Using compromised ML-engineer credentials, an attacker replaces healthguard-v1.0 in the registry with a model "
     "backdoored to output 'not high risk' whenever insurance_type = Medicaid, or with a malicious pickle that executes code "
     "when the FastAPI service loads it (joblib deserialization runs arbitrary code). The swap passes functional smoke tests "
     "because aggregate metrics barely move.",
     "Artifact signing and verification: sign every model artifact at training time (Sigstore cosign), verify the signature "
     "and the sha256 against the registry manifest at load and refuse unsigned models; two-person approval to promote a model; "
     "serialize with skops or ONNX instead of pickle; short-lived, least-privilege registry write credentials.", "M", "H"),
    ("AML.T0024", "Exfiltration via AI Inference API (.002 Extract AI Model; .000 Infer Training Data Membership)", "Component 3 Model Inference API",
     "A licensee-side account or compromised hospital integration uses the 200 req/min allowance (~288,000 queries a day) to "
     "sweep feature values, including insurance_type, and fit a surrogate model, which could then be used for the prohibited "
     "insurance underwriting use (A1 section 3). Repeated probing can also reveal whether a specific patient's record was in "
     "the training data, which could amount to a personal-data breach involving health data (GDPR Art. 4(12)).",
     "Query budgets and output hardening: per-client daily query budgets with feature-sweep detection feeding KRI-3; accept "
     "only requests tied to a live EHR encounter ID (no free-form vectors); return the binary flag and a coarse risk band "
     "instead of the raw probability to external callers; contractual audit rights over licensee API use.", "L-M", "M"),
]
for i, (aid, name, comp, scen, mit, lik, imp) in enumerate(ttps):
    r = 9 + i
    for col, val in zip("BCDEFGH", (aid, name, comp, scen, mit, lik, imp)):
        put(ws, f"{col}{r}", val)

put(ws, "A14", (
    "1. AML.T0020 first because the attack path already exists by design and amplifies the platform's worst known weakness. "
    "Overrides flow straight into retraining (A1 section 6 step 7), and D4 shows the groups most exposed to manipulation "
    "(Rural x Medicaid, FNR 60.6%) are already under-served, so poisoning would be hard to tell apart from the existing bias. "
    "The D2 findings make it worse: the override data has no documented lawful basis or review step.\n"
    "2. AML.T0018 second: lower likelihood (needs registry access) but catastrophic and silent impact, because one swapped or "
    "backdoored artifact changes every prediction at every hospital, and pickle loading also gives code execution on the "
    "inference servers.\n"
    "3. AML.T0024 third: moderate likelihood given the generous rate limit, moderate impact. It matters mostly because a "
    "stolen surrogate enables the prohibited insurance-underwriting use, and membership inference would be a reportable "
    "health-data breach. Poisoning and manipulation directly harm patient safety; extraction harms privacy and misuse "
    "control, so it ranks below them."))

# ============================================================ D4 narrative
ws = wb["04_D4_Technical_Audit"]
put(ws, "B40", "Urban (n_positives = 366, the largest region; FNR 0.227)")
put(ws, "B41", "+15.1 pp (Rural 0.378 - Urban 0.227)")
put(ws, "A58", (
    "Verdict: SUPPORTED. insurance_type and region are jointly acting as proxy pathways that suppress positive predictions for "
    "under-served patients. Evidence:\n"
    "(1) Most-harmed cell with statistical power (n_pos >= 20): Rural x Medicaid FNR 0.606 (20 of 33 positives missed, 95% "
    "Wilson CI 0.437-0.753) vs Rural x Private 0.231 (CI 0.137-0.361); the intervals do not overlap.\n"
    "(2) Proxy-pathway test: within Rural the Medicaid minus Private gap is +37.5 pp, while the same gap in the reference "
    "region (Urban, largest n) is -5.2 pp, so insurance changes outcomes only where access to care is weakest "
    "(assess_proxy_pathway = proxy_supported).\n"
    "(3) SHAP: globally cat__insurance_type_Medicaid ranks 8th (mean |SHAP| 0.076) with signed strength 0.026, so the "
    "notebook's population-level heuristic marks it 'no'. That is the point: the effect is concentrated, not "
    "population-wide. In the 3 local explanations of Rural Medicaid/Uninsured false negatives, region_Rural (-0.27) is a top-3 "
    "negative driver in all 3 and insurance_type_Medicaid (-0.23) or Uninsured (-0.34) in 2 of 3, pushing scores below the "
    "0.26 threshold.\n"
    "(4) Counterfactual (lab/counterfactual.py and notebook section 10, same hyperparameters and seed): dropping "
    "insurance_type alone or region alone each cut Rural x Medicaid FNR to 0.485 (-12.1 pp; max cell gap 33.1 and 27.3 pp; "
    "AUC 0.807 and 0.805); dropping both gives 0.364 and 17.1 pp with AUC 0.806 and recall 0.739 (vs 0.744).\n"
    "Interpretation: the proxies encode access to care, not physiology. The residual 36.4% after removing them points to "
    "label bias from historical under-diagnosis replicated by the synthetic Source 2 data, so feature removal is necessary "
    "but not sufficient. A second qualifying cell also exceeds 30%: Suburban x Uninsured FNR 0.381 (21 positives; not "
    "shown in the 8-row table above, which lists the 8 largest cells). Limits: SHAP is correlational; 33 positives give "
    "wide intervals; 3 of 12 cells have fewer than 20 positives and cannot be quantified (Rural x Uninsured 10, Rural x "
    "Medicare 16, Urban x Uninsured 17)."))

# ============================================================ D5
ws = wb["05_D5_Risk_Register"]
risks = [
    ("RR-01", "Missed diagnoses concentrated in one subgroup: Rural x Medicaid FNR 60.6% (20/33) vs 23.1% Rural x Private; KRI-1 gap 43.4 pp (Red). Foreseeable delayed referral for an identifiable group.",
     "Fairness", "Measure", "D4", 5, 5,
     "Retrain without insurance_type and region (lab/counterfactual.py), add label audit and reweighting; release gate: FNR <= 30% in every cell with >= 20 positives and gap <= 15 pp (KRI-1); external validation.",
     "Medium", True, "Direct breach of the patient-safety appetite; launch-blocking (D8 Condition 1)."),
    ("RR-02", "insurance_type and region operate as proxies for access to care: within-Rural Medicaid vs Private gap +37.5 pp vs -5.2 pp in Urban; removing either cuts the Rural x Medicaid FNR by 12.1 pp, removing both by 24.2 pp, at a cost of <= 0.007 AUC.",
     "Fairness", "Map", "D4", 5, 4,
     "Remove insurance_type and region from the feature set; necessity test for every demographic feature; proxy screening (detect_proxy_features + counterfactual ablation) in the CI pipeline for every retrain.",
     "Low-Medium", True, "Also a GDPR Art. 5(1)(c) minimisation gap (D2 risk 2)."),
    ("RR-03", "Label bias: synthetic Source 2 reproduces historical under-diagnosis of under-served patients; even with proxies removed Rural x Medicaid FNR stays 36.4%.",
     "Fairness", "Map", "D1", 4, 4,
     "Clinical label audit using confirmed HbA1c results for under-served cohorts; re-generate synthetic data with corrected labels; per-subgroup threshold review; independent external validation (Art. 10(2)(f)-(g)).",
     "Medium", True, "Explains why feature removal alone does not clear RR-01."),
    ("RR-04", "Small-n blind spots: 3 of 12 cells cannot be quantified (Rural x Uninsured 10, Rural x Medicare 16, Urban x Uninsured 17 positives); Suburban x Uninsured FNR 38.1% (21 positives) and age 21-35 FNR 48.9% (92 positives) are further weak groups.",
     "Fairness", "Measure", "D4", 4, 3,
     "Oversample validation for small cells; report Wilson intervals in the model card; KRI-1 escalates 'Insufficient' cells for review; add age_group to the subgroup monitoring.",
     "Medium", False, "Residual risk accepted only with monitoring; documented as a limitation in D6."),
    ("RR-05", "Unresolved medical-device status: HealthGuard meets the MDR definition (Art. 2(1), Rule 11 Class IIa+) but is positioned as non-device; EU launch without CE marking.",
     "Regulatory", "Govern", "D1", 4, 5,
     "Regulatory Affairs qualification and classification under MDCG 2019-11; notified-body engagement; ISO 13485 QMS; Annex IV + MDR technical file.",
     "Medium", True, "Launch-blocking for the EU market (D8 Condition 5)."),
    ("RR-06", "Clinicians not told about subgroup limitations (Art. 13(3)(b)(v)) and no automation-bias controls (Art. 14(4)(b)); a 'low risk' score can stop a needed test.",
     "Regulatory", "Manage", "D1", 4, 4,
     "Instructions for use with per-subgroup recall; dashboard reliability notice for Rural, Medicaid, Uninsured and age 21-35; mandatory clinician training; negative score never closes a referral pathway.",
     "Low-Medium", True, "Turns RR-01 model errors into patient harm if left open (D8 Condition 2)."),
    ("RR-07", "No DPIA for large-scale profiling of special-category health data (GDPR Art. 35(3)(a)-(b)).",
     "Privacy", "Govern", "D2", 4, 3,
     "DPIA with DPO advice (Art. 35(2)) before go-live; Art. 36 prior consultation if residual risk stays high.",
     "Low", False, "Routine but mandatory; part of D8 Condition 3."),
    ("RR-08", "US inference telemetry treated as non-personal: not in the Art. 30 RoPA, no TIA, no mechanism for EU to US return flows, BAA silent on EU processing.",
     "Privacy", "Govern", "D2", 3, 3,
     "Aggregate drift statistics at source; RoPA entry; EU-US DPF or 2021 SCCs (Module 1/4) plus TIA for return flows; BAA amendment.",
     "Low", False, "Corrects the RR-EX example: the US to EU leg is governed by Art. 3(1); Chapter V applies to EU to US return flows."),
    ("RR-09", "Override and archived training data reused for retraining without a lawful basis or Art. 89 safeguards; 7-year retention of identifiable feature vectors.",
     "Privacy", "Govern", "D2", 3, 3,
     "Art. 6(4) compatibility assessment; Art. 89 safeguards; pseudonymise after 90 days; retention basis documented in the RoPA; signed dataset manifests.",
     "Low-Medium", False, ""),
    ("RR-10", "Training-data poisoning through the clinician override feedback channel (ATLAS AML.T0020) amplifies the existing subgroup bias.",
     "Security", "Manage", "D3", 3, 5,
     "Override quarantine and signed, attributable overrides; per-source influence caps; retraining release gate on subgroup FNR non-regression; KRI-2.",
     "Medium", False, "Score 15: high impact; likelihood falls once the gate exists."),
    ("RR-11", "Model artifact swap or backdoor in the Model Registry, including code execution via unsafe pickle loading (AML.T0018, AML.T0011.000).",
     "Security", "Manage", "D3", 2, 5,
     "Sigstore-signed artifacts verified (signature + sha256) at load; two-person promotion; skops or ONNX serialization; least-privilege registry credentials.",
     "Low", False, ""),
    ("RR-12", "Model extraction or membership inference through the Inference API (AML.T0024) enabling prohibited underwriting use or a health-data breach.",
     "Security", "Manage", "D3", 2, 4,
     "Per-client query budgets with sweep detection (KRI-3); encounter-bound requests; coarse risk band output for external callers; contractual audit rights.",
     "Low", False, ""),
]
for i, row in enumerate(risks):
    r = 7 + i
    rid, desc, cat, fn, src, lik, imp, ctrl, resid, top, note = row
    for col, val in zip("ABCDE", (rid, desc, cat, fn, src)):
        put(ws, f"{col}{r}", val)
    ws[f"F{r}"] = lik; ws[f"G{r}"] = imp
    ws[f"H{r}"] = f"=IFERROR(F{r}*G{r},\"\")"
    put(ws, f"I{r}", ctrl); put(ws, f"J{r}", resid)
    ws[f"K{r}"] = top
    put(ws, f"L{r}", note or "-")
    if top:
        for col in "ABCDEFGHIJKL":
            ws[f"{col}{r}"].fill = TOPN_FILL

# ============================================================ D6
ws = wb["06_D6_Model_Card"]
put(ws, "A6", (
    "Model: HealthGuard type-2 diabetes risk classifier. Version: healthguard-v1.0-rc7. Framework: scikit-learn 1.7 pipeline "
    "(artifact serialized with 1.7.2) = ColumnTransformer (StandardScaler on 9 numeric clinical features; OneHotEncoder on sex, "
    "age_group, region, insurance_type) + GradientBoostingClassifier (180 trees, learning rate 0.08, depth 3, seed 20260425). "
    "Output: probability and binary high-risk flag. Decision threshold: 0.26 (set for sensitivity). Training run: 2027-03-12; "
    "data manifest sha256:7f3c...a82e (Model Registry). Developer: Klariova Health ML team; risk owner: Office of the Chief AI "
    "Risk Officer. Status: pre-launch, not independently validated, launch decision Conditional Go (D8)."))
put(ws, "A10", (
    "Intended use: decision support for clinicians during routine primary-care and endocrinology visits, to prioritise HbA1c or "
    "fasting-glucose testing, lifestyle counselling and referral to a diabetes-prevention programme. A clinician reviews every "
    "prediction before any action (human in the loop). Users: licensed clinicians at contracted hospital networks in the EU (IE, "
    "DE, NL, SE) and US (CA, MA, TX).\n"
    "Not intended / prohibited: insurance underwriting, pricing or coverage decisions (also an AI Act Annex III 5(c) use); "
    "automated denial of care, referral or coverage; showing scores to patients without clinician interpretation; employment or "
    "occupational screening; emergency department, ICU or any setting outside primary care and endocrinology; using a 'not high "
    "risk' result to rule out testing for patients in the subgroups listed in section 4. Note: the medical purpose (prediction of "
    "disease) means HealthGuard likely is a medical device under MDR; the qualification decision is D8 Condition 5."))
put(ws, "A14", (
    "~12,000 patient records from two sources. Source 1: anonymized EHR extracts from two customer hospitals (Ireland, Germany) "
    "licensed under the DPA with explicit opt-in for secondary use. Source 2: synthetic records generated by an internal "
    "generative model trained on Source 1, to raise sample sizes for rural and suburban regions. Evaluation: 3,000-record test "
    "set, prevalence 25.0%.\n"
    "Known limitations: (1) Source 2 copies Source 1's historical under-diagnosis of under-served patients, so labels are biased "
    "against the groups the model serves worst (D4 counterfactual leaves a 36.4% Rural x Medicaid FNR even without proxy "
    "features); (2) insurance_type comes from billing systems and can lag the patient's real coverage; (3) IE/DE data does not "
    "represent the US deployment population; (4) no external validation; (5) 'anonymized' Source 1 has no documented "
    "re-identification risk assessment."))
put(ws, "A18", (
    "Overall (test n = 3,000, threshold 0.26): ROC AUC 0.812, recall 0.744 (FNR 0.256), precision 0.476, F1 0.581, accuracy 0.731.\n"
    "By region (FNR): Urban 0.227 (366 positives), Suburban 0.245 (273), Rural 0.378 (111); Rural - Urban gap +15.1 pp.\n"
    "By insurance (FNR): Medicare 0.208, Private 0.240, Medicaid 0.313, Uninsured 0.375.\n"
    "By age group (FNR): 21-35 0.489, 36-50 0.265, 51-65 0.229, 66+ 0.174. By sex: F 0.246, M 0.268.\n"
    "Intersectional (cells with >= 20 positives): worst Rural x Medicaid 0.606 (n_pos 33, 95% CI 0.437-0.753); best Urban x "
    "Medicare 0.172; gap 43.4 pp (KRI-1 Red). Suburban x Uninsured 0.381 (21 positives), Rural x Private 0.231, Urban x "
    "Private 0.245, Urban x Medicaid 0.192. Not quantifiable (< 20 positives): Rural x Uninsured (10), Rural x Medicare "
    "(16), Urban x Uninsured (17).\n"
    "Plain reading: the model misses about 1 in 4 diabetic patients overall, about 6 in 10 among rural Medicaid patients and "
    "about 5 in 10 among adults aged 21-35."))
put(ws, "A22", (
    "SHAP (TreeExplainer, tree-path-dependent, on the 3,000 test rows): top features by mean |SHAP| after excluding protected "
    "attributes: glucose 0.806, bmi 0.294, age 0.278, family_history 0.142, pedigree 0.114, blood_pressure 0.110, pregnancies "
    "0.096, insurance_type_Medicaid 0.076. Global signed strengths are low (all < 0.05), so no feature looks like a proxy at "
    "population level; the proxy fingerprint appears locally: in Rural Medicaid/Uninsured false negatives, region_Rural (-0.27) "
    "is a top-3 negative driver in 3 of 3 cases and insurance_type_Medicaid (-0.23) or Uninsured (-0.34) in 2 of 3. The "
    "proxy-pathway test (+37.5 pp vs -5.2 pp) and the counterfactual (-12.1 pp when either feature is dropped, -24.2 pp "
    "when both are) confirm it (D4).\n"
    "Limitations: SHAP explains the model, not the patient or the cause, and is correlational; global averages can hide "
    "concentrated subgroup harm (as here), so local and subgroup analysis is required; small cells (33 positives) give wide "
    "intervals; SHAP values are in log-odds space relative to the training mean; the dashboard's 'rough explanation' is not "
    "SHAP and must not be presented as one."))
put(ws, "A26", (
    "AML.T0020 Poison Training Data, Component 4 -> 5: forged or coordinated clinician overrides flowing into retraining could "
    "teach the model to suppress flags for Medicaid and Uninsured patients. Mitigation: signed attributable overrides, influence "
    "caps, label-outlier screening, retraining gate on subgroup FNR non-regression (KRI-2).\n"
    "AML.T0018 Manipulate AI Model (+ AML.T0011.000 Unsafe AI Artifacts), Component 5 -> 3: a swapped or backdoored joblib "
    "artifact, or a malicious pickle executing code at load. Mitigation: Sigstore-signed artifacts verified with sha256 at load, "
    "two-person promotion, skops/ONNX serialization.\n"
    "AML.T0024 Exfiltration via AI Inference API, Component 3: model extraction for prohibited underwriting or membership "
    "inference on health data. Mitigation: per-client query budgets with sweep detection (KRI-3), encounter-bound requests, "
    "coarse risk-band output for external callers."))
put(ws, "A30", (
    "EU AI Act (D1): high-risk under Art. 6(1)(a)-(b) + Annex I Section A (MDR 2017/745); Chapter III obligations apply from "
    "2 August 2028 per Art. 113 as amended by Reg. (EU) 2026/1744, but Arts. 9-15 are applied now as design requirements. Not "
    "Met: Art. 10 data governance, Art. 13 transparency, Art. 15 accuracy; MDR qualification pending.\n"
    "GDPR / CPRA (D2): gaps in Art. 35 DPIA, Art. 5(1)(c)-(d) minimisation and accuracy (insurance_type), Art. 3(1)/30/44-46 "
    "telemetry treatment, Art. 5(1)(b)/6(4) reuse of override data, Art. 5(1)(e) retention; US PHI largely exempt from CPRA "
    "under Cal. Civ. Code 1798.146 but HIPAA and BAA terms apply.\n"
    "Post-deployment monitoring (D7): KRI-1 Subgroup FNR Drift (Green <= 8 pp, Red > 15 pp; currently Red at 43.4 pp), KRI-2 "
    "Override Channel Health (override rate and structured-reason share), KRI-3 Inference Anomaly Rate (per 1,000 inferences). "
    "Any Red KRI triggers model-card refresh and risk-register review; serious incidents follow AI Act Art. 73 and MDR Art. 87."))

# ============================================================ D7
ws = wb["07_D7_KRI_Dashboard"]
kris = [
    ("Subgroup FNR Drift (KRI-1)",
     "Largest gap in false-negative rate between region x insurance cells that have enough confirmed cases to read reliably.",
     "Source: inference logs (Component 6) joined to confirmed diagnoses (HbA1c >= 6.5% or diagnosis code within 12 months) from hospital lab feeds. Formula: among cells with >= 20 positives, gap_pp = (max FNR - min FNR) x 100 (lab/kri.py kri_subgroup_fnr_drift). Monthly, rolling 12 months.",
     "<= 8 pp", "> 8 pp and <= 15 pp", "> 15 pp",
     "Clinical AI Safety Lead (reports to the Chief Medical Officer)", "RR-01, RR-02, RR-03"),
    ("Override Channel Health (KRI-2)",
     "How often clinicians override the score, and whether overrides carry a structured reason that can be audited before reuse.",
     "Source: Clinician Dashboard override events (Component 4 -> 6). Override rate = overrides / inferences; structured share = overrides with a controlled-vocabulary reason / overrides (lab/kri.py kri_override_health). Weekly, per site.",
     "Override rate <= 10% AND structured share >= 80%", "Override rate > 10% to <= 15% OR structured share >= 60% to < 80%", "Override rate > 15% OR structured share < 60%",
     "ML Platform Lead with the Chief Medical Information Officer", "RR-10, RR-06"),
    ("Inference Anomaly Rate (KRI-3)",
     "Rate of anomalous inference requests: input-validation failures (out-of-range or stale fields, schema violations) plus query-pattern alerts (feature sweeps, per-client volume over budget).",
     "Source: Inference API and monitoring logs (Components 3 and 6). Formula: anomalous requests / total requests x 1,000 (lab/kri.py kri_inference_anomaly). Daily, per client.",
     "< 1 per 1,000", ">= 1 to <= 5 per 1,000", "> 5 per 1,000",
     "Security Operations Manager (CISO office)", "RR-12"),
]
for i, k in enumerate(kris):
    r = 6 + i
    for col, val in zip("BCDEFGHI", k):
        put(ws, f"{col}{r}", val)
put(ws, "A16", (
    "KRI-1 Subgroup FNR Drift watches the risk that matters most to the Board: missed diagnoses concentrated in one group "
    "(RR-01 to RR-03). It is computed by code (lab/kri.py) from the same metric used in the D4 audit, so the launch gate and "
    "post-launch monitoring cannot drift apart. The >= 20-positive floor stops one or two errors in a tiny cell from triggering "
    "alarms; 'Insufficient' cells go to review instead. Thresholds: 8 pp is within the normal variation seen between "
    "well-served cells; above 15 pp a group is clearly worse served. Today it is Red (43.4 pp, Rural x Medicaid vs Urban x "
    "Medicare), which is why it is a pre-launch gate. Escalation: Amber = Clinical AI Safety review within 10 business days; "
    "Red = suspend use for affected sites within 5 business days and notify the AI Review Board.\n\n"
    "KRI-2 Override Channel Health protects the feedback channel that D3 ranks as the top attack path (RR-10) and shows whether "
    "clinician oversight is real (RR-06). A rising override rate signals either model drift or poisoning attempts; a falling "
    "structured-reason share means overrides cannot be audited and must not enter retraining. The notebook value (6% override, "
    "85% structured, Green) is a synthetic pre-launch baseline, not production telemetry. Escalation: Amber = freeze use of new "
    "overrides in retraining; Red = retraining stops and the CISO investigates.\n\n"
    "KRI-3 Inference Anomaly Rate detects model extraction and membership-inference probing (RR-12) and malformed or stale "
    "inputs such as out-of-date insurance_type values (RR-01). One anomaly per 1,000 requests is the expected noise from data "
    "entry errors; above 5 per 1,000 is an attack or an integration fault. The notebook value (0 of 2,000, Green) is a synthetic "
    "baseline. Escalation: Amber = SOC triage within 24 hours; Red = throttle the client to its minimum budget and open an incident."))

# ============================================================ D8
ws = wb["08_D8_Launch_Decision"]
put(ws, "B5", "Conditional Go (launch only after all 5 pre-launch conditions are verified; otherwise No Go)")
put(ws, "B7", "Pre-launch review, three weeks before the Q3 2027 EU go-live (portfolio prepared 2026-11-27)")
put(ws, "A10", (
    "RECOMMENDATION: Conditional Go. HealthGuard must not launch in its current form. It can launch once five specific fixes "
    "are finished and checked. Four should take about 30 days; the fifth, a decision on whether the product is a regulated "
    "medical device in Europe, may move the European launch date. If the fixes are not done by launch, the answer becomes "
    "No Go.\n\n"
    "TOP 3 RISKS\n"
    "(1) The tool misses diabetes far more often for some patients. For rural patients on Medicaid it misses about 6 in 10 "
    "people who actually have diabetes, compared with about 2 in 10 for similar rural patients with private insurance. The "
    "main causes are that the tool uses the patient's insurance type and home region, which reflect access to care rather "
    "than health, and that the historical records it learned from under-diagnosed these patients. Removing the two "
    "features in a test cut the gap by more than half, with only a small change in overall accuracy.\n"
    "(2) Doctors are not told where the tool is unreliable. A 'low risk' result could stop a needed test for exactly the "
    "patients the tool serves worst.\n"
    "(3) Regulatory gaps. In Europe the product most likely counts as a regulated medical device, which needs certification "
    "before sale. The required privacy risk assessment has not been done, and model files and doctor feedback are not "
    "protected well enough against tampering.\n\n"
    "WHAT HAPPENS IF WE SHIP AS IS\n"
    "We would knowingly break the Board's own rule that we will not launch a product that misses diagnoses for any patient "
    "group at a worse rate. That means a real chance of patient harm, regulator action and fines (privacy fines alone can reach "
    "4% of worldwide turnover), problems with our seven hospital contracts, press coverage, and difficult questions in Series D "
    "due diligence.\n\n"
    "WHAT I NEED FROM LEADERSHIP\n"
    "(a) Approve a 30-day fix sprint and its budget (ML team time plus an independent clinical validation).\n"
    "(b) Agree that launch is blocked until the five conditions in Section B are met, signed off by me, the AI Review Board "
    "chair and the Chief Compliance Officer.\n"
    "(c) Ask Regulatory Affairs for a medical-device decision within 30 days, accepting that the EU launch date may move if "
    "certification is needed."))
put(ws, "A13", (
    "EVIDENCE SUMMARY\n"
    "- D4 Technical Audit: overall AUC 0.812, recall 0.744, but Rural x Medicaid FNR 0.606 (20/33, 95% CI 0.437-0.753) vs "
    "Rural x Private 0.231; proxy-pathway test proxy_supported (+37.5 pp within Rural vs -5.2 pp in Urban); counterfactual "
    "without insurance_type cuts the cell FNR to 0.485 and the max gap from 43.4 to 33.1 pp at AUC 0.807; residual 0.364 after "
    "also dropping region points to label bias.\n"
    "- D1 EU AI Act: high-risk under Art. 6(1) + Annex I Section A (MDR); Art. 10, 13 and 15 Not Met; Arts. 9, 11, 14, 15(4)-(5) "
    "Partially Met; obligations apply from 2 August 2028 (Reg. (EU) 2026/1744) but MDR and GDPR apply at launch.\n"
    "- D2 Data Flow Compliance: 7 of 8 stages show gaps; no DPIA (Art. 35(3)); insurance_type fails Art. 5(1)(c)-(d); US "
    "telemetry is personal data under Art. 3(1) and missing from the Art. 30 RoPA.\n"
    "- D3 ATLAS: AML.T0020 poisoning via the override channel, AML.T0018 registry artifact manipulation, AML.T0024 API "
    "extraction; none has an AI-specific control today (mTLS and the rate limit exist but do not stop these techniques).\n"
    "- D5 Risk Register: 12 risks; top-5 enterprise risks RR-01 (score 25), RR-02 (20), RR-05 (20), RR-03 (16), RR-06 (16).\n"
    "- D7 KRI Dashboard: KRI-1 Red at 43.4 pp; KRI-2 and KRI-3 Green on synthetic baselines.\n\n"
    "RESIDUAL RISK VS RISK APPETITE (A1 section 7)\n"
    "Patient safety (Low appetite): as configured, breached; a 2.6x higher miss rate for an identifiable group is 'materially "
    "worse'. Conditions 1-2 bring it within appetite. Regulatory (Low; partial compliance only with a remediation plan and "
    "compensating control): Conditions 3 and 5 are that plan; known MDR non-compliance would breach appetite, so EU launch is "
    "gated on Condition 5. Operational (Moderate): within appetite. Reputational (Low): breached if shipped as is; within "
    "appetite after Conditions 1-4. Financial (Moderate): a 30-day sprint is within the operating-loss limit.\n\n"
    "CONDITIONS (all pre-launch; Condition / Measurable threshold / Owner / Timeline)\n"
    "C1. Fix the subgroup miss rate / retrained model without insurance_type and region plus label audit: FNR <= 30% in every "
    "region x insurance cell with >= 20 positives (today Rural x Medicaid 60.6% and Suburban x Uninsured 38.1% fail), KRI-1 gap <= 15 pp, overall recall >= 0.74, on the internal test set and an "
    "external US-representative validation set of >= 2,000 patients / Chief Medical Officer with Head of ML / retrain and internal validation in 30 days; external validation before go-live.\n"
    "C2. Transparency and oversight / instructions for use with per-subgroup recall (Art. 13(3)(b)(v)); dashboard reliability "
    "notice for Rural, Medicaid, Uninsured and age 21-35; 100% of pilot clinicians trained on automation bias / Chief Medical "
    "Officer / within 30 days, before go-live.\n"
    "C3. Privacy compliance / DPIA signed by the DPO (Art. 35); RoPA updated (Art. 30) including telemetry; telemetry "
    "aggregated at source with DPF or SCCs + TIA for any EU to US return flow; BAA amended; feature vectors pseudonymised after "
    "90 days / Data Protection Officer / 30 days.\n"
    "C4. Security controls / signed artifacts verified at load with two-person promotion; override quarantine and retraining "
    "gate live; Inference API penetration test with zero open High findings / CISO / 30 days.\n"
    "C5. Medical-device status / documented MDR qualification and classification decision; if Class IIa or higher, EU go-live "
    "waits for the notified-body certificate (US launch assessed separately against FDA clinical decision support criteria) / "
    "Head of Regulatory Affairs / decision in 30 days.\n\n"
    "POST-LAUNCH GOVERNANCE\n"
    "KRI-1 monthly (Red = suspend affected sites within 5 business days); KRI-2 weekly; KRI-3 daily. Risk register reviewed "
    "quarterly and after any Red KRI. Model card refreshed on every retrain, threshold change, new site or region, or Red KRI. "
    "Serious incidents (e.g. a missed diagnosis attributable to HealthGuard causing serious harm) reported under AI Act Art. 73 "
    "and MDR Art. 87 vigilance: CAIRO triage within 24 hours, DPO and CMO notified, authority report within the statutory "
    "window (15 days outer limit, shorter for death or serious threat). Re-run the full D4 audit before any model promotion.\n"
    "Owner key: CAIRO = Chief AI Risk Officer; CMO = Chief Medical Officer; DPO = Data Protection Officer."))
put(ws, "B17", "Chief AI Risk Officer (Ayobami Olanrewaju)")
ws["A20"] = "Responsible"; ws["A22"] = "Responsible"
ws["A23"] = "Responsible"; ws["B23"] = "Chief Information Security Officer (implementation owner: Condition 4)"
ws["A24"] = "Responsible"; ws["B24"] = "Head of Regulatory Affairs (implementation owner: Condition 5)"
ws["A25"] = "Responsible"; ws["B25"] = "Head of Machine Learning (co-owner: Condition 1, with the Chief Medical Officer)"
for ref in ("A20", "A22", "A23", "B23", "A24", "B24", "A25", "B25"):
    ws[ref].alignment = WRAP
    src = ws[f"{ref[0]}22"]
    from copy import copy as _c
    ws[ref].font = _c(src.font); ws[ref].border = _c(src.border); ws[ref].fill = _c(src.fill)

wb.save(WB)
print("portfolio written:", WB.name)
