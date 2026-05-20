"""
shared.py
---------
Shared utilities for Project 3:
- data loading
- output paths
- OpenAI LLM helper
"""

from pathlib import Path
import json
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "output"
FINAL_DIR = OUT_DIR / "final"
INTERMEDIATE_DIR = OUT_DIR / "intermediate"

DATA_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)
FINAL_DIR.mkdir(exist_ok=True)
INTERMEDIATE_DIR.mkdir(exist_ok=True)

DATA_PATH = DATA_DIR / "papers_disruption.csv"

client = OpenAI()


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Missing data file: {DATA_PATH}\n"
            "Run fetch_disruption_data.py first."
        )

    print("Loading data...")
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded {len(df):,} papers\n")
    return df


df = load_data()


def llm(system: str, user: str, model: str = "gpt-4o-mini", temperature: float = 0) -> str:
    """Simple single-turn LLM call."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=temperature,
    )
    return response.choices[0].message.content.strip()


def safe_json_loads(text: str, fallback: dict) -> dict:
    """Parse JSON from LLM output, with fallback."""
    try:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("```")[1]
            if cleaned.startswith("json"):
                cleaned = cleaned[4:]
        return json.loads(cleaned)
    except Exception:
        return fallback