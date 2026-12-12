"""Shared settings and paths."""

import os
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
DATA.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

KB_PATH = DATA / "knowledge_base.md"
TICKETS_PATH = DATA / "tickets.jsonl"
REPLIES_PATH = DATA / "replies.jsonl"
JUDGE_GRADES_PATH = DATA / "judge_grades.jsonl"
HUMAN_GRADES_PATH = DATA / "human_grades.csv"
CALIBRATION_EXAMPLES_PATH = DATA / "calibration_examples.jsonl"

# Same Gemini model for agent and judge by default; override with env vars.
AGENT_MODEL = os.getenv("AGENT_MODEL", "gemini-3.8-flash")
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "gemini-3.8-flash")
# Gemini "thinking level": low | medium | high
AGENT_EFFORT = os.getenv("AGENT_EFFORT", "low")
JUDGE_EFFORT = os.getenv("JUDGE_EFFORT", "medium")

MAX_WORKERS = int(os.getenv("MAX_WORKERS", "4"))

DIMENSIONS = ("accuracy", "tone", "policy")
