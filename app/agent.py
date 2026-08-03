from dotenv import dotenv_values
import json
import requests
from tools import AVAILABLE_FUNCTIONS, TOOLS_SCHEMA

config = dotenv_values()

# This project is for understanding agents at fundamental level, using locally 
# running AI with llama-server

# ---------------------------------------------------------------------------
# Defining the function that actually talks to llama-server
# ---------------------------------------------------------------------------

def call_llm(messages, tools=None):
    """Send the conversation so far to llama-server and get the model's response."""
    payload = {
        "model": "local-model",  # llama-server ignores this / uses whatever is loaded
        "messages": messages,
        "temperature": 0.2,
    }
    if tools:
        payload["tools"] = tools

    response = requests.post(config['LLAMA_SERVER_URL'], json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()

    # OpenAI-format response: the actual message is buried in choices[0].message
    return data["choices"][0]["message"]


# ---------------------------------------------------------------------------
# Build the agent loop itself
# ---------------------------------------------------------------------------

def run_agent(user_input: str, max_turns: int = 6):
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant with access to tools. "
                "Use tools when they help answer the question accurately. "
                "Do not guess numbers or weather -- call the tool instead."
            ),
        },
        {"role": "user", "content": user_input},
    ]

    for turn in range(max_turns):
        print(f"\n--- Turn {turn + 1}: sending {len(messages)} messages to the model ---")

        assistant_message = call_llm(messages, tools=TOOLS_SCHEMA)
        messages.append(assistant_message)

        tool_calls = assistant_message.get("tool_calls")

        if not tool_calls:
            # No tool call means the model thinks it's done -- final answer.
            print("\n[Model gave a final answer, no tool call requested]")
            return assistant_message.get("content", "")

        # The model wants to call one or more tools. Execute each one.
        for tool_call in tool_calls:
            fn_name = tool_call["function"]["name"]
            fn_args_raw = tool_call["function"]["arguments"]

            try:
                fn_args = json.loads(fn_args_raw)
            except json.JSONDecodeError:
                fn_args = {}

            print(f"[Tool call requested] {fn_name}({fn_args})")

            fn = AVAILABLE_FUNCTIONS.get(fn_name)
            if fn is None:
                result = f"Error: no such tool '{fn_name}'"
            else:
                result = fn(**fn_args)

            print(f"[Tool result] {result}")

            # Feed the tool's result back into the conversation so the model
            # can see it on the next turn. This is the crucial "close the loop" step.
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": str(result),
                }
            )

    return "Max turns reached without a final answer."


if __name__ == "__main__":
    question = "What's the weather in Delhi, and what is 23 * 17 + 5?"
    final_answer = run_agent(question)
    print("\n=== FINAL ANSWER ===")
    print(final_answer)