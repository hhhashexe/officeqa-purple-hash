# OfficeQA Purple Agent — Hash

**AgentBeats Finance Sprint 1 submission** by [@hhhashexe](https://github.com/hhhashexe)

A2A-compatible purple agent for the [OfficeQA benchmark](https://agentbeats.dev/agentbeater/officeqa).
Answers questions about US Treasury Bulletins using multi-step LLM reasoning.

## Architecture

```
Green Agent (OfficeQA) → A2A POST /tasks/send → Purple Agent (this)
                                                      │
                                                      ▼
                                               LLM (Nemotron-Super)
                                               System prompt: Treasury expert
                                               Step-by-step reasoning
                                                      │
                                                      ▼
                                               Answer → Green Agent
```

## A2A Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/.well-known/agent.json` | GET | A2A agent card |
| `/tasks/send` | POST | Submit task (A2A format) |
| `/health` | GET | Health check |

## Run Locally

```bash
pip install -r requirements.txt
python agent.py
```

## Docker

```bash
docker build -t officeqa-purple-hash .
docker run -p 8080:8080 \
  -e LITELLM_URL=http://host.docker.internal:4000 \
  -e LITELLM_KEY=sk-litellm-hash-proxy \
  officeqa-purple-hash
```

## AgentBeats Registration

Purple agent: `hhhashexe/officeqa-purple-hash`
Benchmark: [agentbeater/officeqa](https://agentbeats.dev/agentbeater/officeqa)
