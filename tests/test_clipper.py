import os
from unittest.mock import patch, MagicMock
from agent.state import ClipState


def _make_state(**kwargs) -> ClipState:
    defaults = {
        "video_url": "", "max_clips": 2, "clip_duration": 30,
        "job_id": "test-job",
        "video_path": "/tmp/clips/test-job/video.mp4",
        "total_duration": 180.0, "transcript": [],
        "highlights": [
            {"start_time": 10.0, "end_time": 40.0, "reason": "产品展示",
             "title": "好鞋推荐", "description": "碳板展示", "transcript_excerpt": "好用"},
            {"start_time": 90.0, "end_time": 120.0, "reason": "促销",
             "title": "限时优惠", "description": "折扣活动", "transcript_excerpt": "折扣"},
        ],
        "clips": [], "usage": {"input_tokens": 0, "output_tokens": 0},
    }
    return {**defaults, **kwargs}


def test_clipper_creates_clip_for_each_highlight():
    from agent.clipper import clipper_node
    with patch("agent.clipper.subprocess.run") as mock_run, \
         patch("os.makedirs"):
        mock_run.return_value = MagicMock(returncode=0)
        result = clipper_node(_make_state())
    assert len(result["clips"]) == 2
    assert mock_run.call_count == 2


def test_clipper_uses_ffmpeg_with_correct_args():
    from agent.clipper import clipper_node
    with patch("agent.clipper.subprocess.run") as mock_run, \
         patch("os.makedirs"):
        mock_run.return_value = MagicMock(returncode=0)
        result = clipper_node(_make_state())
    first_call_args = mock_run.call_args_list[0][0][0]
    assert "ffmpeg" in first_call_args
    assert "-ss" in first_call_args
    assert "-t" in first_call_args


def test_clipper_includes_job_id_in_clip():
    from agent.clipper import clipper_node
    with patch("agent.clipper.subprocess.run") as mock_run, \
         patch("os.makedirs"):
        mock_run.return_value = MagicMock(returncode=0)
        result = clipper_node(_make_state(job_id="my-job"))
    assert all(c["job_id"] == "my-job" for c in result["clips"])
    assert all("my-job" in c["file_path"] for c in result["clips"])


def test_clipper_handles_no_highlights():
    from agent.clipper import clipper_node
    result = clipper_node(_make_state(highlights=[]))
    assert result["clips"] == []
