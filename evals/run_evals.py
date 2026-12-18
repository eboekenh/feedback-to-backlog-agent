"""Measure quality against the hand written labels.

python evals/run_evals.py --provider rules
python evals/run_evals.py --provider ollama
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))
import config  # noqa: E402
from src import backlog_matcher  # noqa: E402
from src.classifier import classify  # noqa: E402
from src.llm import get_model  # noqa: E402
from src.themes import THEMES  # noqa: E402

# Decided by hand: which existing story already covers the need? None means it is new.
EXPECTED_MATCH = {
    "answer_checking": "US-01", "help_quality": "US-04", "input_usability": "US-02", "progress_saving": "US-05",
    "privacy_account": "US-07", "mobile_layout": "US-08", "motivation": None, "language_level": None,
    "teacher_control": None, "price_ads": None,
}


def evaluate_classification(provider: str, split: str) -> dict:
    df = pd.read_csv(config.SAMPLE_REVIEWS, dtype=str)
    df = df[df["split"] == split]
    model = get_model(provider)
    tp = fp = fn = sentiment_ok = severity_ok = unclear = 0
    errors = []
    for row in df.to_dict("records"):
        got = classify({"id": row["id"], "text": row["text"]}, model)
        want, have = set(row["themes"].split("|")), set(got["themes"])
        tp, fp, fn = tp + len(want & have), fp + len(have - want), fn + len(want - have)
        sentiment_ok += got["sentiment"] == row["sentiment"]
        severity_ok += got["severity"] == int(row["severity"])
        unclear += got["unclear"]
        if want != have:
            errors.append(f"{row['id']}: expected {', '.join(sorted(want))}, got {', '.join(sorted(have))}")
    precision, recall = tp / (tp + fp) if tp + fp else 0, tp / (tp + fn)
    return {"reviews": len(df), "theme precision": precision, "theme recall": recall,
            "theme F1": 2 * precision * recall / (precision + recall) if tp else 0,
            "sentiment accuracy": sentiment_ok / len(df), "severity accuracy": severity_ok / len(df),
            "unusable answers": unclear, "errors": errors}


def evaluate_matching() -> tuple[int, int, list[str]]:
    themes = [{"theme": t} for t in THEMES if t != "other"]
    wrong = []
    for m in backlog_matcher.match(themes, backlog_matcher.load_backlog()):
        got = m["match_id"] if m["covered"] else None
        if got != EXPECTED_MATCH[m["theme"]]:
            wrong.append(f"{m['theme']}: expected {EXPECTED_MATCH[m['theme']]}, got {got} ({m['similarity']})")
    return len(themes) - len(wrong), len(themes), wrong


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", default=config.PROVIDER, choices=["rules", "ollama", "groq"])
    parser.add_argument("--split", default="test", choices=["dev", "test"])
    args = parser.parse_args()
    result = evaluate_classification(args.provider, args.split)
    errors = result.pop("errors")
    print(f"Provider: {args.provider}, split: {args.split}")
    for name, value in result.items():
        print(f"  {name}: {value:.2f}" if isinstance(value, float) else f"  {name}: {value}")
    print("Theme errors:", *errors, sep="\n  ")
    ok, total, wrong = evaluate_matching()
    print(f"Backlog matching: {ok} of {total} correct", *wrong, sep="\n  ")
