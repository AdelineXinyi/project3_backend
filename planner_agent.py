"""
planner_agent.py
----------------
AGENT 1 — Research Planner Agent

Input:
    user research question

Output:
    structured JSON analysis plan
"""

import json
from shared import llm, safe_json_loads, INTERMEDIATE_DIR


def run(question: str) -> dict:
    print("=" * 60)
    print("AGENT 1: Research Planner")
    print("=" * 60)

    system = (
        "You are a research planning agent specializing in the science of science. "
        "Given a research question, produce a structured analysis plan in JSON. "
        "Available data columns: paperid, year, team_size, citation_count, "
        "disruption, patent_count, c10, institution_count. "
        "Return ONLY a JSON object with these keys: "
        "hypothesis, analyses, figures, paper_title, paper_sections. "
        "No markdown."
    )

    user = f"Research question: {question}"

    raw = llm(system, user)

    fallback = {
        "hypothesis": (
            "Smaller teams tend to produce more disruptive work, while larger teams "
            "tend to produce more developmental and highly cited work."
        ),
        "analyses": [
            "Group papers by team_size from 1 to 10 and compute mean disruption.",
            "Group papers by team_size from 1 to 10 and compute mean citation count.",
            "Group papers by decade and team size category to examine trends over time.",
            "Compute correlation between team_size and disruption."
        ],
        "figures": [
            "Mean disruption and citation count by team size.",
            "Mean disruption over decades by team size group."
        ],
        "paper_title": "Large Teams Develop and Small Teams Disrupt Science",
        "paper_sections": [
            "Abstract", "Introduction", "Data", "Methods",
            "Results", "Discussion", "Conclusion", "References"
        ]
    }

    plan = safe_json_loads(raw, fallback)

    plan_path = INTERMEDIATE_DIR / "plan.json"
    plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")

    print(f"  Hypothesis: {plan.get('hypothesis', '')[:90]}...")
    print(f"  Saved: {plan_path}\n")

    return plan