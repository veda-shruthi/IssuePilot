# IssuePilot Review 1 walkthrough

## Live demo in under three minutes

1. Open the console and enter **Login API returns 500** with **Login endpoint fails for a valid session token**. Select High priority. Show Backend, the probability, and a contributing term such as “endpoint.”
2. Submit the same report again. Point out the matching issue ID and the **Needs review** flag. The older submission stays in history.
3. Submit **Zorb** with **Flarble** to show what happens when no terms are recognized. Point out the lack of a team recommendation.
4. Refresh and show the issue history. If time permits, stop and restart the server and show that SQLite retained the rows.
5. Show the API test and synthetic evaluation output. Explain which features are pending.

## Read the code in this order

| File | What to explain |
| --- | --- |
| `data/issues.csv` | Each row contains a title, description, category and split. Training rows teach the model. Test rows check predictions on held-out examples. |
| `issuepilot/model.py` | Combines title and description. TF-IDF represents a report as numbers for words and two-word phrases. Logistic regression learns weights for UI, API and Data. The winning category maps to a team. |
| `issuepilot/api.py` | FastAPI trains once at startup. The POST endpoint validates submitted JSON, calls the routing logic and returns the stored result. The GET endpoint retrieves history. |
| `issuepilot/store.py` | SQLite stores each issue in a local file. One transaction reads recent reports, runs the routing callback, and saves the result. |
| `issuepilot/index.html` | The form sends JSON to the API with fetch. The result panel renders the reply as text. |
| `issuepilot/evaluate.py` | Compares model predictions with a keyword baseline on the same six held-out reports. Macro-F1 gives each category equal weight. |

## Likely guide questions

- **How do you explain the recommendation?** For each term in the input, multiply its TF-IDF value by its learned weight for the winning category. Display up to five positive contributors. Those scores describe the contribution to that category's raw model score.
- **What does confidence mean?** It is the model's predicted class probability. Below 0.45, for an unknown vocabulary, or for a possible duplicate, the prototype flags manual review. The cutoff is a demonstration setting that needs calibration.
- **How do duplicates work?** Compare normalized exact text first. Then compare TF-IDF vectors with cosine similarity against the last 100 submissions. Scores at or above 0.75 are shown as candidates. This threshold also needs validation.
- **How is priority used?** The prototype records the priority selected by the reporter. SLA deadlines and permissions are planned extensions.
- **What did you learn from the other repo?** OpenSourceAI demonstrates TF-IDF, logistic regression, and cosine similarity for GitHub issue triage. IssuePilot uses original code and examples to map issue categories to teams, show supporting terms, and persist results.
- **How much is complete?** Show the working flow and the tests. Report completion against your guide's rubric. List real dataset evaluation, authenticated role checks, SLA rules, and assignment/status editing as open work.

## Submission checklist

- Run the browser demo on your Mac and save screenshots of a route and a duplicate.
- Record the test command and actual evaluation output in your report or slides.
- Link the submission branch if your college asks for GitHub. Submit the source ZIP if accepted.
- Include the verified implemented features and remaining work in your slides.
