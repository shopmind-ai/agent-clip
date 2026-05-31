from typing import TypedDict
from utils.usage import TokenUsage


class ClipState(TypedDict):
    # 输入
    video_url: str
    max_clips: int
    clip_duration: int         # 每个片段秒数
    job_id: str
    # 管道中间状态
    video_path: str            # 本地临时文件路径
    total_duration: float      # 视频总时长（秒）
    transcript: list[dict]     # [{start: float, end: float, text: str}]
    highlights: list[dict]     # [{start_time, end_time, reason, title, description, transcript_excerpt}]
    # 输出
    clips: list[dict]          # [{clip_id, job_id, start_time, end_time, title, description, transcript_excerpt, file_path}]
    usage: TokenUsage
