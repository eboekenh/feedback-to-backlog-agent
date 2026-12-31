"""The browser demo has its own small workflow runner. It must behave like LangGraph."""
import json
import os
import subprocess
import sys

import pandas as pd
import pytest

import config
from src.schemas import Classification, Story
from src.themes import THEMES
from web.build import build, collect

SCRIPT = """
import json, sys
import langgraph
import config
from langgraph.types import Command
from src.backlog_matcher import load_backlog
from src.cleaning import load_reviews
from src.graph import build_graph

results = []
for path in config.SAMPLES.values():
    graph, thread = build_graph(), {"configurable": {"thread_id": "t"}}
    first = graph.invoke({"reviews": load_reviews(path), "backlog": load_backlog()}, thread)
    paused = "__interrupt__" in first and "approved" not in first
    done = first
    if paused:  # without a draft there is nothing to decide
        name = next(iter(first["stories"]))
        done = graph.invoke(Command(resume={name: {"decision": "approve", "edits": {"title": "Edited"}}}), thread)
    results.append([paused, first["themes"], first["stories"], done["approved"]])
print(json.dumps({"stand_in": "web/runtime" in str(langgraph.__path__).replace("\\\\\\\\", "/"), "results": results}))
"""


def run(*paths):
    env = {**os.environ, "PROVIDER": "rules", "PYTHONPATH": os.pathsep.join([*paths, str(config.ROOT)])}
    out = subprocess.run([sys.executable, "-c", SCRIPT], capture_output=True, text=True, env=env, cwd=config.ROOT, check=True)
    return json.loads(out.stdout)


def test_stand_in_gives_the_same_results_as_langgraph():
    server, browser = run(), run(str(config.ROOT / "web" / "runtime"))
    assert not server["stand_in"] and browser["stand_in"]
    assert server["results"] == browser["results"]
    assert server["results"][0][0] and server["results"][0][3][0]["title"] == "Edited"


@pytest.mark.parametrize("path", config.SAMPLES.values(), ids=config.SAMPLES.keys())
def test_sample_labels_are_valid(path):
    df = pd.read_csv(path)
    assert df["id"].is_unique and set(df["sentiment"]) <= {"positive", "neutral", "negative"}
    assert set(df["severity"]) <= {1, 2, 3}
    assert {t for row in df["themes"] for t in row.split("|")} <= set(THEMES)


def test_page_contains_app_and_no_private_files():
    files = collect()
    assert {"app.py", "src/graph.py", "langgraph/graph.py", "data/reviews_hard_cases.csv"} <= set(files)
    assert not any("private" in f or ".env" in f for f in files)
    assert "stlite" in build().read_text(encoding="utf-8")


def load_groq_stand_in():
    import importlib.util

    spec = importlib.util.spec_from_file_location("groq_stand_in", config.ROOT / "web" / "runtime" / "langchain_groq.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("schema", [Classification, Story])
def test_groq_stand_in_sends_the_same_request(schema):
    from langchain_groq import ChatGroq

    sent = {}

    class Recorder:
        def create(self, **request):
            sent.update(request)
            raise KeyboardInterrupt

    original = ChatGroq(model="m", temperature=0, api_key="x")
    original.client = Recorder()
    with pytest.raises(KeyboardInterrupt):
        original.with_structured_output(schema).invoke("hello")
    request = load_groq_stand_in().ChatGroq(model="m", temperature=0).with_structured_output(schema).request("hello")
    assert request == {k: sent[k] for k in request}


def answer(arguments):
    call = {"function": {"name": "Classification", "arguments": json.dumps(arguments)}}
    return 200, json.dumps({"choices": [{"message": {"tool_calls": [call]}}]})


def refusal(status, message, code=""):
    return status, json.dumps({"error": {"message": message, "code": code}})


GOOD = {"themes": ["price_ads"], "sentiment": "negative", "severity": 2}


def test_groq_stand_in_waits_at_the_limit_and_reports_a_wrong_key(monkeypatch):
    groq, waits = load_groq_stand_in(), []
    monkeypatch.setattr(groq, "pause", waits.append)

    def ask(*replies):
        replies = list(replies)
        monkeypatch.setattr(groq, "post", lambda headers, body: replies.pop(0))
        return groq.ChatGroq(model="m", api_key="k").with_structured_output(Classification).invoke("hello")

    limit = refusal(429, "Rate limit reached. Please try again in 1m2.5s.")
    short = refusal(429, "Rate limit reached. Please try again in 5.2s.")
    assert ask(short, answer(GOOD)).themes == ["price_ads"] and waits == [5.7]
    with pytest.raises(groq.GroqError, match="Rate limit"):
        ask(limit)
    with pytest.raises(groq.GroqError, match="Invalid API Key"):
        ask(refusal(401, "Invalid API Key", "invalid_api_key"))
    for unusable in (answer({**GOOD, "themes": ["party"]}), refusal(400, "wrong shape", "tool_use_failed")):
        with pytest.raises(ValueError):  # the classifier retries this once
            ask(unusable)
    assert groq.waiting_time("Please try again in 850ms") == 7
