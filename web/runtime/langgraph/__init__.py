"""Small stand-in for LangGraph in the browser demo.

LangGraph depends on ormsgpack and uuid-utils, which Pyodide does not provide. This package offers only
what `src/graph.py` and `app.py` use: nodes, edges, one conditional edge, and a pause for the product owner.
The steps themselves are the same files as in the server version.
"""
