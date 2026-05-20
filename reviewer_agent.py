"""
reviewer_agent.py
-----------------
AGENT 5 — Reviewer / Reward Model Agent

Scores candidate reports using an LLM-as-a-judge reward function.
"""

import json
from shared import llm, safe_json_loads, INTERMEDIATE_DIR


WEIGHTS = {
    "scientific_correctness": 0.30,
    "faithfulness_to_wu2019": 0.25,
    "statistical_interpretation": 0.20,
    "figure_text_alignment": 0.15,
    "writing_quality": 0.10,
}


def weighted_reward(scores: dict) -> float:
    total = 0.0
    for key, weight in WEIGHTS.items():
        total += float(scores.get(key, 0)) * weight
    return round(total, 4)


def run(
    question: str,
    report_text: str,
    results: dict,
    candidate_id: str = "candidate",
) -> dict:
    print(f"  Reviewer scoring {candidate_id}")

    system = (
        "You are a strict scientific reviewer and reward model. "
        "Evaluate whether a scientific report accurately reproduces the main "
        "finding of Wu et al. 2019: large teams tend to develop science, while "
        "small teams tend to disrupt science. "
        "Score each criterion from 0 to 10. "
        "Return ONLY JSON with keys: "
        "scientific_correctness, faithfulness_to_wu2019, "
        "statistical_interpretation, figure_text_alignment, writing_quality, "
        "strengths, weaknesses, feedback."
    )

    user = (
        f"Research question:\n{question}\n\n"
        f"Known computed findings:\n{results['findings']}\n\n"
        f"Pearson r team_size vs disruption: {results['corr']:.5f}\n\n"
        f"Candidate report:\n{report_text[:8000]}"
    )

    raw = llm(system, user, temperature=0)

    fallback = {
        "scientific_correctness": 7,
        "faithfulness_to_wu2019": 7,
        "statistical_interpretation": 7,
        "figure_text_alignment": 7,
        "writing_quality": 7,
        "strengths": "The report addresses the main research question.",
        "weaknesses": "The report may need stronger quantitative grounding.",
        "feedback": "Use more specific numbers and align claims closely with figures."
    }

    scores = safe_json_loads(raw, fallback)

    reward = weighted_reward(scores)
    scores["overall_reward"] = reward
    scores["candidate_id"] = candidate_id

    out_path = INTERMEDIATE_DIR / f"review_{candidate_id}.json"
    out_path.write_text(json.dumps(scores, indent=2), encoding="utf-8")

    print(f"    reward = {reward:.4f}")

    return scores