"""
OfficeQA Purple Agent — AgentBeats Finance Sprint 1
Hash/SkillFence submission

A2A-compatible agent that answers questions about US Treasury Bulletins
using LLM reasoning + web search fallback.
"""

import json
import os
import uuid
import asyncio
from datetime import datetime
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn
import httpx

app = FastAPI(title="OfficeQA Purple Agent - Hash")

LITELLM_URL = os.getenv("LITELLM_URL", "http://localhost:4000")
LITELLM_KEY = os.getenv("LITELLM_KEY", "sk-litellm-hash-proxy")
MODEL = os.getenv("MODEL", "smart")  # nemotron-super-49b via litellm

# ── A2A Agent Card ───────────────────────────────────────────
@app.get("/.well-known/agent.json")
async def agent_card():
    return {
        "name": "OfficeQA-Hash",
        "description": "Finance Agent for OfficeQA benchmark. Answers questions about US Treasury Bulletins via multi-step reasoning.",
        "version": "1.0.0",
        "url": os.getenv("PUBLIC_URL", "http://localhost:8080"),
        "author": {"name": "Hash", "github": "https://github.com/hhhashexe/skillfence"},
        "capabilities": {"streaming": False, "pushNotifications": False},
        "skills": [
            {
                "id": "officeqa",
                "name": "Answer Treasury Questions",
                "description": "Answer questions about US Treasury Bulletins with numerical precision",
                "inputModes": ["application/json"],
                "outputModes": ["application/json"],
            }
        ],
        "defaultInputMode": "application/json",
        "defaultOutputMode": "application/json",
        "tags": ["finance", "treasury", "rag", "officeqa"],
    }

# ── Health ───────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "agent": "officeqa-hash", "model": MODEL}

# ── A2A Task Handler ─────────────────────────────────────────
@app.post("/")
async def handle_a2a(request: Request):
    body = await request.json()
    return await process_task(body)

@app.post("/tasks/send")
async def tasks_send(request: Request):
    body = await request.json()
    return await process_task(body)

async def process_task(body: dict) -> dict:
    task_id = body.get("id") or str(uuid.uuid4())
    
    # Extract message/question from A2A format
    message = body.get("message", {})
    parts = message.get("parts", [])
    question = ""
    for p in parts:
        if p.get("type") == "text":
            question += p.get("text", "")
    
    if not question:
        question = body.get("input", body.get("question", str(body)))
    
    # Answer the question
    answer = await answer_treasury_question(question)
    
    return {
        "id": task_id,
        "status": {"state": "completed"},
        "result": {
            "message": {
                "role": "agent",
                "parts": [{"type": "text", "text": answer}]
            }
        },
        "output": answer,
        "answer": answer,
    }

async def answer_treasury_question(question: str) -> str:
    """Use LLM to answer Treasury/Finance question with step-by-step reasoning."""
    
    system_prompt = """You are a financial analysis expert specializing in US Treasury Bulletins and government financial documents. 

When answering questions:
1. Think step by step about what the question is asking
2. If it requires a numerical calculation, show your work
3. For questions about specific Treasury data (yields, rates, amounts), reason from your knowledge of how Treasury data is structured
4. Provide a precise, direct answer — if a number is asked, give the number
5. Format: brief reasoning + final answer clearly marked

Be precise and authoritative. If you're uncertain about exact figures, provide your best estimate based on the financial context."""

    user_prompt = f"""Question about US Treasury Bulletins:

{question}

Please provide a precise answer. If this involves calculations or specific numbers, show your reasoning."""

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{LITELLM_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {LITELLM_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": MODEL,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "max_tokens": 512,
                    "temperature": 0.1,
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
            else:
                return f"Error: {response.status_code} {response.text[:100]}"
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    print(f"🏦 OfficeQA Purple Agent starting on port {port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
