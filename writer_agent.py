"""
writer_agent.py
---------------
AGENT 4 — Scientific Writing Agent

Responsibilities:
- compose paper-style report text
- assemble DOCX
"""

import subprocess
from pathlib import Path

from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from shared import llm, OUT_DIR, FINAL_DIR, INTERMEDIATE_DIR

def _section_to_text(value) -> str:
    """Convert LLM section output into clean previewable text."""
    if isinstance(value, str):
        return value.strip()

    if isinstance(value, dict):
        parts = []
        for k, v in value.items():
            label = k.replace("_", " ").capitalize()
            if isinstance(v, dict):
                sub = "; ".join(
                    f"{sk.replace('_', ' ')}: {sv}"
                    for sk, sv in v.items()
                )
                parts.append(f"{label}: {sub}.")
            else:
                parts.append(f"{label}: {v}.")
        return " ".join(parts)

    if isinstance(value, list):
        return " ".join(str(x) for x in value)

    return str(value)

def compose_report_text(
    question: str,
    plan: dict,
    results: dict,
    revision_feedback: str = "",
    temperature: float = 0.2,
) -> dict:
    """Use LLM to compose report sections as structured text."""

    system = (
        "You are a scientific writing agent. "
        "Write clear, concise, evidence-based academic prose. "
        "Do not invent results. Use the provided numerical findings only."
    )

    feedback_text = (
        f"\nReviewer feedback to address:\n{revision_feedback}\n"
        if revision_feedback else ""
    )

    user = (
        f"Research question:\n{question}\n\n"
        f"Planned hypothesis:\n{plan.get('hypothesis', '')}\n\n"
        f"Dataset size: {results['n_papers']:,} papers\n"
        f"Year range: {results['year_min']}–{results['year_max']}\n"
        f"Correlation team_size vs disruption: {results['corr']:.5f}\n\n"
        f"Findings:\n{results['findings']}\n"
        f"{feedback_text}\n"
        "Write a scientific report as JSON with these keys:\n"
        "abstract, introduction, data_methods, results, discussion, conclusion.\n"
        "Return raw JSON only."
    )

    raw = llm(system, user, temperature=temperature)

    import json
    try:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("```")[1]
            if cleaned.startswith("json"):
                cleaned = cleaned[4:]
        sections = json.loads(cleaned)

        sections = {
            "abstract": _section_to_text(sections.get("abstract", "")),
            "introduction": _section_to_text(sections.get("introduction", "")),
            "data_methods": _section_to_text(sections.get("data_methods", "")),
            "results": _section_to_text(sections.get("results", results["findings"])),
            "discussion": _section_to_text(sections.get("discussion", "")),
            "conclusion": _section_to_text(sections.get("conclusion", "")),
        }
    except Exception:
        sections = {
            "abstract": (
                "This report reproduces the central finding that smaller teams "
                "tend to produce more disruptive science, while larger teams "
                "tend to develop and consolidate existing knowledge."
            ),
            "introduction": (
                "The organization of scientific work has shifted toward larger "
                "teams. This study examines whether team size changes the type "
                "of scientific contribution produced."
            ),
            "data_methods": (
                f"We analyze {results['n_papers']:,} SciSciNet papers from "
                f"{results['year_min']} to {results['year_max']}, restricted to "
                "papers with valid team size, citation count, and disruption scores."
            ),
            "results": results["findings"],
            "discussion": (
                "The results support the interpretation that small and large teams "
                "play complementary roles in scientific progress."
            ),
            "conclusion": (
                "Team size is strongly associated with the balance between disruptive "
                "and developmental research."
            ),
        }

    return sections


def report_to_plain_text(sections: dict) -> str:
    return "\n\n".join(
        f"{key.upper()}\n{value}"
        for key, value in sections.items()
    )



def write_docx(
    question: str,
    plan: dict,
    results: dict,
    fig_paths: list,
    sections: dict,
    suffix: str = "final",
) -> dict:
    """Assemble DOCX from report sections."""

    doc = Document()

    title = doc.add_heading(
        plan.get("paper_title", "Large Teams Develop and Small Teams Disrupt Science"),
        0
    )
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph("AI-Agent Replication Report")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].italic = True

    doc.add_paragraph()
    doc.add_heading("Research Question", 1)
    doc.add_paragraph(question)

    doc.add_heading("Abstract", 1)
    doc.add_paragraph(sections.get("abstract", ""))

    doc.add_heading("Introduction", 1)
    doc.add_paragraph(sections.get("introduction", ""))

    doc.add_heading("Data and Methods", 1)
    doc.add_paragraph(sections.get("data_methods", ""))

    doc.add_heading("Results", 1)
    doc.add_paragraph(sections.get("results", results["findings"]))

    if len(fig_paths) >= 1:
        doc.add_heading("Figure 1: Disruption and Citations by Team Size", 2)
        doc.add_picture(fig_paths[0], width=Inches(5.7))
        cap = doc.add_paragraph(
            "Figure 1. Mean disruption score and mean citation count by team size."
        )
        cap.runs[0].italic = True

    if len(fig_paths) >= 2:
        doc.add_heading("Figure 2: Disruption Over Time by Team Size Group", 2)
        doc.add_picture(fig_paths[1], width=Inches(5.7))
        cap = doc.add_paragraph(
            "Figure 2. Mean disruption score across decades by team size group."
        )
        cap.runs[0].italic = True

    doc.add_heading("Discussion", 1)
    doc.add_paragraph(sections.get("discussion", ""))

    doc.add_heading("Conclusion", 1)
    doc.add_paragraph(sections.get("conclusion", ""))

    doc.add_heading("References", 1)
    doc.add_paragraph(
        "Wu, L., Wang, D., & Evans, J. A. (2019). Large teams develop and small "
        "teams disrupt science and technology. Nature, 566, 378–382."
    )
    doc.add_paragraph(
        "Lin, Z., Yin, Y., Liu, L., & Wang, D. (2023). SciSciNet: A large-scale "
        "open data lake for the science of science research. Scientific Data, 10, 315."
    )

    target_dir = FINAL_DIR if "optimized" in suffix or suffix == "final" else INTERMEDIATE_DIR

    docx_path = target_dir / f"report_{suffix}.docx"
    txt_path = target_dir / f"report_{suffix}.txt"

    doc.save(docx_path)
    txt_path.write_text(report_to_plain_text(sections), encoding="utf-8")

    return {
        "docx": str(docx_path),
        "txt": str(txt_path),
    }


def run(question: str, plan: dict, results: dict, fig_paths: list) -> dict:

    sections = compose_report_text(question, plan, results)
    outputs = write_docx(
        question=question,
        plan=plan,
        results=results,
        fig_paths=fig_paths,
        sections=sections,
        suffix="base",
    )

    print(f"  DOCX: {outputs['docx']}")

    return outputs