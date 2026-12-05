# Credit Lens — Project 9 Presentation Deck

**Suggested length:** 8–10 minutes
**Format:** Slide outline with speaker notes. The notes are a presenter script, not
claims that a live user study or production deployment has taken place.

---

## Slide 1 — Credit Lens: Two Questions, One Reviewable Workflow

- Educational loan-assessment application using historical US Lending Club data
- Estimates historical application approval and repayment risk separately
- Adds scenario comparison, repayment planning, and saved assessment history
- Not a lender decision, eligibility check, or financial advice

**Speaker notes:** Introduce Credit Lens as an educational prototype. Explain that
the application makes two different estimates rather than presenting one score as
a complete measure of creditworthiness. Its historical US data is not evidence
of current eligibility or suitability for another country.

## Slide 2 — Problem Statement and Objectives

- A single “approved/not approved” output hides the difference between acceptance
  and repayment outcomes
- Applicants need a way to explore hypothetical profiles and understand repayment
  costs
- Objective: connect historical model outputs to a usable, reviewable workflow
- Preserve submitted inputs, validated inputs, model results, and edit history

**Speaker notes:** Frame this as a transparency and exploration problem, not an
automated lending solution. The project aims to show distinct historical signals
and practical planning tools while retaining the context behind saved results.

## Slide 3 — System Architecture

- **Frontend:** responsive browser UI in `frontend/`
- **API:** FastAPI validates profiles, exposes schema/metrics, predicts, and manages
  saved assessments
- **Models:** bundled `models/model.pkl`; inference and policy in `app/`
- **Persistence:** MySQL/InnoDB for local app records; SQLite supported for
  isolated backend tests
- **Static mode:** bundled browser model with browser `localStorage` persistence

**Speaker notes:** Walk left to right: the UI obtains the input contract, submits a
profile, and displays results. The API validates values and calls inference. Saved
records go through the storage layer; a static Pages deployment can instead run
the exported browser model and browser-record runtime. The browser static mode
uses `localStorage`, not SQLite.

## Slide 4 — Two-Stage ML Pipeline: Approval vs. Repayment Risk

- **Stage 1 — historical approval:** `DecisionTreeClassifier`; predicts whether
  an application was historically accepted
- **Stage 2 — repayment risk:** `RandomForestClassifier`; predicts default risk
  for accepted loans with resolved outcomes
- Each stage has its own features, preprocessing, threshold, and target
- `app/ml/inference.py` calculates probabilities; `app/ml/decision_policy.py` requires
  approval before the final repayment decision can be “Yes”
- Probabilities remain available separately from the policy-adjusted decisions

**Speaker notes:** Emphasize that the second estimator is a Random Forest, not a
second Decision Tree. Repayment labels exist only for issued loans with resolved
outcomes, so the model cannot directly answer repayment outcomes for rejected or
unresolved applications. The policy changes the final repayment decision when
approval is “No”; it does not rewrite either model probability.

## Slide 5 — Data Preparation, Thresholds, and Honest Evaluation

- Model bundle includes feature contracts and preprocessing needed at inference
- Approval threshold selection uses validation data under the documented
  accuracy constraint
- Repayment threshold selection prioritizes validation accuracy, then balanced
  accuracy
- Recorded test accuracy: approval **85.41%**; repayment risk **80.20%**
- Repayment default recall is only **2.87%** (384 of 13,386 defaults detected)

**Speaker notes:** Accuracy alone is misleading for the imbalanced repayment
target. The saved metrics show a majority-class baseline near 80.10%, while the
repayment model detects only 384 of 13,386 defaults in the recorded test cohort.
The metrics document also notes prior inspection/reuse of test cohorts, so do not
describe these numbers as a fresh untouched benchmark or claim the model is
suitable for credit decisions.

## Slide 6 — Four-Table Normalized Persistence Schema

- `credit_lens_assessments`: record ID, owner-token hash, timestamp, model ID/hash
- `credit_lens_assessment_inputs`: submitted and validated inputs; one-to-one
  child of assessment
- `credit_lens_assessment_outputs`: prediction, decisions, probabilities;
  one-to-one child of assessment
- `credit_lens_assessment_revisions`: numbered snapshots; one-to-many child
- Foreign keys cascade deletes; revision key is `(assessment_id, revision_number)`

**Speaker notes:** Explain the parent/child structure and why input, output, and
revision history have separate tables. SQLAlchemy metadata in `app/db/store.py`
is the application schema; `app/db/schema.sql` documents the MySQL schema.
MySQL uses InnoDB. SQLite is used by the backend integration tests. Static
browser mode stores its separate records in localStorage.

## Slide 7 — Live Demo Walkthrough

1. Load the verified example and submit an assessment
2. Show approval and repayment-risk outputs, probabilities, and caveats
3. Open **Compare scenarios**, change amount/income/DTI, and compare alternatives
4. Open **Repayment planner**, calculate monthly payment and compare terms
5. Edit a saved assessment and show its revision timeline; export/import records
   in browser mode if demonstrating the static deployment

**Speaker notes:** Use sample data only. Call out that scenario comparisons do
not overwrite a saved record, and that planner calculations are separate from
the ML estimates. Show the revision number changing after an update. Do not enter
real financial or identifying information.

## Slide 8 — Innovation and Practical Features

- Separates historical approval from repayment risk instead of conflating targets
- Makes model inputs, probabilities, thresholds, missing-field handling, and
  limitations reviewable
- Adds non-predictive tools: what-if comparison and fixed-rate repayment planner
- Saves revision snapshots and supports record backup/import in browser mode
- Provides static browser fallback when the local API is unavailable

**Speaker notes:** Describe the innovation as integration and transparency, not
as inventing a new ML algorithm. The prototype connects two models, a decision
policy, planning tools, and inspectable history in one workflow.

## Slide 9 — Limitations, Safety, and Future Scope

- Historical Lending Club data (US, 2007–2018); not current or locally representative
  everywhere
- Repayment model misses **97.13%** of defaults at its selected cutoff
- No user-study evidence is recorded; accessibility has implementation support
  but still needs hands-on verification
- Future: fresh chronological validation, threshold/cost review with stakeholders,
  subgroup and calibration analysis
- Future: authenticated multi-user deployment, migrations, retention/backup
  policy, accessibility and load testing

**Speaker notes:** Be candid: this is not ready for lending decisions. The
architecture roadmap calls for stakeholder-defined missed-default costs,
chronological evaluation, subgroup analysis, and stronger deployment controls.
Present future work as planned, not as already implemented.

## Slide 10 — Wrap-up and Demonstration Questions

- Credit Lens connects two historical estimates with scenario and repayment tools
- Four-table persistence supports CRUD and revision traceability
- Automated tests cover API workflows, browser parity, CRUD, and revision flows
- Questions: model assumptions, class imbalance, data scope, or architecture

**Speaker notes:** Close with the distinction between an educational
decision-support prototype and a real credit decision system. Invite questions
about the model targets, why accuracy is insufficient, or how the saved-record
flow works.
