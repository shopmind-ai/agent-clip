import json
from agent.state import ClipState
from config import get_llm
from utils.usage import accumulate

_PROMPT = """你是一名短视频运营专家，分析以下直播转录文本，找出最精彩的{max_clips}个片段。

转录文本（格式：[时间] 内容）：
{formatted_transcript}

视频总时长：{total_duration:.0f}秒
每个片段约{clip_duration}秒

识别标准：产品核心功能展示、促销优惠宣布、观众互动高峰、情绪感染力强的时刻。
要求：片段之间不重叠，时间在合理范围内。

返回JSON数组（只返回JSON，不要有任何解释）：
[
  {{
    "start_time": 120.5,
    "end_time": 150.5,
    "reason": "产品功能展示",
    "title": "碳板跑鞋性能实测！",
    "description": "主播详细演示碳板中底回弹效果，数据对比直观",
    "transcript_excerpt": "这个踩上去的感觉..."
  }}
]"""


def _format_transcript(transcript: list[dict], max_chars: int = 4000) -> str:
    lines = []
    for seg in transcript:
        mins = int(seg["start"] // 60)
        secs = int(seg["start"] % 60)
        lines.append(f"[{mins:02d}:{secs:02d}] {seg['text']}")
    text = "\n".join(lines)
    return text[:max_chars] if len(text) > max_chars else text


def analyzer_node(state: ClipState) -> ClipState:
    if not state["transcript"]:
        return {**state, "highlights": []}

    llm = get_llm()
    formatted = _format_transcript(state["transcript"])
    prompt = _PROMPT.format(
        max_clips=state["max_clips"],
        formatted_transcript=formatted,
        total_duration=state["total_duration"],
        clip_duration=state["clip_duration"],
    )
    response = llm.invoke(prompt)
    usage = accumulate(state, response)

    try:
        raw = response.content.strip().strip("```json").strip("```").strip()
        highlights = json.loads(raw)
        if not isinstance(highlights, list):
            highlights = []
    except (json.JSONDecodeError, ValueError):
        highlights = []

    highlights = highlights[: state["max_clips"]]
    return {**state, "highlights": highlights, "usage": usage}
