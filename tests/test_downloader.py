import os
from unittest.mock import patch, MagicMock
from agent.state import ClipState


def _make_state(**kwargs) -> ClipState:
    defaults = {
        "video_url": "https://example.com/video.mp4",
        "max_clips": 3, "clip_duration": 30,
        "job_id": "test-job-001",
        "video_path": "", "total_duration": 0.0,
        "transcript": [], "highlights": [], "clips": [],
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }
    return {**defaults, **kwargs}


def test_downloader_saves_video_file():
    from agent.downloader import downloader_node
    with patch("agent.downloader.httpx.stream") as mock_stream, \
         patch("agent.downloader._get_duration", return_value=180.0), \
         patch("os.makedirs"):
        mock_ctx = MagicMock()
        mock_ctx.__enter__ = MagicMock(return_value=mock_ctx)
        mock_ctx.__exit__ = MagicMock(return_value=False)
        mock_ctx.iter_bytes.return_value = [b"fake video data"]
        mock_stream.return_value = mock_ctx

        with patch("builtins.open", MagicMock()):
            result = downloader_node(_make_state())

    assert result["video_path"] != ""
    assert result["total_duration"] == 180.0


def test_downloader_sets_job_output_dir():
    from agent.downloader import downloader_node
    with patch("agent.downloader.httpx.stream") as mock_stream, \
         patch("agent.downloader._get_duration", return_value=60.0), \
         patch("os.makedirs") as mock_mkdirs, \
         patch("builtins.open", MagicMock()):
        mock_ctx = MagicMock()
        mock_ctx.__enter__ = MagicMock(return_value=mock_ctx)
        mock_ctx.__exit__ = MagicMock(return_value=False)
        mock_ctx.iter_bytes.return_value = [b"data"]
        mock_stream.return_value = mock_ctx

        result = downloader_node(_make_state(job_id="job-abc"))

    assert "job-abc" in result["video_path"]


def test_get_duration_parses_ffprobe_output():
    from agent.downloader import _get_duration
    with patch("agent.downloader.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(stdout="3600.12\n", returncode=0)
        duration = _get_duration("/tmp/video.mp4")
    assert duration == 3600.12
