"""Train the routing model and explain how words contribute to its decision."""
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline

DATA = Path(__file__).resolve().parents[1] / "data" / "issues.csv"
TEAMS = {"UI": "Frontend", "API": "Backend", "Data": "Database"}
REVIEW_THRESHOLD = 0.45
DUPLICATE_THRESHOLD = 0.75


def issue_text(title: str, description: str) -> str:
    return f"{title.strip()} {description.strip()}"


def load_rows():
    with DATA.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def train():
    rows = [row for row in load_rows() if row["split"] == "train"]
    pipeline = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression())
    pipeline.fit(
        [issue_text(row["title"], row["description"]) for row in rows],
        [row["category"] for row in rows],
    )
    return pipeline


def route(pipeline, text, history):
    vectorizer, classifier = pipeline.steps[0][1], pipeline.steps[1][1]
    features = vectorizer.transform([text])
    probabilities = classifier.predict_proba(features)[0]
    index = int(probabilities.argmax())
    category = classifier.classes_[index]
    score = float(probabilities[index])

    names = vectorizer.get_feature_names_out()
    contributions = []
    for feature_index in features.indices:
        weight = features[0, feature_index] * classifier.coef_[index, feature_index]
        if weight > 0:
            contributions.append((names[feature_index], float(weight)))
    contributions.sort(key=lambda pair: pair[1], reverse=True)

    duplicate = None
    for prior in history:
        if text.casefold() == issue_text(prior["title"], prior["description"]).casefold():
            duplicate = {"id": prior["id"], "title": prior["title"], "similarity": 1.0}
            break
    if duplicate is None and history and features.nnz:
        prior_features = vectorizer.transform(
            [issue_text(row["title"], row["description"]) for row in history]
        )
        similarities = cosine_similarity(features, prior_features)[0]
        closest = int(similarities.argmax())
        if similarities[closest] >= DUPLICATE_THRESHOLD:
            prior = history[closest]
            duplicate = {"id": prior["id"], "title": prior["title"],
                         "similarity": round(float(similarities[closest]), 3)}

    manual_review = score < REVIEW_THRESHOLD or features.nnz == 0 or duplicate is not None
    return {
        "category": category if features.nnz else None,
        "recommended_team": TEAMS[category] if features.nnz else None,
        "confidence": round(score, 3) if features.nnz else None,
        "supporting_terms": contributions[:5],
        "possible_duplicate": duplicate,
        "status": "Needs review" if manual_review else "Suggested",
    }
