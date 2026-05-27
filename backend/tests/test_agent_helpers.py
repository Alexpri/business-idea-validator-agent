"""Unit tests for SSE event helper functions and prompts metadata."""
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent import _sse, _step_start, _token, _step_done, _pipeline_done, _error
from prompts import STEP_METADATA, SYSTEM_PROMPT


# --- _sse ---

def test_sse_wraps_data_as_json_string():
    result = _sse({"type": "token", "text": "hello"})
    assert "data" in result
    parsed = json.loads(result["data"])
    assert parsed == {"type": "token", "text": "hello"}


# --- _step_start ---

def test_step_start_known_tool():
    result = _step_start("clarify_idea")
    payload = json.loads(result["data"])
    assert payload["type"] == "step_start"
    assert payload["step"] == "clarify_idea"
    assert payload["display"] == STEP_METADATA["clarify_idea"]["display"]
    assert payload["description"] == STEP_METADATA["clarify_idea"]["description"]


def test_step_start_unknown_tool_falls_back():
    result = _step_start("unknown_tool")
    payload = json.loads(result["data"])
    assert payload["type"] == "step_start"
    assert payload["step"] == "unknown_tool"
    assert payload["display"] == "unknown_tool"
    assert payload["description"] == ""


def test_step_start_all_pipeline_tools_have_metadata():
    from tools import TOOL_DEFINITIONS
    for tool in TOOL_DEFINITIONS:
        name = tool["name"]
        result = _step_start(name)
        payload = json.loads(result["data"])
        assert payload["display"] != name or name in STEP_METADATA, (
            f"Tool '{name}' is missing from STEP_METADATA"
        )


# --- _token ---

def test_token_event():
    result = _token("some text")
    payload = json.loads(result["data"])
    assert payload == {"type": "token", "text": "some text"}


def test_token_empty_string():
    result = _token("")
    payload = json.loads(result["data"])
    assert payload["text"] == ""


# --- _step_done ---

def test_step_done_event():
    result_data = {"hypothesis": "X helps Y do Z"}
    result = _step_done("clarify_idea", result_data)
    payload = json.loads(result["data"])
    assert payload["type"] == "step_done"
    assert payload["step"] == "clarify_idea"
    assert payload["result"] == result_data


def test_step_done_complex_result():
    result_data = {
        "competitors": [
            {"name": "Acme", "type": "direct", "weakness": "expensive"}
        ]
    }
    result = _step_done("find_competitors", result_data)
    payload = json.loads(result["data"])
    assert payload["result"]["competitors"][0]["name"] == "Acme"


# --- _pipeline_done ---

def test_pipeline_done_event():
    brief = "# Brief\n\nSome content"
    result = _pipeline_done(brief)
    payload = json.loads(result["data"])
    assert payload["type"] == "pipeline_done"
    assert payload["brief"] == brief


def test_pipeline_done_empty_brief():
    result = _pipeline_done("")
    payload = json.loads(result["data"])
    assert payload["type"] == "pipeline_done"
    assert payload["brief"] == ""


# --- _error ---

def test_error_event():
    result = _error("find_competitors", "Search failed")
    payload = json.loads(result["data"])
    assert payload["type"] == "error"
    assert payload["step"] == "find_competitors"
    assert payload["message"] == "Search failed"


# --- SYSTEM_PROMPT ---

def test_system_prompt_mentions_all_pipeline_tools():
    required_mentions = [
        "clarify_idea",
        "define_target_market",
        "find_competitors",
        "stress_test_assumption",
        "estimate_market_size",
        "identify_risks",
        "generate_brief",
        "web_search",
    ]
    for tool in required_mentions:
        assert tool in SYSTEM_PROMPT, f"System prompt does not mention '{tool}'"


def test_system_prompt_enforces_order():
    # The pipeline tools should appear in the correct sequence in the prompt
    order = [
        "clarify_idea",
        "define_target_market",
        "find_competitors",
        "stress_test_assumption",
        "estimate_market_size",
        "identify_risks",
        "generate_brief",
    ]
    positions = [SYSTEM_PROMPT.index(name) for name in order]
    assert positions == sorted(positions), "System prompt tools are not in pipeline order"
