import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from planner_agent import run as planner
from analysis_agent import run as analysis
from figures_agent import run as figures
from writer_agent import run as writer
from optimizer_agent import run as optimizer

app = FastAPI(title="Project 3 Scientific Discovery Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
FINAL_DIR = BASE_DIR / "output" / "final"
INTERMEDIATE_DIR = BASE_DIR / "output" / "intermediate"


class RunRequest(BaseModel):
    question: str
    use_optimization: bool = True
    num_candidates: int = 3
    num_rounds: int = 2


@app.get("/health")
def health():
    return {"status": "ok"}


def sse_event(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


@app.post("/run-stream")
def run_pipeline_stream(req: RunRequest):

    def event_generator():
        try:
            yield sse_event({"type": "status", "agent": "Planner Agent", "status": "running"})
            plan = planner(req.question)
            yield sse_event({"type": "status", "agent": "Planner Agent", "status": "done"})

            yield sse_event({"type": "status", "agent": "Analysis Agent", "status": "running"})
            results = analysis(plan)
            yield sse_event({"type": "status", "agent": "Analysis Agent", "status": "done"})

            yield sse_event({"type": "status", "agent": "Figure Generation Agent", "status": "running"})
            fig_paths = figures(results)
            yield sse_event({"type": "status", "agent": "Figure Generation Agent", "status": "done"})

            yield sse_event({"type": "status", "agent": "Writer Agent", "status": "running"})
            base_outputs = writer(req.question, plan, results, fig_paths)
            yield sse_event({"type": "status", "agent": "Writer Agent", "status": "done"})

            reward = None

            if req.use_optimization:
                yield sse_event({"type": "status", "agent": "Reviewer Agent", "status": "running"})
                yield sse_event({"type": "status", "agent": "GRPO Optimizer Agent", "status": "running"})

                opt_summary = optimizer(
                    question=req.question,
                    plan=plan,
                    results=results,
                    fig_paths=fig_paths,
                    num_candidates=req.num_candidates,
                    num_rounds=req.num_rounds,
                )

                output_files = opt_summary["output_files"]
                reward = opt_summary.get("best_reward")

                yield sse_event({"type": "status", "agent": "Reviewer Agent", "status": "done"})
                yield sse_event({"type": "status", "agent": "GRPO Optimizer Agent", "status": "done"})
            else:
                output_files = base_outputs

            yield sse_event({"type": "status", "agent": "Final Report", "status": "running"})

            txt_path = Path(output_files["txt"])
            preview = txt_path.read_text(encoding="utf-8") if txt_path.exists() else ""

            yield sse_event({
                "type": "result",
                "preview": preview,
                "reward": reward,
                "download_url": "/download-report",
                "figures": [
                    "/figure/fig1_disruption_teamsize.png",
                    "/figure/fig2_disruption_time.png",
                ],
            })

            yield sse_event({"type": "status", "agent": "Final Report", "status": "done"})
            yield sse_event({"type": "done"})

        except Exception as e:
            yield sse_event({"type": "error", "message": str(e)})

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/download-report")
def download_report():
    optimized = FINAL_DIR / "report_grpo_optimized.docx"
    base = INTERMEDIATE_DIR / "report_base.docx"

    path = optimized if optimized.exists() else base

    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=path.name,
    )


@app.get("/figure/{filename}")
def get_figure(filename: str):
    path = FINAL_DIR / filename
    return FileResponse(path)