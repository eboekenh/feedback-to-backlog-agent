"""Streamlit interface: upload feedback, review the drafts, export the approved ones."""
import os
import uuid

import pandas as pd
import streamlit as st
from langgraph.types import Command

import config
from language import choose_language, t
from src.backlog_matcher import load_backlog
from src.cleaning import load_reviews
from src.exporter import create_issues, to_markdown
from src.graph import build_graph
from src.llm import get_model

st.set_page_config(page_title="Feedback to Backlog", page_icon="🗂️", layout="wide")
choose_language(st.sidebar)
st.title("Feedback to Backlog")
st.write(t("Turns user feedback into backlog drafts. You decide what goes into the backlog."))

with st.sidebar:
    st.header(t("Setup"))
    providers = ["rules", "groq"] if config.HOSTED else ["rules", "ollama", "groq"]
    key = None
    provider = st.selectbox(t("Classifier and writer"), providers, index=providers.index(config.PROVIDER) if config.PROVIDER in providers else 0,
                            format_func={"rules": t("Keyword baseline (no model)"), "ollama": t("Ollama (local)"),
                                         "groq": t("Language model (Groq)")}.get)
    if provider == "groq":
        st.warning(t("Reviews are sent to Groq. Use Ollama on your own computer for feedback that must stay private."))
        if config.HOSTED:
            key = st.text_input(t("Your Groq API key"), type="password").strip()
            st.caption(t("Used for this session only and not saved. "
                         "[Get a key](https://console.groq.com/keys)"))
    if config.HOSTED:
        st.caption(t("Public demo: please do not upload real user feedback here."))
    reviews_file = st.file_uploader(t("Reviews (CSV with a column `text`)"), type="csv")
    backlog_file = st.file_uploader(t("Backlog (CSV with `id` and `story`)"), type="csv")
    run = st.button(t("Analyse feedback"), type="primary", width="stretch")


def end_page():
    """Close the page with the note on the sample data."""
    if not reviews_file:
        st.divider()
        st.caption(t("Sample dataset: 36 synthetic reviews of a maths learning app, created for this demo."))
    st.stop()


if run:
    try:
        if provider == "groq" and config.HOSTED and not key:
            raise ValueError(t("please enter your Groq API key first."))
        reviews, backlog = load_reviews(reviews_file or config.SAMPLE_REVIEWS), load_backlog(backlog_file)
        if not reviews:
            raise ValueError(t("The file contains no reviews."))
        graph = build_graph(get_model(provider, key))
        thread = {"configurable": {"thread_id": str(uuid.uuid4())}}
        with st.spinner(t("Reading {n} reviews", n=len(reviews))):
            graph.invoke({"reviews": reviews, "backlog": backlog}, thread)
        st.session_state.update(graph=graph, thread=thread, provider=provider)
        for key in ("approved", "links"):
            st.session_state.pop(key, None)
    except Exception as error:  # show the reason instead of a stack trace
        st.error(t("The analysis stopped: {error}", error=error))
        if provider != "rules" and not config.HOSTED:
            st.caption(t("Check that Ollama is running (`ollama serve`) or that GROQ_API_KEY is set in `.env`."))
        end_page()

if "graph" not in st.session_state:
    end_page()

state = st.session_state.graph.get_state(st.session_state.thread).values
classified, themes, stories = state["classified"], state["themes"], state["stories"]
texts = {r["id"]: r["text"] for r in classified}
label = lambda name: t(name.replace("_", " ").capitalize())  # noqa: E731

cols = st.columns(4)
cols[0].metric(t("Reviews"), len(classified))
cols[1].metric(t("Needs found"), len(themes))
cols[2].metric(t("Already in backlog"), sum(theme["covered"] for theme in themes))
cols[3].metric(t("New drafts"), len(stories))

