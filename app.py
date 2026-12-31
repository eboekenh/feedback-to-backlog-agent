"""Streamlit interface: upload feedback, review the drafts, export the approved ones."""
import os
import uuid

import pandas as pd
import streamlit as st
from langgraph.types import Command

import config
from src.backlog_matcher import load_backlog
from src.cleaning import load_labels, load_reviews
from src.exporter import create_issues, to_markdown
from src.graph import build_graph
from src.llm import get_model

st.set_page_config(page_title="Feedback to Backlog", page_icon="🗂️", layout="wide")
st.title("Feedback to Backlog")
st.write("Turns user feedback into backlog drafts. You decide what goes into the backlog.")

with st.sidebar:
    st.header("Setup")
    providers = ["rules", "groq"] if config.HOSTED else ["rules", "ollama", "groq"]
    key = None
    provider = st.selectbox("Classifier and writer", providers, index=providers.index(config.PROVIDER) if config.PROVIDER in providers else 0,
                            format_func={"rules": "Keyword baseline (no model)", "ollama": "Ollama (local)",
                                         "groq": "Language model (Groq)"}.get)
    if provider == "groq":
        st.warning("Reviews are sent to Groq. Use Ollama on your own computer for feedback that must stay private.")
        if config.HOSTED:
            key = st.text_input("Your Groq API key", type="password").strip()
            st.caption("Used for this session only and not saved. "
                       "[Get a key](https://console.groq.com/keys)")
            st.caption("The free Groq plan has a limit per minute. Expect a few minutes, the datasets with 14 reviews are faster.")
    if config.BROWSER:
        st.caption("Runs in your browser. With the keyword baseline your files stay on your computer.")
    elif config.HOSTED:
        st.caption("Public demo: please do not upload real user feedback here.")
    sample = st.selectbox("Sample dataset", list(config.SAMPLES),
                          help="Synthetic reviews of a maths learning app. Used when you upload no file.")
    reviews_file = st.file_uploader("Reviews (CSV with a column `text`)", type="csv")
    backlog_file = st.file_uploader("Backlog (CSV with `id` and `story`)", type="csv")
    run = st.button("Analyse feedback", type="primary", width="stretch")


def end_page():
    """Close the page with the note on the sample data."""
    if not reviews_file:
        st.divider()
        st.caption("The sample datasets contain synthetic reviews of a maths learning app, created for this demo.")
    st.stop()


if run:
    try:
        if provider == "groq" and config.HOSTED and not key:
            raise ValueError("please enter your Groq API key first.")
        reviews, backlog = load_reviews(reviews_file or config.SAMPLES[sample]), load_backlog(backlog_file)
        if not reviews:
            raise ValueError("The file contains no reviews.")
        graph = build_graph(get_model(provider, key))
        thread = {"configurable": {"thread_id": str(uuid.uuid4())}}
        with st.spinner(f"Reading {len(reviews)} reviews"):
            graph.invoke({"reviews": reviews, "backlog": backlog}, thread)
        st.session_state.update(graph=graph, thread=thread, provider=provider,
                                labels=None if reviews_file else load_labels(config.SAMPLES[sample]))
        for key in ("approved", "links"):
            st.session_state.pop(key, None)
    except Exception as error:  # show the reason instead of a stack trace
        st.error(f"The analysis stopped: {error}")
        if provider != "rules" and not config.HOSTED:
            st.caption("Check that Ollama is running (`ollama serve`) or that GROQ_API_KEY is set in `.env`.")
        end_page()

if "graph" not in st.session_state:
    end_page()

state = st.session_state.graph.get_state(st.session_state.thread).values
classified, themes, stories = state["classified"], state["themes"], state["stories"]
texts = {r["id"]: r["text"] for r in classified}
label = lambda name: name.replace("_", " ").capitalize()  # noqa: E731

cols = st.columns(4)
cols[0].metric("Reviews", len(classified))
cols[1].metric("Needs found", len(themes))
cols[2].metric("Already in backlog", sum(t["covered"] for t in themes))
cols[3].metric("New drafts", len(stories))

