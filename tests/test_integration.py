import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    with patch("utils.startup.check_and_init"), \
         patch("utils.startup.save_job"), \
         patch("utils.startup.save_clips"):
        import importlib
        import main as m
        importlib.reload(m)

        def fake_invoke(state):
            return {
                **state,
                "video_path": f"/tmp/clips/{state['job_id']}/video.mp4",
                "total_duration": 180.0,
                "transcript": [{"start": 0.0, "end": 5.0, "text": "直播开始"}],
                "highlights": [{"start_time": 10.0, "end_time": 40.0, "reason": "展示",
                                 "title": "好物推荐", "description": "详细介绍",
                                 "transcript_excerpt": "这个真的好"}],
                "clips": [{"clip_id": "abc-123", "job_id": state["job_id"],
                           "start_time": 10.0, "end_time": 40.0,
                           "title": "好物推荐", "description": "详细介绍",
                           "transcript_excerpt": "这个真的好",
                           "file_path": "/tmp/clips/test/clip_0.mp4"}],
                "usage": {"input_tokens": 500, "output_tokens": 150},
            }

        mock_graph = MagicMock()
        mock_graph.invoke.side_effect = fake_invoke
        m._graph = mock_graph
        yield TestClient(m.app)


def test_invoke_returns_complete_response(client):
    resp = client.post("/invoke", json={
        "video_url": "https://example.com/video.mp4",
        "max_clips": 3,
        "clip_duration": 30,
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "job_id" in body
    assert "clips" in body
    assert "total_duration" in body
    assert "clip_count" in body
    assert "usage" in body
    assert body["clip_count"] == 1


def test_invoke_assigns_unique_job_id(client):
    resp1 = client.post("/invoke", json={"video_url": "https://x.com/v.mp4"})
    resp2 = client.post("/invoke", json={"video_url": "https://x.com/v.mp4"})
    assert resp1.json()["job_id"] != resp2.json()["job_id"]


def test_invoke_uses_default_params(client):
    resp = client.post("/invoke", json={"video_url": "https://x.com/v.mp4"})
    assert resp.status_code == 200


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["service"] == "agent-clip"
