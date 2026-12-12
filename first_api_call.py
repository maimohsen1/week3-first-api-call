"""Week 3: first chat-completion call, with token counts and estimated cost."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

# ---------------- Settings: change PROVIDER to "gemini" to switch ----------------
PROVIDER = "openai"

# Prices are US dollars per 1 million tokens: (input price, output price).
PROVIDERS = {
    "openai": {
        "key_name": "OPENAI_API_KEY",
        "base_url": None,  # None = the library's default
        "models": {
            "gpt-6-luna": (0.10, 0.50),
            "gpt-6.1-sol": (2.00, 10.00),
        },
    },
    "gemini": {
        "key_name": "GEMINI_API_KEY",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "models": {
            "gemini-3.1-flash-lite": (0.25, 1.50),
            "gemini-3.5-flash-lite": (0.30, 2.50),
        },
    },
}

SYSTEM_PROMPT = (
    "You are a patient AI tutor. Explain ideas in simple English, "
    "give one everyday example, and stay under 120 words."
)
USER_PROMPT = "What is the difference between an interpretable model and an explainable one?"

FOLDER = Path(__file__).resolve().parent
report = []  # every printed line is also saved to output.txt


def show(text=""):
    print(text)
    report.append(text)


def estimate_cost(input_tokens, output_tokens, prices):
    input_price, output_price = prices
    return (input_tokens * input_price + output_tokens * output_price) / 1_000_000


def call_model(client, model, prices):
    """Send one request, show the answer, the tokens and the cost. Return the cost."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT},
        ],
    )

    show(response.choices[0].message.content)
    show()
    show(f"Model: {model}")

    usage = response.usage
    if usage is None:
        show("No token counts came back, so the cost cannot be estimated. Try another model.")
        return None

    show(f"Input tokens: {usage.prompt_tokens}")
    show(f"Output tokens: {usage.completion_tokens}")
    show(f"Total tokens: {usage.total_tokens}")

    cost = estimate_cost(usage.prompt_tokens, usage.completion_tokens, prices)
    show(f"Estimated cost: ${cost:.6f} (about ${cost * 1000:.2f} per 1,000 calls)")

    hidden = usage.total_tokens - usage.prompt_tokens - usage.completion_tokens
    if hidden > 0:
        show(f"Note: {hidden} extra tokens (e.g. thinking) are in the total but not in this estimate.")
    return cost


def main():
    # Avoid a crash if the console cannot print some character in the answer.
    sys.stdout.reconfigure(errors="replace")

    config = PROVIDERS[PROVIDER]
    load_dotenv(FOLDER / ".env")
    api_key = os.getenv(config["key_name"])
    if not api_key:
        sys.exit(f"Missing key: add {config['key_name']}=your-key to the .env file next to this script.")

    client = OpenAI(api_key=api_key, base_url=config["base_url"])

    costs = {}
    for model, prices in config["models"].items():
        show(f"===== {model} =====")
        try:
            cost = call_model(client, model, prices)
        except OpenAIError as error:
            show(f"The call to {model} failed: {error}")
            cost = None
        if cost is not None:
            costs[model] = cost
        show()

    if len(costs) == 2:
        (first, first_cost), (second, second_cost) = costs.items()
        show(f"Comparison: {second} cost {second_cost / first_cost:.1f}x as much as {first} for this prompt.")

    if costs:
        (FOLDER / "output.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
        print("Saved a copy to output.txt")


if __name__ == "__main__":
    main()
