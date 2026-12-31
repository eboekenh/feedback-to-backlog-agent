"""Central settings. Change values here, not in the other files."""
import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

ROOT = Path(__file__).parent
SAMPLE_REVIEWS = ROOT / "data" / "sample_reviews.csv"
SAMPLES = {  # synthetic datasets for the demo, all with labels
    "Mixed reviews": SAMPLE_REVIEWS,
    "After an update": ROOT / "data" / "reviews_after_update.csv",
    "Hard cases": ROOT / "data" / "reviews_hard_cases.csv",
}
BACKLOG = ROOT / "data" / "backlog.csv"
OUTPUT_DIR = ROOT / "outputs"

# The public demo on Streamlit Community Cloud lives under /mount/src. It has no Ollama and no keys.
# In the browser demo Python itself runs on the computer of the visitor, see web/build.py.
BROWSER = sys.platform == "emscripten"
HOSTED = BROWSER or os.getenv("HOSTED_DEMO") == "1" or str(ROOT).startswith("/mount/src")

# "rules" needs no model and no key, "ollama" runs locally, "groq" is hosted.
PROVIDER = os.getenv("PROVIDER", "rules")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

MIN_REVIEWS_PER_THEME = 2     # one single voice does not become a story
MATCH_THRESHOLD = 0.30        # similarity from which a need counts as already in the backlog
MAX_REVISIONS = 2             # how often a weak story goes back to the writer
MAX_REVIEW_CHARS = 1500
