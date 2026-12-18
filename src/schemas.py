"""Data shapes. The model has to answer in these shapes, otherwise the answer is refused."""
from typing import Literal

from pydantic import BaseModel, Field

Theme = Literal[
    "answer_checking", "help_quality", "input_usability", "progress_saving", "privacy_account",
    "mobile_layout", "motivation", "language_level", "teacher_control", "price_ads", "other",
]


class Classification(BaseModel):
    """What one review is about."""

    themes: list[Theme] = Field(min_length=1, max_length=3, description="1 to 3 themes, most important first")
    sentiment: Literal["positive", "neutral", "negative"]
    severity: int = Field(ge=1, le=3, description="1 nice to have, 2 disturbs learning, 3 blocks learning")


class Story(BaseModel):
    """One backlog item."""

    title: str
    story: str = Field(description="As a <role>, I want <goal>, so that <benefit>.")
    acceptance_criteria: list[str] = Field(description="2 to 4 criteria, each: Given ..., when ..., then ...")
