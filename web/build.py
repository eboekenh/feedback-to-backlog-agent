"""Build the browser demo: the same Streamlit app, run by stlite (Streamlit on Pyodide) without a server.

python web/build.py   ->   web/dist/index.html
"""
import json
from pathlib import Path

WEB = Path(__file__).parent
ROOT = WEB.parent
CDN = "https://cdn.jsdelivr.net/npm/@stlite/browser@1.16.0/build"

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Feedback to Backlog</title>
<meta name="description" content="Turns user feedback into backlog drafts. The product owner decides what goes in.">
<link rel="stylesheet" href="%(cdn)s/stlite.css">
<style>
#start{position:fixed;inset:0;z-index:9;display:grid;place-content:center;gap:8px;padding:24px;text-align:center;
background:#fff;color:#2d2a26;font:17px/1.5 system-ui,sans-serif}
#start b{font-size:28px}#start p{margin:0;max-width:34em}
</style>
</head>
<body>
<div id="start" role="status"><b>Feedback to Backlog</b><p>Starting Python in your browser. The first visit takes about 20 seconds.</p></div>
<div id="root"></div>
<noscript>This demo needs JavaScript.</noscript>
<script type="module">
import { mount } from "%(cdn)s/stlite.js";
mount({ requirements: ["pandas", "scikit-learn", "pydantic"], entrypoint: "app.py", files: %(files)s },
      document.getElementById("root"));
const start = document.getElementById("start");
const timer = setInterval(() => {
  if (document.querySelector('[data-testid="stSidebar"], [data-testid="stHeading"]')) { start.remove(); clearInterval(timer); }
}, 300);
setTimeout(() => { if (start.isConnected) start.querySelector("p").textContent =
  "This is taking longer than usual. Please check your connection or reload the page."; }, 90000);
</script>
</body>
</html>
"""


def collect() -> dict[str, str]:
    """All files the app needs, by their path inside the browser."""
    paths = [ROOT / "app.py", ROOT / "config.py", *sorted((ROOT / "src").glob("*.py")), *sorted((ROOT / "data").glob("*.csv"))]
    files = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in paths}
    runtime = WEB / "runtime"
    files |= {p.relative_to(runtime).as_posix(): p.read_text(encoding="utf-8") for p in sorted(runtime.rglob("*.py"))}
    config = ROOT / ".streamlit" / "config.toml"
    if config.exists():
        files[".streamlit/config.toml"] = config.read_text(encoding="utf-8")
    return files


def build() -> Path:
    out = WEB / "dist" / "index.html"
    out.parent.mkdir(exist_ok=True)
    files = json.dumps(collect(), ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    out.write_text(PAGE % {"cdn": CDN, "files": files}, encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build())
