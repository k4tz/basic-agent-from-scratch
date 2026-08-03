# ---------------------------------------------------------------------------
# Define tools -- both the JSON schema (for the LLM) and the actual
# Python function.
# ---------------------------------------------------------------------------

def get_weather(location: str) -> str:
    """Fake weather lookup -- to stimulate weather lookup tool."""
    fake_db = {
        "delhi": "38C, hazy, humid",
        "london": "17C, drizzling",
        "tokyo": "29C, sunny",
    }
    return fake_db.get(location.lower(), f"No data for {location}, assume 25C and clear.")


def calculator(expression: str) -> str:
    """Evaluates a simple arithmetic expression. Unsafe eval for demo purposes only."""
    try:
        # NOTE: eval() is dangerous in real code, only here for learning
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Error evaluating expression: {e}"

# mapping tools to names for LLM
AVAILABLE_FUNCTIONS = {
    "get_weather": get_weather,
    "calculator": calculator,
}

# This is the JSON schema the LLM sees, describing what tools exist and
# what arguments they take. Here is using OpenAI "tools" format
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City name, e.g. 'Delhi' or 'Tokyo'",
                    }
                },
                "required": ["location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a basic arithmetic expression, e.g. '12 * (3 + 4)'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A valid Python arithmetic expression",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]