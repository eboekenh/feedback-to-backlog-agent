"""Step 3: group by theme and rank. Plain arithmetic on purpose: a PM must be able to explain the order."""
import config


def prioritize(classified: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for r in classified:
        if r["sentiment"] == "positive":
            continue  # praise is counted in the summary, but it is not a need
        for theme in dict.fromkeys(r["themes"]):
            if theme != "other":
                groups.setdefault(theme, []).append(r)
    ranked = []
    for theme, items in groups.items():
        if len(items) < config.MIN_REVIEWS_PER_THEME:
            continue
        severity = sum(r["severity"] for r in items) / len(items)
        ranked.append({"theme": theme, "count": len(items), "severity": round(severity, 2),
                       "score": round(len(items) * severity, 1), "review_ids": [r["id"] for r in items]})
    return sorted(ranked, key=lambda x: (-x["score"], x["theme"]))
