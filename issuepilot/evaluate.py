"""Compare held-out routing categories with a keyword baseline."""
from sklearn.metrics import classification_report, f1_score

from .model import issue_text, load_rows, train

KEYWORDS = {
    "UI": {"mobile", "menu", "font", "contrast", "modal", "layout"},
    "API": {"api", "http", "server", "request", "json", "endpoint"},
    "Data": {"sql", "database", "table", "index", "transaction", "row"},
}


def keyword_guess(text):
    words = set(text.lower().split())
    return max(KEYWORDS, key=lambda category: len(words & KEYWORDS[category]))


def main():
    rows = [row for row in load_rows() if row["split"] == "test"]
    text = [issue_text(row["title"], row["description"]) for row in rows]
    expected = [row["category"] for row in rows]
    predicted = train().predict(text)
    print(f"Synthetic holdout: {len(rows)} issues")
    for name, guesses in [("Keyword", list(map(keyword_guess, text))), ("TF-IDF + logistic regression", predicted)]:
        print(f"{name} macro-F1: {f1_score(expected, guesses, average='macro'):.3f}")
    print(classification_report(expected, predicted, zero_division=0))


if __name__ == "__main__":
    main()
