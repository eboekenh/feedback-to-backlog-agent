"""Small stand-in for langchain-groq in the browser demo, which Pyodide cannot install.

It sends the same request as `ChatGroq.with_structured_output`, straight from the browser of the visitor to Groq.
The key stays in memory and is sent to Groq only.
"""
import json
import re

URL = "https://api.groq.com/openai/v1/chat/completions"
MAX_WAIT = 60


class GroqError(RuntimeError):
    """Groq refused the request, for example because the key is wrong."""


def post(headers: dict, body: str) -> tuple[int, str]:
    """Send one request. The page stays responsive if the browser can suspend Python, otherwise it waits."""
    from pyodide.ffi import can_run_sync, run_sync

    if can_run_sync():
        from pyodide.http import pyfetch

        async def send():
            response = await pyfetch(URL, method="POST", headers=headers, body=body)
            return response.status, await response.text()

        return run_sync(send())
    from js import XMLHttpRequest

    request = XMLHttpRequest.new()
    request.open("POST", URL, False)
    for name, value in headers.items():
        request.setRequestHeader(name, value)
    request.send(body)
    return request.status, request.responseText


def pause(seconds: float) -> None:
    import asyncio
    import time

    from pyodide.ffi import can_run_sync, run_sync

    run_sync(asyncio.sleep(seconds)) if can_run_sync() else time.sleep(seconds)


def waiting_time(message: str) -> float:
    """Groq writes the waiting time into its message: "Please try again in 1m2.5s"."""
    found = re.search(r"try again in (?:(\d+)m(?!s))?(?:([\d.]+)s)?", message)
    seconds = int(found[1] or 0) * 60 + float(found[2] or 0) if found else 0
    return seconds + 0.5 if seconds else 7


class ChatGroq:
    def __init__(self, model: str, temperature: float = 0, api_key: str = "", max_retries: int = 2):
        self.model, self.temperature, self.api_key, self.max_retries = model, temperature, api_key, max_retries

    def with_structured_output(self, schema):
        return Structured(self, schema)


class Structured:
    def __init__(self, chat: ChatGroq, schema):
        self.chat, self.schema = chat, schema

    def request(self, prompt: str) -> dict:
        parameters = self.schema.model_json_schema()
        name, description = parameters.pop("title"), parameters.pop("description", "")
        for field in parameters["properties"].values():
            field.pop("title", None)
        return {"model": self.chat.model, "temperature": self.chat.temperature or 1e-8,
                "messages": [{"role": "user", "content": prompt}],
                "tools": [{"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}],
                "tool_choice": {"type": "function", "function": {"name": name}}}

    def invoke(self, prompt: str):
        headers = {"Authorization": f"Bearer {self.chat.api_key}", "Content-Type": "application/json"}
        body = json.dumps(self.request(prompt))
        for attempt in range(self.chat.max_retries + 1):
            status, text = post(headers, body)
            if status == 200:
                calls = json.loads(text)["choices"][0]["message"].get("tool_calls")
                return self.schema.model_validate_json(calls[0]["function"]["arguments"]) if calls else None
            try:
                error = json.loads(text)["error"]
            except (ValueError, KeyError, TypeError):
                error = {}
            message = error.get("message", f"status {status}")
            wait = waiting_time(message)
            if error.get("code") == "tool_use_failed":  # the model answered in the wrong shape
                raise ValueError(message)
            if not (status == 429 or status >= 500) or wait > MAX_WAIT or attempt == self.chat.max_retries:
                raise GroqError(message)
            pause(wait)
