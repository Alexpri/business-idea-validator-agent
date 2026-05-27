"""Integration tests for the /api/validate SSE endpoint."""
import json
import sys
import os
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from main import app

client = TestClient(app)


# --- helpers ---

def parse_sse_stream(raw: bytes) -> list[dict]:
    """Parse raw SSE bytes into a list of event payloads."""
    events = []
    for line in raw.decode().splitlines():
        if line.startswith("data:"):
            raw_json = line[5:].strip()
            if raw_json:
                events.append(json.loads(raw_json))
    return events


async def fake_pipeline(idea: str):
    """Minimal fake pipeline that yields a predictable SSE event sequence."""
    from agent import _step_start, _token, _step_done, _pipeline_done

    yield _step_start("clarify_idea")
    yield _token("Reframing idea...")
    yield _step_done("clarify_idea", {"hypothesis": "A platform that does X"})

    yield _step_start("define_target_market")
    yield _token("Identifying segment...")
    yield _step_done("define_target_market", {
        "segment": "Busy families",
        "demographics": "25-45, dual-income",
        "pain": "No time to cook",
        "current_alternative": "Takeout",
    })

    yield _step_start("web_search")
    yield _step_done("web_search", {})

    yield _step_start("find_competitors")
    yield _step_done("find_competitors", {
        "competitors": [
            {"name": "Acme", "type": "direct", "weakness": "expensive"},
            {"name": "DIY", "type": "diy", "weakness": "time-consuming"},
            {"name": "Uber Eats", "type": "indirect", "weakness": "not personal"},
        ]
    })

    yield _step_start("stress_test_assumption")
    yield _step_done("stress_test_assumption", {
        "assumption": "This works if families prefer home-cooked",
        "evidence_for": "Surveys show 70% prefer",
        "evidence_against": "Convenience wins",
        "validation_method": "Run landing page test",
    })

    yield _step_start("estimate_market_size")
    yield _step_done("estimate_market_size", {
        "tam": "$50B", "sam": "$5B", "som": "$50M", "reasoning": "Based on US households"
    })

    yield _step_start("identify_risks")
    yield _step_done("identify_risks", {
        "risks": [
            {"risk": "Supply", "why_it_matters": "Chef availability", "mitigation": "Pre-vet chefs"},
            {"risk": "Trust", "why_it_matters": "Strangers in kitchen", "mitigation": "Background checks"},
            {"risk": "Retention", "why_it_matters": "Habit change", "mitigation": "Onboarding program"},
        ]
    })

    yield _step_start("generate_brief")
    yield _step_done("generate_brief", {"markdown": "# Brief\n\nContent here."})

    yield _pipeline_done("# Brief\n\nContent here.")


# --- tests ---

def test_validate_missing_body_returns_422():
    resp = client.post("/api/validate")
    assert resp.status_code == 422


def test_validate_missing_idea_field_returns_422():
    resp = client.post("/api/validate", json={})
    assert resp.status_code == 422


def test_validate_returns_event_stream_content_type():
    with patch("main.run_pipeline", side_effect=fake_pipeline):
        with client.stream("POST", "/api/validate", json={"idea": "test idea"}) as resp:
            assert resp.status_code == 200
            assert "text/event-stream" in resp.headers["content-type"]


def test_validate_sse_stream_contains_all_step_starts():
    with patch("main.run_pipeline", side_effect=fake_pipeline):
        with client.stream("POST", "/api/validate", json={"idea": "test idea"}) as resp:
            events = parse_sse_stream(resp.read())

    step_starts = [e for e in events if e["type"] == "step_start"]
    step_names = [e["step"] for e in step_starts]

    assert "clarify_idea" in step_names
    assert "define_target_market" in step_names
    assert "find_competitors" in step_names
    assert "stress_test_assumption" in step_names
    assert "estimate_market_size" in step_names
    assert "identify_risks" in step_names
    assert "generate_brief" in step_names


def test_validate_sse_stream_step_order():
    with patch("main.run_pipeline", side_effect=fake_pipeline):
        with client.stream("POST", "/api/validate", json={"idea": "test idea"}) as resp:
            events = parse_sse_stream(resp.read())

    pipeline_steps = [
        e["step"] for e in events
        if e["type"] == "step_start" and e["step"] != "web_search"
    ]
    expected_order = [
        "clarify_idea", "define_target_market", "find_competitors",
        "stress_test_assumption", "estimate_market_size", "identify_risks", "generate_brief",
    ]
    assert pipeline_steps == expected_order


def test_validate_sse_stream_ends_with_pipeline_done():
    with patch("main.run_pipeline", side_effect=fake_pipeline):
        with client.stream("POST", "/api/validate", json={"idea": "test idea"}) as resp:
            events = parse_sse_stream(resp.read())

    assert events[-1]["type"] == "pipeline_done"


def test_validate_pipeline_done_contains_brief():
    with patch("main.run_pipeline", side_effect=fake_pipeline):
        with client.stream("POST", "/api/validate", json={"idea": "test idea"}) as resp:
            events = parse_sse_stream(resp.read())

    done = next(e for e in events if e["type"] == "pipeline_done")
    assert done["brief"] == "# Brief\n\nContent here."


def test_validate_step_done_events_have_results():
    with patch("main.run_pipeline", side_effect=fake_pipeline):
        with client.stream("POST", "/api/validate", json={"idea": "test idea"}) as resp:
            events = parse_sse_stream(resp.read())

    step_dones = [e for e in events if e["type"] == "step_done"]
    # Every step_done must have a non-None result
    for e in step_dones:
        assert "result" in e
        assert e["result"] is not None


def test_validate_tokens_are_strings():
    with patch("main.run_pipeline", side_effect=fake_pipeline):
        with client.stream("POST", "/api/validate", json={"idea": "test idea"}) as resp:
            events = parse_sse_stream(resp.read())

    tokens = [e for e in events if e["type"] == "token"]
    assert len(tokens) > 0
    for e in tokens:
        assert isinstance(e["text"], str)


def test_validate_step_start_has_display_and_description():
    with patch("main.run_pipeline", side_effect=fake_pipeline):
        with client.stream("POST", "/api/validate", json={"idea": "test idea"}) as resp:
            events = parse_sse_stream(resp.read())

    step_starts = [e for e in events if e["type"] == "step_start"]
    for e in step_starts:
        assert "display" in e
        assert "description" in e
