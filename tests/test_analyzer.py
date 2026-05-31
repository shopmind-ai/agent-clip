import json
from unittest.mock import patch, MagicMock
from agent.state import ClipState


def _make_state(**kwargs) -> ClipState:
    defaults = {
        "video_url": "", "max_clips": 2, "clip_duration": 30,
        "job_id": "test", "video_path": "", "total_duration": 180.0,
        "transcript": [
            {"start": 0.0,  "end": 10.0, "text": "欢迎来到直播间"},
            {"start": 10.0, "end": 60.0, "text": "今天给大家介绍碳板跑鞋，回弹超级好！"},
            {"start": 60.0, "end": 120.0, "text": "很多跑友都反馈跑完马拉松脚不疼"},
            {"start": 120.0, "end": 180.0, "text": "现在购买有折扣，库存不多了！"},
        ],
        "highlights": [], "clips": [],
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }
    return {**defaults, **kwargs}


def test_analyzer_returns_highlights():
    from agent.analyzer import analyzer_node
    mock_resp = MagicMock()
    mock_resp.content = json.dumps([
        {"start_time": 10.0, "end_time": 40.0, "reason": "产品功能展示",
         "title": "碳板跑鞋性能测评", "description": "主播展示回弹效果",
         "transcript_excerpt": "回弹超级好"},
        {"start_time": 120.0, "end_time": 150.0, "reason": "促销信息",
         "title": "限时折扣活动", "description": "库存紧张优惠购入",
         "transcript_excerpt": "现在购买有折扣"},
    ])
    mock_resp.usage_metadata = {"input_tokens": 600, "output_tokens": 200}
    with patch("agent.analyzer.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = analyzer_node(_make_state())
    assert len(result["highlights"]) == 2
    assert result["highlights"][0]["start_time"] == 10.0
    assert result["highlights"][0]["title"] == "碳板跑鞋性能测评"
    assert result["usage"]["input_tokens"] == 600


def test_analyzer_limits_to_max_clips():
    from agent.analyzer import analyzer_node
    highlights_3 = [
        {"start_time": i*30.0, "end_time": i*30.0+30, "reason": f"moment{i}",
         "title": f"片段{i}", "description": f"desc{i}", "transcript_excerpt": "text"}
        for i in range(3)
    ]
    mock_resp = MagicMock()
    mock_resp.content = json.dumps(highlights_3)
    mock_resp.usage_metadata = {"input_tokens": 400, "output_tokens": 150}
    with patch("agent.analyzer.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = analyzer_node(_make_state(max_clips=2))
    assert len(result["highlights"]) <= 2


def test_analyzer_handles_invalid_json():
    from agent.analyzer import analyzer_node
    mock_resp = MagicMock()
    mock_resp.content = "无法识别到精彩片段"
    mock_resp.usage_metadata = {"input_tokens": 200, "output_tokens": 30}
    with patch("agent.analyzer.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = analyzer_node(_make_state())
    assert result["highlights"] == []
