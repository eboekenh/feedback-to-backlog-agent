"""Interface language: English is the source text, German comes from the table below."""
import streamlit as st

GERMAN = {
    "Turns user feedback into backlog drafts. You decide what goes into the backlog.":
        "Macht aus Rückmeldungen Entwürfe für das Backlog. Was ins Backlog kommt, entscheidest du.",
    "Setup":
        "Einstellungen",
    "Classifier and writer":
        "Auswertung und Texte",
    "Keyword baseline (no model)":
        "Stichwortsuche (ohne Modell)",
    "Ollama (local)":
        "Ollama (lokal)",
    "Language model (Groq)":
        "Sprachmodell (Groq)",
    "Reviews are sent to Groq. Use Ollama on your own computer for feedback that must stay private.":
        "Die Bewertungen werden an Groq gesendet. Nutze Ollama auf deinem eigenen Computer, wenn sie vertraulich bleiben müssen.",
    "Your Groq API key":
        "Dein Groq API Schlüssel",
    "Used for this session only and not saved. [Get a key](https://console.groq.com/keys)":
        "Gilt nur für diese Sitzung und wird nicht gespeichert. [Schlüssel erstellen](https://console.groq.com/keys)",
    "Public demo: please do not upload real user feedback here.":
        "Öffentliche Demo: Bitte lade hier keine echten Rückmeldungen hoch.",
    "Reviews (CSV with a column `text`)":
        "Bewertungen (CSV mit der Spalte `text`)",
    "Backlog (CSV with `id` and `story`)":
        "Backlog (CSV mit `id` und `story`)",
    "Analyse feedback":
        "Rückmeldungen auswerten",
    "Sample dataset: 36 synthetic reviews of a maths learning app, created for this demo.":
        "Beispieldatensatz: 36 synthetische Bewertungen einer Mathe App, für diese Demo erstellt.",
    "please enter your Groq API key first.":
        "Bitte gib zuerst deinen Groq API Schlüssel ein.",
    "The file contains no reviews.":
        "Die Datei enthält keine Bewertungen.",
    "Reading {n} reviews":
        "{n} Bewertungen werden gelesen",
    "The analysis stopped: {error}":
        "Die Auswertung wurde abgebrochen: {error}",
    "Check that Ollama is running (`ollama serve`) or that GROQ_API_KEY is set in `.env`.":
        "Prüfe, ob Ollama läuft (`ollama serve`) oder ob GROQ_API_KEY in `.env` steht.",
    "Reviews":
        "Bewertungen",
    "Needs found":
        "Gefundene Bedürfnisse",
    "Already in backlog":
        "Schon im Backlog",
    "New drafts":
        "Neue Entwürfe",
    "What users need":
        "Was die Nutzer brauchen",
    "Theme":
        "Thema",
    "Score":
        "Punkte",
    "Severity":
        "Schwere",
    "Covered by {id}":
        "Enthalten in {id}",
    "New":
        "Neu",
    "Score = number of reviews × average severity (1 to 3). Praise does not count as a need. A theme needs at least {n} reviews.":
        "Punkte = Zahl der Bewertungen × durchschnittliche Schwere (1 bis 3). Lob zählt nicht als Bedürfnis. Ein Thema braucht mindestens {n} Bewertungen.",
    "The model gave no usable answer for these reviews, please read them yourself: ":
        "Für diese Bewertungen gab das Modell keine brauchbare Antwort, bitte lies sie selbst: ",
    "All reviews and how they were sorted":
        "Alle Bewertungen und ihre Zuordnung",
    "Review":
        "Bewertung",
    "Themes":
        "Themen",
    "Sentiment":
        "Stimmung",
    "positive":
        "positiv",
    "negative":
        "negativ",
    "neutral":
        "neutral",
    "Your decision":
        "Deine Entscheidung",
    "No new needs. Everything is already in the backlog.":
        "Keine neuen Bedürfnisse. Alles steht schon im Backlog.",
    "The baseline uses prepared story templates. Choose a model to get stories written from the reviews.":
        "Die Stichwortsuche nutzt fertige Vorlagen auf Englisch. Mit einem Modell entstehen die Stories aus den Bewertungen.",
    "**{theme}** · score {score} · {n} reviews":
        "**{theme}** · {score} Punkte · {n} Bewertungen",
    "Needs your edit: {problem}":
        "Bitte überarbeiten: {problem}",
    "title is missing":
        "Der Titel fehlt",
    "story must follow: As a ..., I want ..., so that ...":
        "Die Story braucht die Form: As a ..., I want ..., so that ...",
    "2 to 4 acceptance criteria are needed":
        "Es müssen 2 bis 4 Akzeptanzkriterien sein",
    "every criterion must follow: Given ..., when ..., then ...":
        "Jedes Kriterium braucht die Form: Given ..., when ..., then ...",
    "Title":
        "Titel",
    "Story":
        "Story",
    "Acceptance criteria, one per line":
        "Akzeptanzkriterien, eins pro Zeile",
    "Evidence":
        "Belege",
    "Decision":
        "Entscheidung",
    "Reject":
        "Ablehnen",
    "Approve":
        "Übernehmen",
    "Save decisions":
        "Entscheidungen speichern",
    "Approved: {n}":
        "Übernommen: {n}",
    "Download as Markdown":
        "Als Markdown herunterladen",
    "Create GitHub issues":
        "GitHub Issues anlegen",
    "Repository (owner/name)":
        "Repository (owner/name)",
    "Uses GITHUB_TOKEN from your `.env`. Issues contain review ids, not the review texts.":
        "Nutzt GITHUB_TOKEN aus deiner `.env`. Die Issues enthalten nur die Ids der Bewertungen, nicht die Texte.",
    "Create {n} issues in this repository":
        "{n} Issues in diesem Repository anlegen",
    "Create issues":
        "Issues anlegen",
    "GITHUB_TOKEN is missing in `.env`.":
        "GITHUB_TOKEN fehlt in `.env`.",
    "GitHub refused: {error}. Check the repository for issues that were already created.":
        "GitHub hat abgelehnt: {error}. Prüfe im Repository, ob schon Issues angelegt wurden.",
    "Answer checking":
        "Antworten prüfen",
    "Help quality":
        "Qualität der Hilfe",
    "Input usability":
        "Eingabe",
    "Progress saving":
        "Fortschritt speichern",
    "Privacy account":
        "Datenschutz und Konto",
    "Mobile layout":
        "Ansicht auf dem Handy",
    "Motivation":
        "Motivation",
    "Language level":
        "Sprachniveau",
    "Teacher control":
        "Steuerung durch Lehrkräfte",
    "Price ads":
        "Preis und Werbung",
    "Other":
        "Sonstiges",
}


def choose_language(place=st) -> None:
    """Show the language switch. It starts in German for German browsers."""
    if "language_choice" not in st.session_state:
        locale = getattr(getattr(st, "context", None), "locale", None) or ""
        first = "Deutsch" if locale.lower().startswith("de") else "English"
        st.session_state.language_choice = st.session_state.get("language", first)
    # The widget key is dropped when a visitor changes the page, "language" stays.
    st.session_state.language = place.radio(
        "Language / Sprache", ["English", "Deutsch"], horizontal=True, key="language_choice"
    )


def is_german() -> bool:
    return st.session_state.get("language") == "Deutsch"


def t(text: str, **values) -> str:
    """Translate one interface text and fill in its values."""
    text = GERMAN.get(text, text) if is_german() else text
    return text.format(**values) if values else text
