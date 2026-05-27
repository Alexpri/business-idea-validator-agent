TOOL_DEFINITIONS = [
    {
        "name": "web_search",
        "description": "Search the web for real-world data about markets, competitors, and trends. Use this before find_competitors and estimate_market_size.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "clarify_idea",
        "description": "Commit a single-sentence business hypothesis that precisely frames the raw user input.",
        "input_schema": {
            "type": "object",
            "properties": {
                "hypothesis": {
                    "type": "string",
                    "description": "A single, precise business hypothesis sentence (e.g. 'X helps Y do Z by doing W').",
                }
            },
            "required": ["hypothesis"],
        },
    },
    {
        "name": "define_target_market",
        "description": "Commit the primary customer segment, their demographics, core pain point, and current alternative.",
        "input_schema": {
            "type": "object",
            "properties": {
                "segment": {"type": "string", "description": "Primary customer segment name"},
                "demographics": {"type": "string", "description": "Key demographic characteristics"},
                "pain": {"type": "string", "description": "Core pain point or unmet need"},
                "current_alternative": {"type": "string", "description": "What they currently use or do instead"},
            },
            "required": ["segment", "demographics", "pain", "current_alternative"],
        },
    },
    {
        "name": "find_competitors",
        "description": "Commit 3–5 competitors or alternatives, including their type and key weakness your idea could exploit.",
        "input_schema": {
            "type": "object",
            "properties": {
                "competitors": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "type": {
                                "type": "string",
                                "enum": ["direct", "indirect", "diy"],
                            },
                            "weakness": {"type": "string"},
                        },
                        "required": ["name", "type", "weakness"],
                    },
                    "minItems": 3,
                    "maxItems": 5,
                }
            },
            "required": ["competitors"],
        },
    },
    {
        "name": "stress_test_assumption",
        "description": "Commit the single core assumption this business depends on, with supporting/disproving evidence and a validation method.",
        "input_schema": {
            "type": "object",
            "properties": {
                "assumption": {
                    "type": "string",
                    "description": "The core assumption stated as: 'This idea only works if [X] is true.'",
                },
                "evidence_for": {
                    "type": "string",
                    "description": "Evidence or reasoning that supports this assumption being true.",
                },
                "evidence_against": {
                    "type": "string",
                    "description": "Evidence or reasoning that could disprove this assumption.",
                },
                "validation_method": {
                    "type": "string",
                    "description": "The fastest, cheapest way to test whether this assumption holds.",
                },
            },
            "required": ["assumption", "evidence_for", "evidence_against", "validation_method"],
        },
    },
    {
        "name": "estimate_market_size",
        "description": "Commit a TAM/SAM/SOM breakdown with the reasoning behind each number.",
        "input_schema": {
            "type": "object",
            "properties": {
                "tam": {
                    "type": "string",
                    "description": "Total Addressable Market — dollar figure and how you derived it.",
                },
                "sam": {
                    "type": "string",
                    "description": "Serviceable Addressable Market — dollar figure and how you derived it.",
                },
                "som": {
                    "type": "string",
                    "description": "Serviceable Obtainable Market — realistic 3-year capture and how you derived it.",
                },
                "reasoning": {
                    "type": "string",
                    "description": "Key assumptions and data points behind the estimates.",
                },
            },
            "required": ["tam", "sam", "som", "reasoning"],
        },
    },
    {
        "name": "identify_risks",
        "description": "Commit the top 3 risks most likely to kill this business, each with a concrete mitigation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "risks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "risk": {"type": "string", "description": "What the risk is"},
                            "why_it_matters": {"type": "string", "description": "Why this could be fatal"},
                            "mitigation": {"type": "string", "description": "One concrete action to reduce this risk"},
                        },
                        "required": ["risk", "why_it_matters", "mitigation"],
                    },
                    "minItems": 3,
                    "maxItems": 3,
                }
            },
            "required": ["risks"],
        },
    },
    {
        "name": "generate_brief",
        "description": "Compose and commit the final one-page Markdown brief from all prior pipeline outputs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "markdown": {
                    "type": "string",
                    "description": (
                        "The complete one-page brief in Markdown. "
                        "Must follow this exact structure:\n\n"
                        "# Business idea brief: [Hypothesis]\n\n"
                        "## Target market\n"
                        "**Segment:** ...\n"
                        "**Core pain:** ...\n"
                        "**Current alternative:** ...\n\n"
                        "## Competitors\n"
                        "| Name | Type | Key weakness |\n"
                        "|------|------|-------------|\n"
                        "| ... | Direct | ... |\n\n"
                        "## Core assumption\n"
                        "> This idea only works if [X] is true.\n\n"
                        "**Evidence for:** ...\n"
                        "**How to validate:** ...\n\n"
                        "## Market size\n"
                        "- **TAM:** $Xbn — [reasoning]\n"
                        "- **SAM:** $Xm — [reasoning]\n"
                        "- **SOM:** $Xm — [reasoning]\n\n"
                        "## Top 3 risks\n"
                        "1. **[Risk name]** — [why it matters] → Mitigation: ...\n"
                        "2. ...\n"
                        "3. ...\n\n"
                        "## Verdict\n"
                        "**[Promising / Needs validation / High risk]**\n"
                        "[2–3 sentence summary of the overall picture]"
                    ),
                }
            },
            "required": ["markdown"],
        },
    },
]


def handle_pipeline_tool(name: str, inputs: dict) -> dict:
    """Pipeline step tools are identity handlers — Claude fills in the values, we capture them."""
    return inputs
