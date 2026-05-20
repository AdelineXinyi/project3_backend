"""
fetch_disruption_data.py
------------------------
Download and filter SciSciNet papers table for Project 3.
Extracts team_size + disruption data needed to reproduce Wu et al. 2019.

Run on a compute node:
    srun --mem=16G --time=01:00:00 --pty bash
    conda activate scisci
    pip install duckdb
    python fetch_disruption_data.py
"""

import subprocess
from pathlib import Path
import duckdb
import pandas as pd

OUT_DIR = Path("./data")
OUT_DIR.mkdir(exist_ok=True)

REPO = "hf://datasets/Northwestern-CSSI/sciscinet-v2"
OUT_FILE = OUT_DIR / "papers_disruption.csv"

# ── Auth ─────────────────────────────────────────────────────────────────────
print("=== Setting up HuggingFace auth ===")
token = subprocess.check_output(["hf", "auth", "token"], text=True).strip()
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"CREATE SECRET hf_secret (TYPE HUGGINGFACE, TOKEN '{token}')")
print("Auth OK")

# ── Stream & filter directly to disk ─────────────────────────────────────────
print("\n=== Streaming papers table → filtering → writing to disk ===")
print("(This will take 10-30 min, no progress bar, file size will grow)")
print(f"Monitor: watch -n 10 ls -lh {OUT_FILE}")

con.execute(f"""
    COPY (
        SELECT
            paperid,
            year,
            team_size,
            citation_count,
            disruption,
            patent_count,
            c10,
            institution_count
        FROM read_parquet('{REPO}/sciscinet_papers.parquet')
        WHERE year BETWEEN 1954 AND 2014
          AND team_size >= 1
          AND disruption IS NOT NULL
          AND citation_count > 0
    ) TO '{OUT_FILE}' (HEADER, DELIMITER ',')
""")

print("\n=== Done downloading, now validating ===")

# ── Validate ──────────────────────────────────────────────────────────────────
df = pd.read_csv(OUT_FILE)
print(f"Total rows:       {len(df):,}")
print(f"Year range:       {df['year'].min()} - {df['year'].max()}")
print(f"Team size range:  {df['team_size'].min()} - {df['team_size'].max()}")
print(f"\nTeam size distribution (top 10):")
print(df["team_size"].value_counts().head(10).to_string())
print(f"\nDisruption stats:")
print(df["disruption"].describe().to_string())
print(f"\nFile size: {OUT_FILE.stat().st_size / 1e6:.1f} MB")
print(f"\nSaved to: {OUT_FILE.resolve()}")