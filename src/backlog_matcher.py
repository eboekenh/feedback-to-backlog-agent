"""Step 4: is the need already in the backlog? TF-IDF similarity, because the backlog is small."""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config
from src.themes import THEMES


def load_backlog(source=None) -> list[dict]:
    df = pd.read_csv(source or config.BACKLOG, dtype=str).fillna("")
    missing = {"id", "story"} - set(df.columns)
    if missing:
        raise ValueError(f"The backlog CSV needs the columns id and story. Missing: {', '.join(sorted(missing))}")
    return df[["id", "story"]].to_dict("records")


def match(themes: list[dict], backlog: list[dict]) -> list[dict]:
    """Add the closest backlog item to each theme, and whether it covers the need."""
    if not themes or not backlog:
        return [{**t, "match_id": None, "similarity": 0.0, "covered": False} for t in themes]
    needs = [THEMES[t["theme"]]["need"] for t in themes]
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    matrix = vec.fit_transform([b["story"] for b in backlog] + needs)
    sims = cosine_similarity(matrix[len(backlog):], matrix[: len(backlog)])
    out = []
    for t, row in zip(themes, sims):
        best = int(row.argmax())
        score = float(row[best])
        out.append({**t, "match_id": backlog[best]["id"] if score > 0 else None, "similarity": round(score, 2),
                    "covered": score >= config.MATCH_THRESHOLD})
    return out
