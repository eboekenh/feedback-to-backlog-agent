# Project report: Feedback to Backlog Agent

Ecem Bökenheide, December 2026, version 0.1

1. [The idea in one minute](#1-the-idea-in-one-minute)
2. [Architecture](#2-architecture)
3. [The steps and their files](#3-the-steps-and-their-files)
4. [Concepts in plain words](#4-concepts-in-plain-words)
5. [Data](#5-data)
6. [Evaluation](#6-evaluation)
7. [Decisions](#7-decisions)
8. [Limitations](#8-limitations)
9. [Next steps](#9-next-steps)

## 1. The idea in one minute

Imagine a post room. Letters arrive in a pile. One person removes the sender addresses, one sorts the letters by topic, one counts which pile matters most, one checks whether somebody is already working on it, and one writes a short proposal. A strict colleague sends bad proposals back. At the end the manager signs, or does not.

This project is that post room for user feedback. The manager is the product owner.

## 2. Architecture

| Layer | Technology | File |
| --- | --- | --- |
| Interface | Streamlit | `app.py` |
| Workflow | LangGraph | `src/graph.py` |
| Language model | Ollama (local) or Groq (hosted), optional | `src/llm.py` |
| Answer shapes | Pydantic | `src/schemas.py` |
| Backlog comparison | scikit-learn, TF-IDF | `src/backlog_matcher.py` |
| Public demo | stlite (Streamlit on Pyodide), static page on Netlify | `web/build.py` |
| Evaluation | Python script with labelled reviews | `evals/run_evals.py` |

**Is it an agent?** It is an agentic workflow. The order of the steps is fixed. The part that decides by itself is the loop: the quality check judges a draft and sends it back with the reasons. A free agent that chooses its own steps would be harder to test and is not needed here.

## 3. The steps and their files

| Step | File | Input → output | Detail |
| --- | --- | --- | --- |
| 1. Clean | `src/cleaning.py` | CSV → reviews | Replaces email, phone, links and user names. Drops empty and duplicate texts. |
| 2. Classify | `src/classifier.py` | Review → themes, sentiment, severity | The model must choose from 11 fixed themes. An unusable answer is retried once, then marked for a person. |
| 3. Prioritise | `src/prioritizer.py` | Reviews → ranked needs | Score = number of reviews × average severity. At least 2 reviews per need. |
| 4. Compare | `src/backlog_matcher.py` | Need → existing story or "new" | From a similarity of 0.30 the need counts as covered. |
| 5. Write | `src/story_writer.py` | Need and reviews → story | Title, story and 2 to 4 acceptance criteria. |
| 6. Check | `src/story_writer.py` | Story → list of problems | Checks format, Given/When/Then and vague words. At most 2 revisions. |
| 7. Decide | `src/graph.py`, `app.py` | Drafts → decisions | The workflow pauses. The product owner edits, approves or rejects. |
| 8. Export | `src/exporter.py` | Approved → Markdown or GitHub issues | Contains review ids as evidence, not the texts. |

**Example.** Reviews S10, S25 and S34 say that the German in the tasks is too difficult. The theme is `language_level`, the score is 3 × 1.33 = 4.0. No existing story is similar, so the agent drafts "Offer key words in a second language". The product owner approves, changes or rejects it.

## 4. Concepts in plain words

- **State:** the folder that travels from desk to desk. Every step reads it and adds a page.
- **Node and edge:** a desk, and the path to the next desk.
- **Conditional edge:** "If the proposal is weak, go back to the writer, otherwise to the manager."
- **Interrupt:** the workflow stops and waits for a person. It continues at the same place.
- **Structured output:** the model fills in a form instead of writing free text. Wrong values are refused.
- **TF-IDF:** compares texts by their words. Rare words count more than common ones.
- **Prompt injection:** a review that contains instructions for the model. Review S27 tries this. Reviews are marked as data, the model can only choose from the list, and it has no tools. This lowers the risk but does not remove it.
- **Baseline:** the simplest version that could work. A model is only worth its cost if it beats this version.

## 5. Data

| File | Content |
| --- | --- |
| `data/sample_reviews.csv` | 36 **synthetic** reviews in German, Turkish and English with hand written labels: 12 for development, 24 for testing |
| `data/reviews_after_update.csv` | 14 synthetic reviews: many people report the same problem |
| `data/reviews_hard_cases.csv` | 14 synthetic reviews: irony, three languages, mixed topics, an attack |
| `data/backlog.csv` | The 8 user stories of my project Mathe 6 Detektivbuch |

The product has no public users yet, so there was no feedback to analyse. Synthetic reviews are good enough to test the software and not good enough to make product decisions. The difficult cases are there on purpose: irony (S15), very short texts (S16), two topics in one review (S23, S28), another language (S19) and an attack (S27).

## 6. Evaluation

### Classification

`python evals/run_evals.py --provider rules`

| Keyword baseline | Development (12) | Test (24) |
| --- | ---: | ---: |
| Theme precision | 0.93 | 0.38 |
| Theme recall | 1.00 | 0.38 |
| Theme F1 | 0.96 | 0.38 |
| Sentiment accuracy | 0.67 | 0.50 |
| Severity accuracy | 0.42 | 0.38 |

The keywords were not changed after the test run. Typical mistakes:

| Review | Mistake | Reason |
| --- | --- | --- |
| S15 "Na toll, schon wieder bei null anfangen." | No theme found | Irony, and no keyword for lost progress |
| S19 (Turkish) | No theme found | Keywords are German |
| S28 "danebentippe" | `help_quality` | Contains "tipp", which is the German word for hint |
| S31 "will gar nicht aufhören" | Praise counted as a complaint | "nicht" is on the list of negative words |

### Language model

**Not measured yet.** The code for Ollama and Groq is in place and tested with a simulated model only. Before a model is recommended, the same script has to run with `--provider ollama`, and the result belongs in this table.

### Backlog comparison

10 of 10 needs were matched as expected. This number is too friendly: I wrote the needs myself, and some use the same words as the stories. A backlog with other wording will give lower values, so the threshold has to be checked for every product.

### Automated tests

31 tests cover every step, the revision loop, the pause before approval, the export, complete runs through the interface, and the comparison of the browser version with LangGraph.

## 7. Decisions

| Decision | Alternative | Reason |
| --- | --- | --- |
| Priority is arithmetic | Let the model rank | A product owner must be able to explain the order |
| Fixed list of themes | Free themes | Can be measured; the price is that new topics land in "other" |
| TF-IDF | Embeddings and a vector database | 8 stories do not need a database. Worth it for a large backlog in several languages |
| "Reject" is the default | "Approve" is the default | An unread draft must not enter the backlog |
| Local model as first choice | Hosted model | Feedback can contain personal details |
| Demo runs in the browser | Hosted Streamlit app | The hosted app kept falling asleep, see [ADR 0001](adr/0001-run-the-demo-in-the-browser.md) |
| Keyword baseline included | Model only | Runs without a key and shows what the model has to beat |

## 8. Limitations

- The reviews are synthetic, few, and written and labelled in the same project.
- The model version has not been evaluated.
- Names inside a text are not removed, only contact data.
- The baseline uses prepared story templates. Only the model version writes stories from the reviews.
- The quality check tests the form of a story, not whether the story is a good idea.
- Many reviews do not mean many users. Loud groups can dominate the score.

## 9. Next steps

1. Measure a local model on the same 24 reviews.
2. Collect feedback from 5 to 8 real testers and label it.
3. Compare: which drafts were approved, changed or rejected, and why?

The full backlog is in [PRODUCT.md](PRODUCT.md).
