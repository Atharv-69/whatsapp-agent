import pytest

def test_human_handoff_and_dashboard_takeover(client):
    reg_resp = client.post("/api/v1/auth/register", json={
        "email": "hotel@grandpalace.com",
        "password": "password123",
        "full_name": "Manager Amit",
        "business_name": "Grand Palace Hotel",
        "business_type_key": "restaurant"
    })
    token = reg_resp.json()["access_token"]
    biz_id = reg_resp.json()["business"]["id"]

    # 1. Customer initiates chat asking for human representative
    sim_resp = client.post("/api/v1/webhooks/whatsapp/simulate", json={
        "business_id": biz_id,
        "from_wa_id": "919876500001",
        "from_name": "Arjun Kapoor",
        "text": "I want to talk to someone from the manager team."
    })
    assert sim_resp.status_code == 200
    conv_id = sim_resp.json()["conversation_id"]

    # Check conversation state
    detail = client.get(f"/api/v1/conversations/{conv_id}", headers={"Authorization": f"Bearer {token}"}).json()
    assert detail["state"] == "HUMAN_ACTIVE"
    assert "human" in detail["handoff_reason"].lower() or "assistance" in detail["handoff_reason"].lower()

    # 2. Customer sends another message while in HUMAN_ACTIVE state -> AI MUST NOT send automated reply
    sim_resp2 = client.post("/api/v1/webhooks/whatsapp/simulate", json={
        "business_id": biz_id,
        "from_wa_id": "919876500001",
        "text": "Are you there? I am waiting."
    })
    assert sim_resp2.status_code == 200
    assert sim_resp2.json()["pipeline_result"].get("suppressed") is True

    # 3. Human Owner/Admin replies from the dashboard
    reply_resp = client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        headers={"Authorization": f"Bearer {token}"},
        json={"content": "Hello Arjun, I am Amit the manager. How can I help you today?"}
    )
    assert reply_resp.status_code == 200
    assert reply_resp.json()["sender_type"] == "human_agent"

    # 4. Human returns conversation to AI
    resume_resp = client.post(
        f"/api/v1/conversations/{conv_id}/state",
        headers={"Authorization": f"Bearer {token}"},
        json={"state": "RESUME_AI"}
    )
    assert resume_resp.status_code == 200
    assert resume_resp.json()["state"] == "AI_ACTIVE"

    # 5. Customer sends next message -> AI answers automatically
    sim_resp3 = client.post("/api/v1/webhooks/whatsapp/simulate", json={
        "business_id": biz_id,
        "from_wa_id": "919876500001",
        "text": "What are your opening hours?"
    })
    assert sim_resp3.status_code == 200
    assert sim_resp3.json()["pipeline_result"].get("suppressed") is not True
    assert "opening hours" in sim_resp3.json()["pipeline_result"]["response_text"].lower() or "11:00 am" in sim_resp3.json()["pipeline_result"]["response_text"].lower()
