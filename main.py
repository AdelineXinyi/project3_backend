"""
main.py
-------
Runs the full Project 3 AI-agent scientific discovery system.

Usage:

1. Interactive input:
    python main.py

2. Command-line input:
    python main.py --question "How does team size influence disruptive innovation?"

3. Disable GRPO-style optimization:
    python main.py --no-optimization
"""

import argparse

from planner_agent import run as planner
from analysis_agent import run as analysis
from figures_agent import run as figures
from writer_agent import run as writer
from optimizer_agent import run as optimizer


def get_args():
    parser = argparse.ArgumentParser(
        description="Project 3: LLM and AI Agent for Scientific Discovery"
    )

    parser.add_argument(
        "--question",
        type=str,
        default=None,
        help="Research question to analyze."
    )

    parser.add_argument(
        "--no-optimization",
        action="store_true",
        help="Run only the base four-agent pipeline without GRPO-style optimization."
    )

    parser.add_argument(
        "--num-candidates",
        type=int,
        default=3,
        help="Number of candidate reports per optimization round."
    )

    parser.add_argument(
        "--num-rounds",
        type=int,
        default=2,
        help="Number of GRPO-style optimization rounds."
    )

    return parser.parse_args()


def main():
    args = get_args()

    if args.question:
        question = args.question.strip()
    else:
        question = input("Enter your scientific research question: ").strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    print("\n" + "=" * 60)
    print("PROJECT 3: LLM + AI AGENT SCIENTIFIC DISCOVERY")
    print("=" * 60)
    print(f"Question: {question}\n")

    plan = planner(question)
    results = analysis(plan)
    fig_paths = figures(results)

    base_outputs = writer(question, plan, results, fig_paths)

    if args.no_optimization:
        print("=" * 60)
        print("PIPELINE COMPLETE WITHOUT OPTIMIZATION")
        print("=" * 60)
        print(f"Base DOCX: {base_outputs['docx']}")
        print(f"Base PDF:  {base_outputs['pdf']}")
        return

    opt_summary = optimizer(
        question=question,
        plan=plan,
        results=results,
        fig_paths=fig_paths,
        num_candidates=args.num_candidates,
        num_rounds=args.num_rounds,
    )

    print("=" * 60)
    print("PIPELINE COMPLETE WITH GRPO-STYLE OPTIMIZATION")
    print("=" * 60)
    print(f"Best reward: {opt_summary['best_reward']}")
    print(f"Final DOCX:  {opt_summary['output_files']['docx']}")
    print(f"Final PDF:   {opt_summary['output_files']['pdf']}")


if __name__ == "__main__":
    main()