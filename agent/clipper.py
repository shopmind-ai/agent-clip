import os
import subprocess
import uuid
from agent.state import ClipState
from config import CLIPS_OUTPUT_DIR


def clipper_node(state: ClipState) -> ClipState:
    if not state["highlights"]:
        return {**state, "clips": []}

    job_dir = os.path.join(CLIPS_OUTPUT_DIR, state["job_id"])
    os.makedirs(job_dir, exist_ok=True)

    clips = []
    for i, highlight in enumerate(state["highlights"]):
        clip_id = str(uuid.uuid4())
        output_path = os.path.join(job_dir, f"clip_{i}.mp4")
        start = highlight["start_time"]
        duration = highlight["end_time"] - highlight["start_time"]

        subprocess.run(
            ["ffmpeg", "-i", state["video_path"],
             "-ss", str(start),
             "-t", str(duration),
             "-c:v", "libx264", "-c:a", "aac",
             "-y", output_path],
            capture_output=True,
        )

        clips.append({
            "clip_id": clip_id,
            "job_id": state["job_id"],
            "start_time": highlight["start_time"],
            "end_time": highlight["end_time"],
            "title": highlight.get("title", f"片段 {i + 1}"),
            "description": highlight.get("description", ""),
            "transcript_excerpt": highlight.get("transcript_excerpt", ""),
            "file_path": output_path,
        })

    return {**state, "clips": clips}
