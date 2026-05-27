import json
import logging
import os
from collections.abc import AsyncGenerator
from dotenv import load_dotenv
import anthropic

logger = logging.getLogger(__name__)

from prompts import SYSTEM_PROMPT, STEP_METADATA
from tools import TOOL_DEFINITIONS, handle_pipeline_tool
from search import tavily_search

load_dotenv()

client = anthropic.AsyncAnthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

PIPELINE_TOOLS = {t["name"] for t in TOOL_DEFINITIONS} - {"web_search"}


def _sse(data: dict) -> dict:
    return {"data": json.dumps(data)}


def _step_start(name: str) -> dict:
    meta = STEP_METADATA.get(name, {"display": name, "description": ""})
    print('----meta', meta["display"], meta)
    return _sse({"type": "step_start", "step": name, "display": meta["display"], "description": meta["description"]})


def _token(text: str) -> dict:
    return _sse({"type": "token", "text": text})


def _step_done(name: str, result: dict) -> dict:
    return _sse({"type": "step_done", "step": name, "result": result})


def _pipeline_done(brief: str) -> dict:
    return _sse({"type": "pipeline_done", "brief": brief})


def _error(step: str, message: str) -> dict:
    return _sse({"type": "error", "step": step, "message": message})


async def execute_tool(name: str, inputs: dict) -> dict | str:
    if name == "web_search":
        return tavily_search(inputs["query"])
    return handle_pipeline_tool(name, inputs)


async def run_pipeline(idea: str) -> AsyncGenerator[dict, None]:
    messages = [{"role": "user", "content": idea}]
    accumulated: dict[str, dict] = {}

    try:
        while True:
            tool_use_blocks: list[anthropic.types.ToolUseBlock] = []
            current_tool_name: str | None = None

            async with client.messages.stream(
                model="claude-sonnet-4-6",
                system=SYSTEM_PROMPT,
                tools=TOOL_DEFINITIONS,
                messages=messages,
                max_tokens=2048,
            ) as stream:
                async for event in stream:
                    event_type = event.type
                    print('----event.TYPE', event.type)
                    print('---event', event)

                    if event_type == "content_block_start":
                        block = event.content_block
                        if block.type == "tool_use":
                            current_tool_name = block.name
                            yield _step_start(block.name)

                    elif event_type == "content_block_delta":
                        delta = event.delta
                        if delta.type == "text_delta" and delta.text:
                            print('----delta.text', delta.text)
                            yield _token(delta.text)

                    elif event_type == "content_block_stop":
                        current_tool_name = None

                response = await stream.get_final_message()

            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue

                try:
                    result = await execute_tool(block.name, block.input)
                except Exception as exc:
                    logger.error("Tool '%s' failed: %s", block.name, exc, exc_info=True)
                    yield _error(block.name, str(exc))
                    return

                if block.name in PIPELINE_TOOLS:
                    accumulated[block.name] = result
                    yield _step_done(block.name, result)

                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result if isinstance(result, str) else json.dumps(result),
                    }
                )

            if not tool_results:
                # Claude finished without calling any more tools
                break

            messages.append({"role": "user", "content": tool_results})

    except Exception as exc:
        logger.error("Pipeline failed: %s", exc, exc_info=True)
        yield _error("pipeline", str(exc))
        return

    brief = accumulated.get("generate_brief", {}).get("markdown", "")
    yield _pipeline_done(brief)
