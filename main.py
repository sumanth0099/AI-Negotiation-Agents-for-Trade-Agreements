import json
import os
import logging
from typing import List, Dict, Any
from fastapi import FastAPI
from pydantic import BaseModel, Field
from agents.negotiator import Negotiator
from scoring import calculate_compromise

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Trade Negotiation Agents API")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "trade_positions.json")
LOG_PATH = os.path.join(BASE_DIR, "negotiation_log.json")


def load_trade_positions() -> Dict[str, Any]:
    if os.path.exists(DATA_PATH):
        try:
            with open(DATA_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading {DATA_PATH}: {e}")
    return {}


class NegotiateRequest(BaseModel):
    issue: str = Field(..., description="The negotiation topic or issue")
    rounds: int = Field(default=3, ge=1, description="Number of negotiation rounds to execute")


class OutcomeResponse(BaseModel):
    agreement_reached: bool
    final_terms: str
    compromise_score: float


class NegotiateResponse(BaseModel):
    rounds: List[Dict[str, Any]]
    outcome: OutcomeResponse


@app.post("/negotiate", response_model=NegotiateResponse)
async def negotiate(request: NegotiateRequest):
    positions = load_trade_positions()
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    usa_agent = Negotiator("usa", positions, ollama_url)
    china_agent = Negotiator("china", positions, ollama_url)

    history = []

    for i in range(1, request.rounds + 1):
        usa_proposal = await usa_agent.make_proposal(request.issue, history)

        current_context = history + [{
            "round": i,
            "usa_proposal": usa_proposal,
            "china_response": ""
        }]

        china_response = await china_agent.make_proposal(request.issue, current_context)

        round_entry = {
            "round": i,
            "usa_proposal": usa_proposal,
            "china_response": china_response
        }
        history.append(round_entry)

    score = calculate_compromise(history, positions)
    agreement_reached = bool(score >= 0.5)

    if history:
        final_terms = (
            f"Agreement on '{request.issue}': USA agreed to '{history[-1]['usa_proposal']}' "
            f"and China agreed to '{history[-1]['china_response']}'."
        )
    else:
        final_terms = f"No terms reached on '{request.issue}'."

    outcome = {
        "agreement_reached": agreement_reached,
        "final_terms": final_terms,
        "compromise_score": score
    }

    response_payload = {
        "rounds": history,
        "outcome": outcome
    }

    try:
        existing_logs = []
        if os.path.exists(LOG_PATH):
            with open(LOG_PATH, "r", encoding="utf-8") as f:
                try:
                    existing_logs = json.load(f)
                    if not isinstance(existing_logs, list):
                        existing_logs = [existing_logs]
                except Exception:
                    existing_logs = []
        existing_logs.append(response_payload)
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            json.dump(existing_logs, f, indent=2)
    except Exception as e:
        logger.error(f"Failed to append negotiation log: {e}")

    return response_payload
