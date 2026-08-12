import os
import json
import logging
import httpx
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class Negotiator:
    def __init__(self, country: str, positions: dict, ollama_url: str):
        self.country = country.lower()
        self.positions = positions.get(self.country, positions)
        self.ollama_url = ollama_url.rstrip("/") if ollama_url else "http://localhost:11434"
        self.model = os.getenv("OLLAMA_MODEL", "llama3")

    async def generate_response(self, prompt: str) -> str:
        endpoint = f"{self.ollama_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3
            }
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(endpoint, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    text = data.get("response", "").strip()
                    if text.startswith("```"):
                        lines = text.splitlines()
                        if lines[0].startswith("```"):
                            lines = lines[1:]
                        if lines and lines[-1].startswith("```"):
                            lines = lines[:-1]
                        text = "\n".join(lines).strip()
                    if text:
                        return text
        except Exception as e:
            logger.warning(f"Ollama request failed ({e}). Using fallback response.")

        return self._generate_fallback_response()

    def _generate_fallback_response(self) -> str:
        priorities = self.positions.get("priorities", [])
        priorities_str = " and ".join(priorities) if priorities else "our trade priorities"

        if "usa" in self.country:
            return (
                f"As the USA representative, we propose to {priorities_str.lower()}. "
                "We are willing to offer a 10% tariff reduction in exchange for firm compliance commitments."
            )
        else:
            return (
                f"China proposes to {priorities_str.lower()}. "
                "We accept partial terms and agree to lower restrictions if market access is guaranteed."
            )

    async def make_proposal(self, issue: str, history: List[Dict[str, Any]]) -> str:
        priorities = self.positions.get("priorities", [])
        flexibility = self.positions.get("flexibility", {})

        if history:
            history_lines = []
            for h in history:
                round_num = h.get("round", "")
                usa_p = h.get("usa_proposal", "")
                china_r = h.get("china_response", "")
                history_lines.append(f"Round {round_num}: USA proposed: '{usa_p}' | China responded: '{china_r}'")
            history_str = "\n".join(history_lines)
        else:
            history_str = "No prior rounds. This is the initial proposal."

        prompt = (
            f"You are the official lead negotiator representing {self.country.upper()} in bilateral trade talks.\n"
            f"Negotiation Issue: {issue}\n"
            f"Your Key Priorities: {json.dumps(priorities)}\n"
            f"Your Flexibility Limits: {json.dumps(flexibility)}\n\n"
            f"Negotiation History:\n{history_str}\n\n"
            f"Instructions:\n"
            f"1. Generate your next proposal/response for {self.country.upper()}.\n"
            f"2. You MUST explicitly reference your key priorities ({', '.join(priorities)}).\n"
            f"3. Keep your response concise (1 to 2 sentences).\n"
            f"4. Do NOT include introductory filler like 'Here is my proposal:' or markdown tags. Output ONLY the proposal text."
        )

        return await self.generate_response(prompt)
