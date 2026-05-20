"""
analysis_agent.py
-----------------
AGENT 2 — Data Analysis Agent

Input:
    analysis plan from Planner Agent

Output:
    statistical results + LLM-written findings
"""

import numpy as np
from shared import llm, df, INTERMEDIATE_DIR


def run(plan: dict) -> dict:
    print("=" * 60)
    print("AGENT 2: Data Analysis")
    print("=" * 60)

    work = df[df["team_size"].between(1, 10)].copy()

    by_size = (
        work
        .groupby("team_size")
        .agg(
            mean_disruption=("disruption", "mean"),
            median_disruption=("disruption", "median"),
            mean_citations=("citation_count", "mean"),
            median_citations=("citation_count", "median"),
            paper_count=("paperid", "count"),
        )
        .reset_index()
        .round(5)
    )

    d = work[["year", "team_size", "disruption"]].copy()
    d["decade"] = (d["year"] // 10) * 10
    d["size_group"] = np.where(
        d["team_size"] == 1, "Solo (1)",
        np.where(
            d["team_size"] == 2, "Small (2)",
            np.where(d["team_size"] <= 4, "Medium (3-4)", "Large (5-10)")
        )
    )

    by_decade = (
        d.groupby(["decade", "size_group"])["disruption"]
        .mean()
        .reset_index()
        .round(5)
    )

    corr = work[["team_size", "disruption"]].corr().iloc[0, 1]

    by_size.to_csv(INTERMEDIATE_DIR / "by_size.csv", index=False)
    by_decade.to_csv(INTERMEDIATE_DIR / "by_decade.csv", index=False)

    system = (
        "You are a data analysis agent in a scientific discovery pipeline. "
        "Write a precise three-paragraph findings summary. "
        "Paragraph 1: team size and disruption. "
        "Paragraph 2: team size and citation count. "
        "Paragraph 3: temporal pattern across decades. "
        "Use specific numbers from the tables. No bullet points."
    )

    user = (
        f"Hypothesis:\n{plan.get('hypothesis', '')}\n\n"
        f"Results by team size:\n{by_size.to_string(index=False)}\n\n"
        f"Pearson correlation between team_size and disruption: {corr:.5f}\n\n"
        f"Disruption by decade and team size group:\n"
        f"{by_decade.to_string(index=False)}"
    )

    findings = llm(system, user)

    findings_path = INTERMEDIATE_DIR / "findings.txt"
    findings_path.write_text(findings, encoding="utf-8")

    print(f"  Team-size groups: {len(by_size)}")
    print(f"  Decade rows:      {len(by_decade)}")
    print(f"  Pearson r:        {corr:.5f}")
    print(f"  Saved:            {findings_path}\n")

    return {
        "by_size": by_size,
        "by_decade": by_decade,
        "corr": corr,
        "findings": findings,
        "n_papers": len(df),
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
    }