from unittest.mock import patch, MagicMock
from agent.state import ClipState


def _make_state(**kwargs) -> ClipState:
    defaults = {
        "video_url": "https://example.com/video.mp4", "max_clips": 3, "clip_duration": 30,
        "job_id": "test-job", "video_path": "/tmp/clips/test-job/video.mp4",
        "total_duration": 180.0, "transcript": [], "highlights": [], "clips": [],
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }
    return {**defaults, **kwargs}


def test_transcriber_returns_segment_list():
    from agent.transcriber import transcriber_node
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {
        "segments": [
            {"start": 0.0, "end": 5.2, "text": "欢迎来到今天的直播"},
            {"start": 5.2, "end": 12.8, "text": "今天给大家带来一款跑步鞋"},
            {"start": 12.8, "end": 20.0, "text": "碳纤维中底，回弹效果超级好"},
        ]
    }
    with patch("agent.transcriber.whisper.load_model", return_value=mock_model):
        result = transcriber_node(_make_state())
    assert len(result["transcript"]) == 3
    assert result["transcript"][0]["text"] == "欢迎来到今天的直播"
    assert result["transcript"][1]["start"] == 5.2


def test_transcriber_uses_configured_model():
    from agent.transcriber import transcriber_node
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {"segments": []}
    with patch("agent.transcriber.whisper.load_model", return_value=mock_model) as mock_load:
        with patch("agent.transcriber.WHISPER_MODEL", "small"):
            transcriber_node(_make_state())
    mock_load.assert_called_once_with("small")


def test_transcriber_handles_empty_transcript():
    from agent.transcriber import transcriber_node
    mock_model = MagicMock()
    mock_model.transcribe.return_value = {"segments": []}
    with patch("agent.transcriber.whisper.load_model", return_value=mock_model):
        result = transcriber_node(_make_state())
    assert result["transcript"] == []
