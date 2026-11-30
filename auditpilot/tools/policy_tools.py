
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


ROOT = Path(__file__).resolve().parents[2]
POLICY_FILE = ROOT / "data" / "policy.md"


def load_policy_clauses() -> list[dict]:
    """Load numbered clauses from the company policy."""

    content = POLICY_FILE.read_text(encoding="utf-8")

    pattern = (
        r"^## Clause\s+([\d.]+)\s*-\s*"
        r"([^\n]+)\n(.*?)(?=^## Clause|\Z)"
    )

    matches = re.findall(
        pattern,
        content,
        flags=re.MULTILINE | re.DOTALL
    )

    return [
        {
            "clause_id": clause_id,
            "title": title.strip(),
            "text": body.strip()
        }
        for clause_id, title, body in matches
    ]


def retrieve_policy(query: str, k: int = 3) -> dict:
    """Retrieve relevant company policy clauses using TF-IDF."""

    clauses = load_policy_clauses()

    if not clauses or not query.strip():
        return {
            "query": query,
            "matches": []
        }

    documents = [
        f"{c['title']} {c['text']}"
        for c in clauses
    ]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2)
    )

    matrix = vectorizer.fit_transform(documents)

    query_vector = vectorizer.transform([query])

    scores = cosine_similarity(
        query_vector,
        matrix
    )[0]

    indices = scores.argsort()[::-1]

    matches = []

    for index in indices:

        if scores[index] <= 0:
            continue

        clause = clauses[index]

        matches.append({
            "clause_id": clause["clause_id"],
            "title": clause["title"],
            "quote": clause["text"],
            "relevance_score": round(
                float(scores[index]), 4
            )
        })

        if len(matches) >= max(1, min(k, 8)):
            break

    return {
        "query": query,
        "matches": matches
    }
