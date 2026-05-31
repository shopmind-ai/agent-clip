import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
from agent.graph import build_graph
from agent.state import ClipState
from utils.startup import check_and_init

_graph = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _graph
    check_and_init()
    _graph = build_graph()
    yield


app = FastAPI(title="ShopMind Clip Agent", version="1.0.0", lifespan=lifespan)


class InvokeRequest(BaseModel):
    video_url: str
    max_clips: int = 3
    clip_duration: int = 30


@app.post("/invoke")
def invoke(req: InvokeRequest):
    job_id = str(uuid.uuid4())
    state: ClipState = {
        "video_url":      req.video_url,
        "max_clips":      req.max_clips,
        "clip_duration":  req.clip_duration,
        "job_id":         job_id,
        "video_path":     "",
        "total_duration": 0.0,
        "transcript":     [],
        "highlights":     [],
        "clips":          [],
        "usage":          {"input_tokens": 0, "output_tokens": 0},
    }
    result = _graph.invoke(state)
    return {
        "job_id":         job_id,
        "clips":          result["clips"],
        "total_duration": result["total_duration"],
        "clip_count":     len(result["clips"]),
        "usage":          result.get("usage", {"input_tokens": 0, "output_tokens": 0}),
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": "agent-clip"}
