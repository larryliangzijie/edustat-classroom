# EduStat

A local statistical learning workspace for the School of Business at MUST. Explore a 100-respondent synthetic marketing survey, revise an analysis without reimporting data, and review assignments with reproducible numerical checks.

## Run locally

Use Python 3.12 or later. From this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate the environment with `.venv\Scripts\activate`. Open the local URL printed by Streamlit. To run the automated suite, use `python -m unittest discover -s tests -v`.

## Classroom walkthrough

1. Start in **Demo Mode → Teaching Dashboard**. Click **Publish Marketing Research assignment**.
2. Switch the demo role to **Student**. Open the newest Marketing Research assignment from the dashboard. The assigned survey is already loaded.
3. Click **Next**, select **Pearson Correlation** (preselected by the assignment), then **Next**. Keep Advertising_Exposure as X and choose Age as Y. Click **Calculate results**.
4. Click **Back**, change Y to Brand_Awareness, and observe the outdated-result notice. Click **Calculate results**, then **Submit assignment**.
5. Switch to **Teacher → Assisted Grading**. The latest submission appears first. Inspect the result, history and checks. Enter a final grade and feedback, then save.

Undo and Redo move through saved configurations. Restoring a history entry creates a new edit while preserving the audit trail. Active project edits and workflow steps save automatically. After a browser restart, use **My Projects → Resume project**. Submitting again replaces the student's current submission and queues it for fresh review. Deadlines are displayed for planning and do not block late submissions.

## Data and interpretation

The bundled CSV contains synthetic survey observations. Exposure, awareness, satisfaction and intention are illustrative scores. Spending uses arbitrary monetary units. Respondent_ID identifies a row. CSV imports expect a header and UTF-8 text. XLSX imports use the first worksheet. Inspect column types and missing values before selecting variables.

Descriptive statistics use sample standard deviation. Correlation and regression require three complete observations and variation in both columns. Analysis omits rows with missing or infinite selected values. Pearson significance uses a two-sided test. Regression uses ordinary least squares and reports the slope's p-value. A small p-value indicates evidence against zero association or slope under the model assumptions. It does not demonstrate causation.

Teacher checks recalculate expected metrics from the assigned dataset and configuration, with relative tolerance 1e-6 and absolute tolerance 1e-9. Reversed Pearson variables are equivalent. The chart activity checks its configuration and observation count. Teachers assess interpretation and assign final grades.

## Classroom storage and deployment

First launch initializes SQLite and seeds four synthetic identities, a template, a practice assignment and one clearly marked example submission. Alex Chen is the shared student identity. Completion is submitted student–assignment pairs divided by all expected pairs. Demo Mode uses a separate data scope. Reset Demo clears only that scope. Both workspaces use shared demo role switching without secure authentication. Use synthetic or approved classroom data.

The default database is local/classroom.sqlite. Set EDUSTAT_DB to use another SQLite path. For optional Streamlit Community Cloud deployment, push this directory to a repository, choose app.py as the entry point and select a compatible Python version. Local SQLite persistence may not survive cloud redeployments or instance resets. This project requires no SPSS installation, credentials or paid services.

## Feature coverage

| Teaching need | Implemented feature |
|---|---|
| P1, P2 — interface and learning time | Four guided stages, method explanations, dataset preview and result interpretation |
| P3 — recovering from mistakes | Saved datasets, stale-result notices, editable variables, undo, redo and history restoration |
| P4 — preparation and repeated explanations | Reusable templates with objectives, instructions and preselected data |
| P5 — reviewing assignments | Submission snapshots, numerical checks, manual grades and feedback |
| P6 — classroom efficiency | Assignment publishing, role switching, progress metrics and isolated demo reset |
