## Data Preprocessing

The project uses SciSciNet v2 data streamed from HuggingFace parquet files.

For Project 3, we preprocess the `sciscinet_papers.parquet` table
and extract the following columns:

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

The resulting dataset is saved as:

data/papers_disruption.csv

# env
conda activate scisci
cd project3_backend

conda activate scisci
cd project3_frontend

# backend
uvicorn app:app --reload --port 8000

# frontend
python -m http.server 5500