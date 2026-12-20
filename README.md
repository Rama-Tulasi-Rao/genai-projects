# Streaming LLM Chat

A chat app built on an OpenAI-compatible LLM API (Groq, `openai/gpt-oss-120b`), with a terminal version and a web version.

## Features

| Feature | Terminal (`chat.py`) | Web (`api.py`) |
|---|---|---|
| System prompt | Yes | Yes |
| Conversation history (recent messages only) | Yes | Yes |
| Streaming replies | Yes | Yes |
| Token and cost tracking | Yes | No |
| Retries with exponential backoff | Yes | Library defaults |
| Input validation | Skips empty input | Role and length limits |

## Run

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Then create a `.env` file in this folder:

```
BASE_URL=https://api.groq.com/openai/v1
API_KEY=your-key-here
MODEL=openai/gpt-oss-120b
SYSTEM_PROMPT=You are a helpful, concise assistant.
PRICE_IN_PER_M=0
PRICE_OUT_PER_M=0
```

Terminal version:

```powershell
python chat.py
```

Web version, then open http://127.0.0.1:8000:

```powershell
uvicorn api:app --reload
```

The web version has no login or rate limit, so run it locally only.

## What broke and how I fixed it

| Problem | Cause | Fix |
|---|---|---|
| `400` on the second message | `"assistant"` was misspelled as a role | Corrected the spelling |
| `400` on the first message | A trailing comma turned the message list into a tuple | Removed the comma |
| `TypeError` after an API error | `return` was indented inside the retry loop | Moved it outside the loop |
| Prompt tokens jumped to about 3,000 | One very long reply stayed in history | Capped reply length |
| `ModuleNotFoundError: fastapi` | Packages not installed in the virtual environment | Installed from `requirements.txt` |
