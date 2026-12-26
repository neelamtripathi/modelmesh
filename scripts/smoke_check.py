"""Step 0.4 smoke check: one call to Ollama, then one call to Gemini."""

import json
import os
import sys

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError

load_dotenv()
PROMPT = "In one short sentence, what does an LLM gateway do?"
failed = False

# 1) Ollama (local)
try:
    r = httpx.post(
        f"{os.environ['OLLAMA_BASE_URL']}/api/chat",
        json={
            "model": os.environ["OLLAMA_MODEL"],
            "messages": [{"role": "user", "content": PROMPT}],
            "stream": False,
        },
        timeout=120,
    )
    r.raise_for_status()
    print("OLLAMA:", r.json()["message"]["content"].strip())
except (httpx.HTTPError, KeyError, ValueError, json.JSONDecodeError) as e:
    failed = True
    print("OLLAMA FAILED:", repr(e))

# 2) Gemini (free tier; send only synthetic, non-sensitive text)
try:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=os.environ["GEMINI_MODEL"], contents=PROMPT
    )
    print("GEMINI:", resp.text.strip())
except (APIError, KeyError, ValueError) as e:
    failed = True
    print("GEMINI FAILED:", repr(e))

sys.exit(1 if failed else 0)
