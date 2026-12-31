# ADR 0001: Run the public demo in the browser

- **Status:** accepted
- **Date:** 2026-12-31
- **Decision maker:** Ecem Bökenheide

## Context and problem statement

The demo ran on Streamlit Community Cloud. Apps without traffic for 12 hours [go to sleep there](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app), and the demo kept falling asleep. A visitor then saw a sleeping page and had to wake the app first. For a portfolio link that is opened rarely, this was the normal case and not the exception.

How can the demo stay available without a paid server and without rewriting the app?

## Decision drivers

- The demo opens at any time without a wake-up step
- The Python code and the Streamlit interface stay the same
- No running costs and no API key of mine on a public page
- Uploaded feedback should not leave the computer of the visitor without a clear notice

## Considered options

| Option | Available at any time | Keeps the interface | Trade-off |
| --- | --- | --- | --- |
| Streamlit Community Cloud | No, sleeps after 12 hours | Yes | No change needed |
| Flask on a free Render service | No, [spins down after 15 minutes](https://render.com/docs/free) | No | New frontend |
| Flask on Vercel Functions | Yes | No | New frontend, workflow state needs external storage |
| **stlite on Netlify** | **Yes** | **Yes** | Slow first load, limited packages |

## Decision

The demo is a static page on Netlify. [stlite](https://github.com/whitphx/stlite) runs Streamlit and Python in the browser on Pyodide, which is CPython compiled to WebAssembly. `web/build.py` packs `app.py`, `src/` and the sample data into one page.

LangGraph cannot be installed there, because Pyodide does not provide its dependencies `ormsgpack` and `uuid-utils`. The browser version therefore uses a small stand-in in `web/runtime/langgraph`. It covers nodes, edges, the revision loop and the pause for the product owner. `langchain-groq` has the same problem, so `web/runtime/langchain_groq.py` sends the same request straight from the browser to Groq, with the key of the visitor. The steps in `src/` are the same files in both versions.

## Consequences

**Good**

- No server that can fall asleep
- Uploaded files are processed in the browser. Only if the visitor chooses Groq are the reviews sent there
- The app and its interface did not have to be rewritten

**Bad**

- The start takes about 20 seconds in a desktop test, because Python is loaded first
- The page depends on the jsDelivr CDN; the stlite version is pinned
- Ollama is not available in the demo, as before
- The free Groq plan limits requests per minute, so a run with a model takes minutes
- The two stand-ins have to be kept in step with the original packages

**Confirmation:** `tests/test_browser_demo.py` runs all sample datasets with LangGraph and with the stand-in and compares the results. It also compares the request to Groq with the one from `langchain-groq`.
