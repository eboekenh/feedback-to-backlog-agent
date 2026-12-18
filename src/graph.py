"""The workflow. LangGraph runs the steps, loops weak stories back and pauses for the product owner."""
from typing import Any, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

import config
from src import backlog_matcher, classifier, prioritizer, story_writer


class State(TypedDict, total=False):
    reviews: list[dict]
    backlog: list[dict]
    classified: list[dict]
    themes: list[dict]
    stories: dict[str, dict]
    problems: dict[str, list[str]]
    revisions: int
    decisions: dict[str, dict]
    approved: list[dict]


def build_graph(model: Any = None):
    def classify(state: State):
        return {"classified": [classifier.classify(r, model) for r in state["reviews"]]}

    def prioritize(state: State):
        return {"themes": prioritizer.prioritize(state["classified"])}

    def match_backlog(state: State):
        return {"themes": backlog_matcher.match(state["themes"], state["backlog"]),
                "stories": {}, "problems": {}, "revisions": 0}

    def write_stories(state: State):
        texts = {r["id"]: r["text"] for r in state["reviews"]}
        stories = dict(state["stories"])
        for t in state["themes"]:
            name = t["theme"]
            if not t["covered"] and (name not in stories or state["problems"].get(name)):
                stories[name] = story_writer.draft(t, texts, model, state["problems"].get(name))
        return {"stories": stories}

    def check_quality(state: State):
        return {"problems": {k: p for k, s in state["stories"].items() if (p := story_writer.check(s))},
                "revisions": state["revisions"] + 1}

    def next_step(state: State):
        return "write_stories" if state["problems"] and state["revisions"] <= config.MAX_REVISIONS else "human_review"

    def human_review(state: State):
        """Stops here until the product owner has decided. Nothing is approved by default."""
        decisions = interrupt({"stories": state["stories"], "problems": state["problems"]}) if state["stories"] else {}
        approved = []
        for t in state["themes"]:
            d = decisions.get(t["theme"], {})
            if t["theme"] in state["stories"] and d.get("decision") == "approve":
                approved.append({**t, **state["stories"][t["theme"]], **d.get("edits", {})})
        return {"decisions": decisions, "approved": approved}

    g = StateGraph(State)
    for node in (classify, prioritize, match_backlog, write_stories, check_quality, human_review):
        g.add_node(node.__name__, node)
    g.add_edge(START, "classify")
    g.add_edge("classify", "prioritize")
    g.add_edge("prioritize", "match_backlog")
    g.add_edge("match_backlog", "write_stories")
    g.add_edge("write_stories", "check_quality")
    g.add_conditional_edges("check_quality", next_step, ["write_stories", "human_review"])
    g.add_edge("human_review", END)
    return g.compile(checkpointer=InMemorySaver())
