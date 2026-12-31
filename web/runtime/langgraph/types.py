from dataclasses import dataclass
from typing import Any


@dataclass
class Command:
    """Carries the decision with which a paused workflow continues."""

    resume: Any = None


class Paused(Exception):
    """Raised by `interrupt` until a decision is available."""


_answers: list = []


def interrupt(value):
    if not _answers:
        raise Paused(value)
    return _answers.pop()
