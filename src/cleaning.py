"""Step 1: load reviews, remove contact data, drop empty and duplicate texts."""
import re

import pandas as pd

import config

PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[email]"),
    (re.compile(r"https?://\S+|www\.\S+"), "[link]"),
    (re.compile(r"(?<!\w)(?:\+|00|0)\d[\d /-]{6,}\d"), "[phone]"),
    (re.compile(r"(?<!\w)@\w{2,}"), "[user]"),
]


def scrub(text: str) -> str:
    for pattern, label in PATTERNS:
        text = pattern.sub(label, text)
    return re.sub(r"\s+", " ", text).strip()[: config.MAX_REVIEW_CHARS]


def load_labels(source) -> dict[str, set[str]]:
    """The expected themes of a sample dataset, by review id."""
    df = pd.read_csv(source, dtype=str)
    return {i: set(t.split("|")) for i, t in zip(df["id"], df["themes"])}


def load_reviews(source) -> list[dict]:
    """Read a CSV with at least a `text` column. `id` is optional. Other columns, such as user names, are not used."""
    df = pd.read_csv(source, dtype=str).fillna("")
    if "text" not in df.columns:
        raise ValueError("The CSV needs a column called 'text'.")
    if "id" not in df.columns:
        df["id"] = [f"R{i:03d}" for i in range(1, len(df) + 1)]
    if df["id"].duplicated().any():
        raise ValueError("The column 'id' contains duplicates.")
    df["text"] = df["text"].map(scrub)
    df = df[df["text"] != ""].drop_duplicates("text")
    return df[["id", "text"]].to_dict("records")
