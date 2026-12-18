"""Step 8: approved stories as Markdown, or as GitHub issues."""
import json
import re
import urllib.request


def issue_body(item: dict) -> str:
    """Review ids only. The original texts stay on the computer of the product owner."""
    criteria = "\n".join(f"- [ ] {c}" for c in item["acceptance_criteria"])
    return (f"{item['story']}\n\n**Acceptance criteria**\n\n{criteria}\n\n**Evidence**\n\n"
            f"{item['count']} reviews ({', '.join(item['review_ids'])}), average severity {item['severity']} of 3, "
            f"priority score {item['score']}.\n")


def to_markdown(approved: list[dict]) -> str:
    if not approved:
        return "# Approved backlog items\n\nNothing was approved.\n"
    return "# Approved backlog items\n\n" + "\n".join(f"## {a['title']}\n\n{issue_body(a)}" for a in approved)


def create_issues(approved: list[dict], repo: str, token: str, opener=urllib.request.urlopen) -> list[str]:
    """Create one GitHub issue per approved story and return the links."""
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("Write the repository as owner/name.")
    links = []
    for a in approved:
        request = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/issues", method="POST",
            data=json.dumps({"title": a["title"], "body": issue_body(a)}).encode(),
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
        with opener(request) as response:
            links.append(json.load(response)["html_url"])
    return links
