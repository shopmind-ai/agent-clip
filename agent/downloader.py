import os
import subprocess
import httpx
from agent.state import ClipState
from config import CLIPS_OUTPUT_DIR


def _get_duration(video_path: str) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
         "-of", "csv=p=0", video_path],
        capture_output=True, text=True
    )
    return float(result.stdout.strip())


def downloader_node(state: ClipState) -> ClipState:
    job_dir = os.path.join(CLIPS_OUTPUT_DIR, state["job_id"])
    os.makedirs(job_dir, exist_ok=True)
    video_path = os.path.join(job_dir, "video.mp4")

    with httpx.stream("GET", state["video_url"], follow_redirects=True) as resp:
        with open(video_path, "wb") as f:
            for chunk in resp.iter_bytes(chunk_size=8192):
                f.write(chunk)

    total_duration = _get_duration(video_path)
    return {**state, "video_path": video_path, "total_duration": total_duration}
