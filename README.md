# IssuePilot
Explainable AI-Based Software Issue Routing System

## Overview
IssuePilot is a web-based software issue management prototype
designed to help classify software issue reports, identify
potential duplicate reports, and recommend appropriate
development teams.

## Objectives
- Classify software issues into categories.
- Identify potential duplicate issue reports.
- Recommend a development team for each issue.
- Display prediction confidence and relevant text indicators
  where possible.
- Flag uncertain predictions for human review.
- Support issue tracking, priority management, assignment,
  and status updates.

## Proposed Technology Stack
- Python
- Pandas
- Scikit-learn
- TF-IDF text representation
- Logistic Regression
- Cosine similarity
- Streamlit
- SQLite
- Optional FastAPI backend

## Planned Workflow
1. Prepare and clean labelled software issue reports.
2. Convert issue text into TF-IDF features.
3. Train and evaluate a classification model.
4. Compare reports using cosine similarity.
5. Recommend a team based on the predicted category.
6. Provide explanations and human review for uncertain predictions.
7. Support issue tracking through a dashboard.

## Evaluation
Classification: Precision, Recall, and F1-score.
Duplicate detection: Evaluation using labelled or manually
reviewed examples.
Baseline: Compare classification with a simple keyword-based
approach.

## Project Status
In development. Features and evaluation results will be
documented as they are implemented and tested.

## Review 1 prototype

A locally runnable vertical slice ships in this branch. It implements title and
description validation, three-category classification, category-to-team mapping,
model confidence, supporting terms, potential duplicate detection, priority capture,
manual-review flags, and recent issue history stored in SQLite. The browser UI is
plain HTML/JavaScript served by FastAPI to keep setup to one Python process.
Authenticated RBAC, SLA clocks, assignment/status editing, React, and evaluation
on real issues remain future work.

### Run on macOS

Open Terminal in this folder. Python 3.11 or 3.12 is recommended.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn issuepilot.api:app
```

In a second Terminal, run `open http://127.0.0.1:8000`. Open
`http://127.0.0.1:8000/docs` to inspect the API. Stop with Control+C.
The local SQLite file is created in the directory where Uvicorn is launched.
If your local port is busy, add `--port 8001` and change the URL to match.

### Test and evaluate

```sh
source .venv/bin/activate
python -m pip install httpx
python -m unittest discover -s tests -v
python -m issuepilot.evaluate
```

The CSV contains 18 synthetic training issues and six separate synthetic test
issues. Both the keyword baseline and the model reached 1.000 macro-F1 on those
six examples in the initial run. These examples are small and deliberately
clear. Report this as a smoke evaluation and collect representative labeled
issues before drawing conclusions about real performance.

See [REVIEW_GUIDE.md](REVIEW_GUIDE.md) for the demo script and code walkthrough.
OpenSourceAI was a design reference for the model and similarity techniques.
IssuePilot's implementation and synthetic examples were written independently.
[OpenSourceAI](https://github.com/kanakanjali/OpenSourceAI)