st.subheader(t("What users need"))
st.dataframe(pd.DataFrame([{
    t("Theme"): label(theme["theme"]), t("Score"): theme["score"], t("Reviews"): theme["count"], t("Severity"): theme["severity"],
    "Backlog": t("Covered by {id}", id=theme["match_id"]) if theme["covered"] else t("New"),
} for theme in themes]), hide_index=True, width="stretch")
st.caption(t("Score = number of reviews × average severity (1 to 3). Praise does not count as a need. "
             "A theme needs at least {n} reviews.", n=config.MIN_REVIEWS_PER_THEME))
unclear = [r["id"] for r in classified if r["unclear"]]
if unclear:
    st.warning(t("The model gave no usable answer for these reviews, please read them yourself: ") + ", ".join(unclear))

with st.expander(t("All reviews and how they were sorted")):
    st.dataframe(pd.DataFrame([{"Id": r["id"], t("Review"): r["text"], t("Themes"): ", ".join(map(label, r["themes"])),
                                t("Sentiment"): t(r["sentiment"]), t("Severity"): r["severity"]} for r in classified]),
                 hide_index=True, width="stretch")

if "approved" not in st.session_state:
    st.subheader(t("Your decision"))
    if not stories:
        st.write(t("No new needs. Everything is already in the backlog."))
        end_page()
    if st.session_state.provider == "rules":
        st.caption(t("The baseline uses prepared story templates. Choose a model to get stories written from the reviews."))
    with st.form("decisions"):
        decisions = {}
        for theme in [theme for theme in themes if theme["theme"] in stories]:
            name, s = theme["theme"], stories[theme["theme"]]
            with st.container(border=True):
                st.markdown(t("**{theme}** · score {score} · {n} reviews", theme=label(name), score=theme["score"], n=theme["count"]))
                for problem in state["problems"].get(name, []):
                    st.warning(t("Needs your edit: {problem}", problem=t(problem)))
                title = st.text_input(t("Title"), s["title"], key=f"t_{name}")
                story = st.text_area(t("Story"), s["story"], key=f"s_{name}", height=80)
                criteria = st.text_area(t("Acceptance criteria, one per line"), "\n".join(s["acceptance_criteria"]),
                                        key=f"c_{name}", height=110)
                with st.expander(t("Evidence")):
                    for i in theme["review_ids"]:
                        st.text(f"{i}: {texts[i]}")
                choice = st.radio(t("Decision"), ["reject", "approve"], horizontal=True, key=f"d_{name}",
                                  format_func={"reject": t("Reject"), "approve": t("Approve")}.get)
                decisions[name] = {"decision": choice, "edits": {
                    "title": title.strip(), "story": story.strip(),
                    "acceptance_criteria": [c.strip() for c in criteria.splitlines() if c.strip()]}}
        if st.form_submit_button(t("Save decisions"), type="primary"):
            result = st.session_state.graph.invoke(Command(resume=decisions), st.session_state.thread)
            st.session_state.approved = result["approved"]
            st.rerun()
else:
    approved = st.session_state.approved
    st.subheader(t("Approved: {n}", n=len(approved)))
    st.markdown(to_markdown(approved))
    if approved:
        st.download_button(t("Download as Markdown"), to_markdown(approved), "backlog_items.md", type="primary")
        if config.HOSTED:  # the demo has no token, issues are created from your own copy
            end_page()
        with st.expander(t("Create GitHub issues")):
            repo = st.text_input(t("Repository (owner/name)"))
            st.caption(t("Uses GITHUB_TOKEN from your `.env`. Issues contain review ids, not the review texts."))
            sure = st.checkbox(t("Create {n} issues in this repository", n=len(approved)))
            if st.button(t("Create issues"), disabled=not (sure and repo) or "links" in st.session_state):
                token = os.getenv("GITHUB_TOKEN")
                if not token:
                    st.error(t("GITHUB_TOKEN is missing in `.env`."))
                else:
                    try:
                        st.session_state.links = create_issues(approved, repo, token)
                    except Exception as error:
                        st.error(t("GitHub refused: {error}. Check the repository for issues that were already created.", error=error))
            for link in st.session_state.get("links", []):
                st.write(link)

end_page()
