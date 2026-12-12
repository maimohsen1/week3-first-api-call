# Week 3 Assignment: Your First API Call

A Python script that sends a system prompt and a user prompt to a chat-completion
endpoint, prints the answer, reports the token counts and estimates the cost.
It runs the same prompt on two models so their costs can be compared.

## Setup (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Put your real key in `.env`, then run:

```
python first_api_call.py
```

The output is printed and saved to `output.txt`.

## Cost formula

`(input tokens x input price + output tokens x output price) / 1,000,000`

| Model | Input ($/1M) | Output ($/1M) |
|---|---|---|
| gpt-6-luna | 0.10 | 0.50 |
| gpt-6.1-sol | 2.00 | 10.00 |
| gemini-3.1-flash-lite | 0.25 | 1.50 |
| gemini-3.5-flash-lite | 0.30 | 2.50 |

Prices checked on 12 December 2026. Set `PROVIDER = "gemini"` in the script to use Gemini.
