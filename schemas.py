"""Pydantic models for every structured output in the pipeline."""

from typing import Literal

from pydantic import BaseModel, Field

Score = Literal[1, 2, 3, 4, 5]


class Ticket(BaseModel):
    id: str
    customer_name: str
    plan: Literal["Free", "Team", "Business", "Enterprise"]
    category: str
    subject: str
    body: str


class TicketBatch(BaseModel):
    tickets: list[Ticket]


class Reply(BaseModel):
    ticket_id: str
    variant: str  # which agent persona produced it (hidden from graders)
    text: str


class AgentReply(BaseModel):
    reply: str


class DimensionGrade(BaseModel):
    # Reasoning comes before the score so the model justifies, then commits.
    reasoning: str = Field(description="1-3 sentences citing specific parts of the reply and rubric.")
    score: Score


class Grade(BaseModel):
    accuracy: DimensionGrade
    tone: DimensionGrade
    policy: DimensionGrade


class PairwiseVerdict(BaseModel):
    reasoning: str
    winner: Literal["A", "B", "tie"]