st.subheader("What users need")
st.dataframe(pd.DataFrame([{
    "Theme": label(t["theme"]), "Score": t["score"], "Reviews": t["count"], "Severity": t["severity"],
    "Backlog": f"Covered by {t['match_id']}" if t["covered"] else "New",
} for t in themes]), hide_index=True, width="stretch")
st.caption("Score = number of reviews × average severity (1 to 3). Praise does not count as a need. "
           f"A theme needs at least {config.MIN_REVIEWS_PER_THEME} reviews.")
labels = st.session_state.labels
if labels:
    hits = sum(set(r["themes"]) == labels[r["id"]] for r in classified)
    st.info(f"Check: {hits} of {len(classified)} reviews got exactly the themes of their label. "
            "Try another sample dataset to see where the classifier fails.")
unclear = [r["id"] for r in classified if r["unclear"]]
if unclear:
    st.warning("The model gave no usable answer for these reviews, please read them yourself: " + ", ".join(unclear))

with st.expander("All reviews and how they were sorted"):
    st.dataframe(pd.DataFrame([{"Id": r["id"], "Review": r["text"], "Themes": ", ".join(map(label, r["themes"])),
                                **({"Label": ", ".join(map(label, sorted(labels[r["id"]])))} if labels else {}),
                                "Sentiment": r["sentiment"], "Severity": r["severity"]} for r in classified]),
                 hide_index=True, width="stretch")

if "approved" not in st.session_state:
    st.subheader("Your decision")
    if not stories:
        st.write("No new needs. Everything is already in the backlog." if themes else
                 f"No theme was found in at least {config.MIN_REVIEWS_PER_THEME} reviews. Please read the reviews yourself, see the list above.")
        end_page()
    if st.session_state.provider == "rules":
        st.caption("The baseline uses prepared story templates. Choose a model to get stories written from the reviews.")
    with st.form("decisions"):
        decisions = {}
        for t in [t for t in themes if t["theme"] in stories]:
            name, s = t["theme"], stories[t["theme"]]
            with st.container(border=True):
                st.markdown(f"**{label(name)}** · score {t['score']} · {t['count']} reviews")
                for problem in state["problems"].get(name, []):
                    st.warning(f"Needs your edit: {problem}")
                title = st.text_input("Title", s["title"], key=f"t_{name}")
                story = st.text_area("Story", s["story"], key=f"s_{name}", height=80)
                criteria = st.text_area("Acceptance criteria, one per line", "\n".join(s["acceptance_criteria"]),
                                        key=f"c_{name}", height=110)
                with st.expander("Evidence"):
                    for i in t["review_ids"]:
                        st.text(f"{i}: {texts[i]}")
                choice = st.radio("Decision", ["reject", "approve"], horizontal=True, key=f"d_{name}",
                                  format_func=str.capitalize)
                decisions[name] = {"decision": choice, "edits": {
                    "title": title.strip(), "story": story.strip(),
                    "acceptance_criteria": [c.strip() for c in criteria.splitlines() if c.strip()]}}
        if st.form_submit_button("Save decisions", type="primary"):
            result = st.session_state.graph.invoke(Command(resume=decisions), st.session_state.thread)
            st.session_state.approved = result["approved"]
            st.rerun()
else:
    approved = st.session_state.approved
    st.subheader(f"Approved: {len(approved)}")
    st.markdown(to_markdown(approved))
    if approved:
        st.download_button("Download as Markdown", to_markdown(approved), "backlog_items.md", type="primary")
        if config.HOSTED:  # the demo has no token, issues are created from your own copy
            end_page()
        with st.expander("Create GitHub issues"):
            repo = st.text_input("Repository (owner/name)")
            st.caption("Uses GITHUB_TOKEN from your `.env`. Issues contain review ids, not the review texts.")
            sure = st.checkbox(f"Create {len(approved)} issues in this repository")
            if st.button("Create issues", disabled=not (sure and repo) or "links" in st.session_state):
                token = os.getenv("GITHUB_TOKEN")
                if not token:
                    st.error("GITHUB_TOKEN is missing in `.env`.")
                else:
                    try:
                        st.session_state.links = create_issues(approved, repo, token)
                    except Exception as error:
                        st.error(f"GitHub refused: {error}. Check the repository for issues that were already created.")
            for link in st.session_state.get("links", []):
                st.write(link)

end_page()
