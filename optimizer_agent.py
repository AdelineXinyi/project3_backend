"""
optimizer_agent.py
------------------
AGENT 6 — GRPO-Inspired Optimizer Agent

This is not model-weight training. Instead, it implements inference-time
GRPO-style optimization:

1. Generate a group of candidate reports.
2. Score each report with a Reviewer Agent reward model.
3. Compute group-relative advantages.
4. Select the highest-reward candidate.
5. Use reviewer feedback to refine the next generation.
6. Save the final best report.
"""

import json
import statistics

from shared import FINAL_DIR, INTERMEDIATE_DIR
from writer_agent import compose_report_text, write_docx_pdf, report_to_plain_text
from reviewer_agent import run as review_report


def run(
    question: str,
    plan: dict,
    results: dict,
    fig_paths: list,
    num_candidates: int = 3,
    num_rounds: int = 2,
) -> dict:
    print("=" * 60)
    print("AGENT 6: GRPO-Style Optimizer")
    print("=" * 60)

    all_records = []
    best_record = None
    refinement_feedback = ""

    for round_idx in range(num_rounds):
        print(f"\n  Optimization round {round_idx + 1}/{num_rounds}")

        round_records = []

        for cand_idx in range(num_candidates):
            candidate_id = f"r{round_idx + 1}_c{cand_idx + 1}"
            temperature = 0.2 + 0.2 * cand_idx

            sections = compose_report_text(
                question=question,
                plan=plan,
                results=results,
                revision_feedback=refinement_feedback,
                temperature=temperature,
            )

            report_text = report_to_plain_text(sections)
            txt_path = INTERMEDIATE_DIR / f"candidate_{candidate_id}.txt"
            txt_path.write_text(report_text, encoding="utf-8")

            review = review_report(
                question=question,
                report_text=report_text,
                results=results,
                candidate_id=candidate_id,
            )

            record = {
                "candidate_id": candidate_id,
                "round": round_idx + 1,
                "temperature": temperature,
                "sections": sections,
                "report_text_path": str(txt_path),
                "review": review,
                "reward": review["overall_reward"],
            }

            round_records.append(record)
            all_records.append(record)

        rewards = [r["reward"] for r in round_records]
        mean_reward = statistics.mean(rewards)

        for r in round_records:
            r["group_mean_reward"] = mean_reward
            r["group_relative_advantage"] = round(
                r["reward"] - mean_reward,
                4
            )

        round_best = max(round_records, key=lambda x: x["reward"])

        if best_record is None or round_best["reward"] > best_record["reward"]:
            best_record = round_best

        print(
            f"  Best in round {round_idx + 1}: "
            f"{round_best['candidate_id']} reward={round_best['reward']:.4f}"
        )

        refinement_feedback = (
            "Use the following reviewer feedback to improve the next report. "
            "Preserve correct claims, add stronger quantitative grounding, and "
            "improve figure-text alignment.\n\n"
            f"Best candidate reward: {round_best['reward']}\n"
            f"Reviewer feedback: {round_best['review'].get('feedback', '')}\n"
            f"Weaknesses: {round_best['review'].get('weaknesses', '')}"
        )

    assert best_record is not None

    print("\n  Final selected candidate:")
    print(f"    {best_record['candidate_id']}")
    print(f"    reward = {best_record['reward']:.4f}")

    output_files = write_docx_pdf(
        question=question,
        plan=plan,
        results=results,
        fig_paths=fig_paths,
        sections=best_record["sections"],
        suffix="grpo_optimized",
    )

    summary = {
        "best_candidate": best_record["candidate_id"],
        "best_reward": best_record["reward"],
        "best_review": best_record["review"],
        "num_candidates": num_candidates,
        "num_rounds": num_rounds,
        "all_rewards": [
            {
                "candidate_id": r["candidate_id"],
                "round": r["round"],
                "reward": r["reward"],
                "group_relative_advantage": r.get("group_relative_advantage"),
            }
            for r in all_records
        ],
        "output_files": output_files,
    }

    summary_path = FINAL_DIR / "optimization_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"  Saved optimization summary: {summary_path}")
    print(f"  Final DOCX: {output_files['docx']}")
    print(f"  Final PDF:  {output_files['pdf']}\n")

    return summary