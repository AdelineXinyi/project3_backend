"""
Download and filter SciSciNet papers table.
Extracts team_size + disruption data.
"""

import subprocess
from pathlib import Path
import duckdb
import pandas as pd

OUT_DIR = Path("./data")
OUT_DIR.mkdir(exist_ok=True)

REPO = "hf://datasets/Northwestern-CSSI/sciscinet-v2"
OUT_FILE = OUT_DIR / "papers_disruption.csv"

# Setting up HuggingFace auth 
token = subprocess.check_output(["hf", "auth", "token"], text=True).strip()
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"CREATE SECRET hf_secret (TYPE HUGGINGFACE, TOKEN '{token}')")

# Stream & filter directly to disk 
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