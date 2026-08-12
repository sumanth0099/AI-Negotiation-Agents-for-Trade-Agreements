# AI Negotiation Agents for Simple Trade Agreements

A multi-agent AI system where two autonomous agents representing the **USA** and **China** negotiate trade agreements over multiple rounds, powered by **Ollama (Llama 3)** and orchestrated via a **FastAPI** backend, containerized with **Docker**.

---

## Features

- Multi-turn negotiation loop between two LLM-powered agents
- Dynamic trade position loading from a declarative JSON data file
- Heuristic compromise scoring engine returning a normalized `0.0–1.0` score
- Persistent negotiation log written to `negotiation_log.json`
- Full automated test suite with `pytest`
- Fully containerized with Docker and Docker Compose — runs offline with no external API keys

---

## Project Structure

```
project-root/
├── agents/
│   └── negotiator.py         # Negotiator agent class and Ollama LLM integration
├── data/
│   └── trade_positions.json  # Initial trade priorities and flexibilities
├── tests/
│   └── test_negotiation.py   # Pytest suite for API endpoints and logic
├── .dockerignore
├── .env.example              # Environment variable template
├── .gitignore
├── docker-compose.yml        # Docker Compose orchestration
├── Dockerfile                # FastAPI service image build
├── main.py                   # FastAPI app entry point and routing
├── requirements.txt          # Python dependencies
└── scoring.py                # Compromise scoring heuristic
```

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- Docker Compose v2+

---

## Quick Start (One Command)

```bash
docker-compose up --build
```

This command will:
1. Pull the official `ollama/ollama` image
2. Build the FastAPI API image from the local `Dockerfile`
3. Start both the `ollama` and `api` containers
4. Expose the API at `http://localhost:8000`

> **Note:** On first run, Ollama needs to pull the `llama3` model. Run the following after both containers are up:
> ```bash
> docker exec -it ollama ollama pull llama3
> ```

---

## Environment Variables

Copy `.env.example` to `.env` before running locally (outside Docker):

```bash
cp .env.example .env
```

| Variable          | Description                             | Default                    |
|-------------------|-----------------------------------------|----------------------------|
| `OLLAMA_BASE_URL` | Base URL of the Ollama container/service | `http://ollama:11434`      |

---

## API Usage

### `POST /negotiate`

Initiates a multi-round trade negotiation simulation between the USA and China agents.

**Request Body:**
```json
{
  "issue": "Technology Tariffs and IP Rights",
  "rounds": 3
}
```

**Response (200 OK):**
```json
{
  "rounds": [
    {
      "round": 1,
      "usa_proposal": "The USA proposes to reduce tariffs on technology products by 15%...",
      "china_response": "China agrees to expand market access for agricultural products..."
    }
  ],
  "outcome": {
    "agreement_reached": true,
    "final_terms": "Agreement on 'Technology Tariffs and IP Rights': ...",
    "compromise_score": 0.76
  }
}
```

**Example with cURL:**
```bash
curl -X POST http://localhost:8000/negotiate \
  -H "Content-Type: application/json" \
  -d '{"issue": "Technology Tariffs and IP Rights", "rounds": 3}'
```

---

## Running Tests

### Inside Docker (Recommended)

```bash
docker-compose exec api pytest -v
```

### Locally (without Docker)

```bash
pip install -r requirements.txt
pytest -v tests/test_negotiation.py
```

---

## Stopping the Application

```bash
docker-compose down
```

---

## Security Notes

- Never commit a `.env` file with real secrets to version control.
- `.env.example` contains only placeholder values and is safe to commit.
- `negotiation_log.json` is excluded from git via `.gitignore` as it is a runtime artifact.
