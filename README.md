# Project 3 Backend

Multi-agent LLM system for reproducing the main findings of:

Wu et al. 2019  
"Large teams develop and small teams disrupt science and technology"

The system takes a scientific research question as input and automatically generates:
- statistical analyses
- figures
- scientific report text
- DOCX output

Optional GRPO-style optimization is also included.

---

## System Architecture

The backend is implemented as a sequential multi-agent pipeline:

1. Planner Agent
   - Interprets the research question
   - Generates a structured JSON research plan

2. Analysis Agent
   - Runs statistical analyses using pandas
   - Computes disruption statistics and correlations
   - Uses GPT-4o-mini to generate findings summaries

3. Figure Generation Agent
   - Generates matplotlib figures
   - Visualizes disruption vs team size and temporal trends

4. Writer Agent
   - Generates structured report sections
   - Assembles the final DOCX report with embedded figures

5. Reviewer Agent (Optimization)
   - Acts as an LLM-as-judge reward model
   - Scores candidate reports on correctness, faithfulness, interpretation, figure alignment, and writing quality

6. Optimizer Agent (GRPO-style)
   - Generates multiple candidate reports
   - Uses group-relative reward differences to guide iterative refinement

---

## Data Preprocessing

The project uses SciSciNet v2 data streamed from HuggingFace parquet files.

Source dataset:
- https://huggingface.co/datasets/Northwestern-CSSI/sciscinet-v2

We preprocess `sciscinet_papers.parquet` and extract:

- paperid
- year
- team_size
- citation_count
- disruption
- patent_count
- c10
- institution_count

Filtering steps:
- Keep papers published between 1954 and 2014
- Remove papers with missing disruption scores
- Keep papers with at least one citation
- Keep papers with team_size >= 1

The processed dataset is saved as:

data/papers_disruption.csv

---

## Backend Setup

```bash
conda activate scisci

pip install -r requirements.txt

uvicorn app:app --reload --port 8000
```