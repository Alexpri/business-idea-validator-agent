"""Unit tests for tool definitions and handlers."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import TOOL_DEFINITIONS, handle_pipeline_tool


EXPECTED_TOOL_NAMES = {
    "web_search",
    "clarify_idea",
    "define_target_market",
    "find_competitors",
    "stress_test_assumption",
    "estimate_market_size",
    "identify_risks",
    "generate_brief",
}


def test_all_tools_present():
    names = {t["name"] for t in TOOL_DEFINITIONS}
    assert names == EXPECTED_TOOL_NAMES


def test_tool_schema_structure():
    for tool in TOOL_DEFINITIONS:
        assert "name" in tool, f"Tool missing 'name': {tool}"
        assert "description" in tool, f"Tool '{tool['name']}' missing 'description'"
        assert "input_schema" in tool, f"Tool '{tool['name']}' missing 'input_schema'"

        schema = tool["input_schema"]
        assert schema["type"] == "object"
        assert "properties" in schema
        assert "required" in schema
        assert isinstance(schema["required"], list)
        assert len(schema["required"]) > 0, f"Tool '{tool['name']}' has no required fields"


def test_required_fields_exist_in_properties():
    for tool in TOOL_DEFINITIONS:
        schema = tool["input_schema"]
        for field in schema["required"]:
            assert field in schema["properties"], (
                f"Tool '{tool['name']}': required field '{field}' missing from properties"
            )


def test_handle_pipeline_tool_is_identity():
    inputs = {"hypothesis": "A platform connecting X with Y"}
    result = handle_pipeline_tool("clarify_idea", inputs)
    assert result == inputs


def test_handle_pipeline_tool_preserves_nested():
    inputs = {
        "competitors": [
            {"name": "Acme", "type": "direct", "weakness": "too expensive"}
        ]
    }
    result = handle_pipeline_tool("find_competitors", inputs)
    assert result == inputs
    assert result["competitors"][0]["name"] == "Acme"


def test_web_search_tool_has_query_field():
    ws = next(t for t in TOOL_DEFINITIONS if t["name"] == "web_search")
    assert "query" in ws["input_schema"]["properties"]
    assert "query" in ws["input_schema"]["required"]


def test_generate_brief_has_markdown_field():
    gb = next(t for t in TOOL_DEFINITIONS if t["name"] == "generate_brief")
    assert "markdown" in gb["input_schema"]["properties"]
    assert "markdown" in gb["input_schema"]["required"]


def test_generate_brief_description_contains_template_sections():
    gb = next(t for t in TOOL_DEFINITIONS if t["name"] == "generate_brief")
    desc = gb["input_schema"]["properties"]["markdown"]["description"]
    for section in ("Target market", "Competitors", "Core assumption", "Market size", "Top 3 risks", "Verdict"):
        assert section in desc, f"generate_brief description missing section: '{section}'"


def test_find_competitors_array_constraints():
    fc = next(t for t in TOOL_DEFINITIONS if t["name"] == "find_competitors")
    arr = fc["input_schema"]["properties"]["competitors"]
    assert arr["type"] == "array"
    assert arr["minItems"] == 3
    assert arr["maxItems"] == 5


def test_identify_risks_exactly_three():
    ir = next(t for t in TOOL_DEFINITIONS if t["name"] == "identify_risks")
    arr = ir["input_schema"]["properties"]["risks"]
    assert arr["minItems"] == 3
    assert arr["maxItems"] == 3
