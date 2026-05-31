from agent.state import ClipState
from utils.startup import save_job, save_clips


def finalizer_node(state: ClipState) -> ClipState:
    usage = state.get("usage", {"input_tokens": 0, "output_tokens": 0})
    save_job(
        job_id=state["job_id"],
        video_url=state["video_url"],
        total_duration=state["total_duration"],
        clip_count=len(state["clips"]),
        usage=usage,
    )
    save_clips(state["clips"])
    return state
