import sys
import os
import json
import pytest

from fastapi.testclient import TestClient
from main import app, LOG_PATH, DATA_PATH

client = TestClient(app)


def test_negotiate_endpoint_rounds_three():
    payload = {
        "issue": "Technology Tariffs and IP Rights",
        "rounds": 3
    }
    response = client.post("/negotiate", json=payload)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"

    data = response.json()
    assert "rounds" in data
    assert "outcome" in data
    assert isinstance(data["rounds"], list)
    assert len(data["rounds"]) == 3, f"Expected exactly 3 rounds, got {len(data['rounds'])}"


def test_negotiate_endpoint_rounds_one():
    payload = {
        "issue": "Agricultural Subsidies",
        "rounds": 1
    }
    response = client.post("/negotiate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["rounds"]) == 1


def test_round_objects_schema():
    payload = {
        "issue": "Semiconductor Import Limits",
        "rounds": 2
    }
    response = client.post("/negotiate", json=payload)
    assert response.status_code == 200
    data = response.json()

    for round_obj in data["rounds"]:
        assert "round" in round_obj
        assert "usa_proposal" in round_obj
        assert "china_response" in round_obj
        assert isinstance(round_obj["usa_proposal"], str) and len(round_obj["usa_proposal"].strip()) > 0
        assert isinstance(round_obj["china_response"], str) and len(round_obj["china_response"].strip()) > 0


def test_outcome_object_schema():
    payload = {
        "issue": "Cross-Border Data Transfer",
        "rounds": 2
    }
    response = client.post("/negotiate", json=payload)
    assert response.status_code == 200
    data = response.json()
    outcome = data.get("outcome", {})

    assert "agreement_reached" in outcome
    assert "final_terms" in outcome
    assert "compromise_score" in outcome

    assert isinstance(outcome["agreement_reached"], bool)
    assert isinstance(outcome["final_terms"], str)
    assert isinstance(outcome["compromise_score"], (float, int))
    assert 0.0 <= outcome["compromise_score"] <= 1.0


def test_proposals_reference_initial_priorities():
    payload = {
        "issue": "Technology Trade Agreement",
        "rounds": 2
    }
    response = client.post("/negotiate", json=payload)
    assert response.status_code == 200
    data = response.json()

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        positions = json.load(f)

    usa_priority_keywords = [kw.lower() for kw in positions.get("usa", {}).get("priorities", [])]
    china_priority_keywords = [kw.lower() for kw in positions.get("china", {}).get("priorities", [])]

    all_usa_proposals = " ".join([r["usa_proposal"].lower() for r in data["rounds"]])
    all_china_responses = " ".join([r["china_response"].lower() for r in data["rounds"]])

    usa_has_priority = (
        "tariff" in all_usa_proposals or
        "ip" in all_usa_proposals or
        "intellectual" in all_usa_proposals or
        any(word.lower() in all_usa_proposals for p in usa_priority_keywords for word in p.split() if len(word) > 2)
    )
    assert usa_has_priority, f"USA proposals failed to reference initial priorities: {all_usa_proposals}"

    china_has_priority = (
        "market" in all_china_responses or
        "agricultural" in all_china_responses or
        "tech" in all_china_responses or
        any(word.lower() in all_china_responses for p in china_priority_keywords for word in p.split() if len(word) > 2)
    )
    assert china_has_priority, f"China responses failed to reference initial priorities: {all_china_responses}"


def test_persistent_logging():
    if os.path.exists(LOG_PATH):
        os.remove(LOG_PATH)

    payload = {
        "issue": "Logging Persistence Verification",
        "rounds": 1
    }
    response = client.post("/negotiate", json=payload)
    assert response.status_code == 200

    assert os.path.exists(LOG_PATH), "negotiation_log.json was not created"

    with open(LOG_PATH, "r", encoding="utf-8") as f:
        log_content = json.load(f)

    assert isinstance(log_content, list)
    assert len(log_content) > 0
    latest_entry = log_content[-1]
    assert "rounds" in latest_entry and "outcome" in latest_entry
