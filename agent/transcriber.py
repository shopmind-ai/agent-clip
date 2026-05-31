import whisper
from agent.state import ClipState
from config import WHISPER_MODEL


def transcriber_node(state: ClipState) -> ClipState:
    model = whisper.load_model(WHISPER_MODEL)
    result = model.transcribe(state["video_path"])
    transcript = [
        {"start": seg["start"], "end": seg["end"], "text": seg["text"].strip()}
        for seg in result.get("segments", [])
    ]
    return {**state, "transcript": transcript}
