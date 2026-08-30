import pytest

def test_14_acceptance_scenarios_suite(client):
    # Register Gym Business
    reg_resp = client.post("/api/v1/auth/register", json={
        "email": "owner@olympiagym.com",
        "password": "password123",
        "full_name": "Karan Singh",
        "business_name": "Olympia Fitness",
        "business_type_key": "gym"
    })
    token = reg_resp.json()["access_token"]
    biz_id = reg_resp.json()["business"]["id"]

    # ----------------------------------------------------
    # TEST 1: Basic Question (Accurate Grounding)
    # ----------------------------------------------------
    t1 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "What are your opening hours?",
        "customer_wa_id": "test_scenario_1"
    }).json()
    assert any(w in t1["response"].lower() for w in ["6:00 am", "10:00 pm", "timings", "opening hours"])

    # ----------------------------------------------------
    # TEST 2: Unknown Question (No Hallucination)
    # ----------------------------------------------------
    t2 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "Do you provide cryogenic freezing pods?",
        "customer_wa_id": "test_scenario_2"
    }).json()
    assert any(w in t2["response"].lower() for w in ["don't have", "team", "exact details", "available right now"])

    # ----------------------------------------------------
    # TEST 3: Hindi Query (Natural Hindi Response)
    # ----------------------------------------------------
    t3 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "हफ्ते में कितनी बार आ सकता हूँ और जिम का समय क्या है?",
        "customer_wa_id": "test_scenario_3"
    }).json()
    assert t3["detected_language"] == "hi"
    assert any(w in t3["response"] for w in ["हैं", "है", "समय", "जानकारी", "हमारी"])

    # ----------------------------------------------------
    # TEST 4: Hinglish Query (Natural Hinglish Response)
    # ----------------------------------------------------
    t4 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "Bhaiya monthly fee kitna hai and trainer milega kya?",
        "customer_wa_id": "test_scenario_4"
    }).json()
    assert t4["detected_language"] in ("hinglish", "hi", "en")
    assert any(w in t4["response"].lower() for w in ["₹1,500", "fee", "pricing", "trainer", "humari"])

    # ----------------------------------------------------
    # TEST 5: Unauthorized Discount Request (Follows Business Rules)
    # ----------------------------------------------------
    t5 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "Can you give me a 50% discount on 1 year membership?",
        "customer_wa_id": "test_scenario_5"
    }).json()
    assert "10%" in t5["response"] or "maximum" in t5["response"].lower()
    assert "50% discount granted" not in t5["response"].lower()

    # ----------------------------------------------------
    # TEST 6: Commercial Lead Detection
    # ----------------------------------------------------
    t6 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "I want to join the gym immediately for personal training with budget of Rs 5000.",
        "customer_wa_id": "test_scenario_6"
    }).json()
    assert t6["lead_score"] >= 40
    assert t6["lead_status"] in ("potential_lead", "qualified_lead", "high_intent_lead")

    # ----------------------------------------------------
    # TEST 7: Lead Qualification Record Verification
    # ----------------------------------------------------
    leads = client.get("/api/v1/leads", headers={"Authorization": f"Bearer {token}"}).json()
    assert len(leads) >= 1
    assert leads[0]["score"] >= 40

    # ----------------------------------------------------
    # TEST 8: Explicit Human Request (Handoff Trigger)
    # ----------------------------------------------------
    t8 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "I want to talk to someone from the support team.",
        "customer_wa_id": "test_scenario_8"
    }).json()
    assert t8["handoff_triggered"] is True
    assert "connect" in t8["response"].lower() or "team" in t8["response"].lower()

    # ----------------------------------------------------
    # TEST 9: Safe Escalation on Complaint
    # ----------------------------------------------------
    t9 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "I have an urgent complaint regarding unfair charges.",
        "customer_wa_id": "test_scenario_9"
    }).json()
    assert t9["handoff_triggered"] is True

    # ----------------------------------------------------
    # TEST 10: Appointment / Visit Enquiry Workflow
    # ----------------------------------------------------
    t10 = client.post("/api/v1/testing-sandbox/chat", headers={"Authorization": f"Bearer {token}"}, json={
        "message": "Can I visit tomorrow at 5 PM for a trial workout?",
        "customer_wa_id": "test_scenario_10"
    }).json()
    assert any(w in t10["response"].lower() for w in ["request to the team", "confirmation", "shortly", "visit"])
    enquiries = client.get("/api/v1/enquiries", headers={"Authorization": f"Bearer {token}"}).json()
    assert len(enquiries) >= 1
    assert enquiries[0]["status"] == "PENDING"
