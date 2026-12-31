# 🗂️ Feedback to Backlog Agent

**Turns user feedback into backlog drafts. The product owner decides what goes in.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-workflow-1C3C3C)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)
![License: PolyForm Noncommercial](https://img.shields.io/badge/license-PolyForm%20Noncommercial-a96e27)

**▶ Live demo:** [feedback-to-backlog.netlify.app](https://feedback-to-backlog.netlify.app/) with three synthetic sample datasets. It runs in your browser and needs no key. The first start takes about 20 seconds. The demo shows the keyword baseline; language models need the local version.

![Overview](docs/screenshots/overview.png)

## Why I built it

I build small maths learning tools and work on them like a product owner, with user stories and acceptance criteria. Feedback is the hard part: it is written in several languages, one message mixes two topics, and it is easy to write a story for something that is already in the backlog.

This project tests one question: **how much of the way from feedback to backlog can an agent do, and where must a person decide?**

## How it works

```mermaid
flowchart TD
    A[Reviews CSV] --> B[Remove contact data]
    B --> C[Classify]
    C --> D[Prioritise]
    D --> E[Compare with backlog]
    E --> F[Write story]
    F --> G{Quality check}
    G -- weak, max. 2 times --> F
    G -- ok --> H[Product owner decides]
    H -- approved --> I[Markdown or GitHub issues]
```

| Step | Done by | Why |
| --- | --- | --- |
| Classify, write story | Language model | Needs language understanding |
| Prioritise, compare, quality check | Plain code | Must be explainable and repeatable |
| Approve | Person | Responsibility cannot be delegated |

## Results so far

Classification on 24 held-out reviews, labelled by hand:

| Version | Theme F1 | Sentiment accuracy | Severity accuracy |
| --- | ---: | ---: | ---: |
| Keyword baseline | 0.38 | 0.50 | 0.38 |
| Language model | not measured yet | not measured yet | not measured yet |

On the 12 reviews used to write the keywords, the baseline reaches 0.96. The drop to 0.38 shows why a held-out test set matters, and it is the number a model has to beat.

**The sample reviews are synthetic data, created for this demo.** They test the software and say nothing about what real users want. Details: [project report](docs/PROJECT_REPORT.md).

## Try the sample datasets

| Dataset | Reviews | What it shows | Reviews with exactly the labelled themes |
| --- | ---: | --- | ---: |
| Mixed reviews | 36 | A normal mix of praise and problems | 19 |
| After an update | 14 | Many voices about the same problem | 13 |
| Hard cases | 14 | Irony, three languages, two topics in one review, a manipulation attempt | 2 |

The keyword baseline does well when people use the expected words and fails when they do not. That is the gap a language model has to close.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

It starts with the keyword baseline, so no key or model is needed. For a local model:

```bash
ollama pull llama3.2:3b
cp .env.example .env             # then set PROVIDER=ollama
python evals/run_evals.py --provider ollama
```

Tests: `PROVIDER=rules pytest -q`

Browser version: `python web/build.py` writes `web/dist/index.html`.

## Use your own feedback

Upload a CSV with a column `text`. Upload your backlog as a CSV with `id` and `story`. Keep real reviews in `data/private/`, which Git ignores. The themes in `src/themes.py` are written for a maths app; change them for another product.

## Documents

- [Project report](docs/PROJECT_REPORT.md): how it is built, step by step
- [ADR 0001](docs/adr/0001-run-the-demo-in-the-browser.md): why the demo moved from Streamlit Cloud to the browser
- [Product scope](docs/PRODUCT.md): users, stories, acceptance criteria, backlog

## License

Free for personal use. Commercial use requires permission. [PolyForm Noncommercial License 1.0.0](LICENSE)
