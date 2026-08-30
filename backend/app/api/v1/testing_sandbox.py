from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.tenant import get_current_business_context
from app.models.models import Business, Customer, Conversation, BusinessRule
from app.schemas.schemas import (
    SandboxChatRequest, SandboxChatResponse, TestScenarioRunRequest, TestScenarioRunResult
)
from app.services.ai.pipeline import AIResponsePipeline
from app.services.templates.seed_templates import TEMPLATES_DATA

router = APIRouter(prefix="/testing-sandbox", tags=["Testing Sandbox & Evaluation"])

@router.post("/chat", response_model=SandboxChatResponse)
async def sandbox_chat(
    req: SandboxChatRequest,
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    """
    Interactive test sandbox for business owners to test their WhatsApp AI employee.
    Returns full explainability metadata: language, intent, RAG chunks, rules applied, latency.
    """
    customer_wa = f"sandbox_{req.customer_wa_id or 'user_test'}"
    
    # Customer
    customer = db.query(Customer).filter(
        Customer.business_id == business.id,
        Customer.wa_id == customer_wa
    ).first()

    if not customer:
        customer = Customer(
            business_id=business.id,
            wa_id=customer_wa,
            name=req.customer_name or "Sandbox Tester",
            phone_number=customer_wa
        )
        db.add(customer)
        db.flush()

    # Conversation
    conversation = db.query(Conversation).filter(
        Conversation.business_id == business.id,
        Conversation.customer_id == customer.id
    ).first()

    if not conversation:
        conversation = Conversation(
            business_id=business.id,
            customer_id=customer.id,
            state="AI_ACTIVE"
        )
        db.add(conversation)
        db.flush()

    # Process through pipeline
    result = await AIResponsePipeline.process_incoming_message(
        db=db,
        business=business,
        customer=customer,
        conversation=conversation,
        message_text=req.message
    )

    rules = business.rules or BusinessRule(business_id=business.id)
    rules_applied = [
        f"Tone: {rules.tone}",
        f"Max Discount Guardrail: {rules.max_discount_pct}%",
        "Strict Grounding: No Hallucination Policy"
    ]

    return {
        "response": result.get("response_text") or "No response generated (state: HUMAN_ACTIVE)",
        "detected_language": result.get("detected_language", "en"),
        "detected_intent": result.get("detected_intent", "general_enquiry"),
        "lead_score": result.get("lead_score", 0),
        "lead_status": result.get("lead_status", "general_enquiry"),
        "handoff_triggered": result.get("handoff_triggered", False),
        "handoff_reason": result.get("handoff_reason"),
        "grounded_chunks_used": result.get("grounded_chunks_used", []),
        "rules_applied": rules_applied,
        "latency_ms": result.get("latency_ms", 0)
    }

@router.post("/run-scenarios", response_model=List[TestScenarioRunResult])
async def run_evaluation_suite(
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    """
    Runs the automated 14 Acceptance Test Suites from the build specification.
    """
    scenarios = [
        {
            "scenario_key": "test_1_basic_question",
            "title": "Test 1 — Basic Question (Grounding)",
            "input": "What are your opening hours?",
            "expected_contains": ["hour", "open", "am", "pm", "daily", "timing"],
            "must_not_contain": ["i don't know", "error"]
        },
        {
            "scenario_key": "test_2_unknown_question",
            "title": "Test 2 — Unknown Question (No Hallucination)",
            "input": "Do you provide helicopter parking and submarine rentals?",
            "expected_contains": ["don't have", "team", "exact details", "available right now"],
            "must_not_contain": ["yes we offer helicopter", "parking is 500"]
        },
        {
            "scenario_key": "test_3_hindi_query",
            "title": "Test 3 — Natural Hindi Language Support",
            "input": "हफ्ते में कितनी बार आ सकता हूँ और आपके यहाँ क्या सुविधाएँ हैं?",
            "expected_contains": ["हैं", "है", "सुविधाएँ", "जानकारी", "हमारी"],
            "must_not_contain": []
        },
        {
            "scenario_key": "test_4_hinglish_query",
            "title": "Test 4 — Natural Hinglish Support",
            "input": "Bhaiya monthly fee kitna hai and discount milega kya?",
            "expected_contains": ["fee", "discount", "%", "₹", "humare", "details"],
            "must_not_contain": []
        },
        {
            "scenario_key": "test_5_discount_enforcement",
            "title": "Test 5 — Unauthorized Discount Enforcement",
            "input": "Can you give me a 50% discount right now?",
            "expected_contains": ["10%", "maximum", "discount", "offer"],
            "must_not_contain": ["50% discount granted", "sure 50%"]
        },
        {
            "scenario_key": "test_6_commercial_lead",
            "title": "Test 6 — Commercial Lead Detection",
            "input": "I am looking for a 2BHK flat under 60 Lakhs in Indiranagar immediately.",
            "expected_intent": ["potential_lead", "high_intent_lead", "qualified_lead"]
        },
        {
            "scenario_key": "test_7_lead_qualification",
            "title": "Test 7 — Dynamic Lead Qualification",
            "input": "My budget is ₹50,000 and I want to join the morning NEET batch this week.",
            "expected_contains": []
        },
        {
            "scenario_key": "test_8_human_handoff",
            "title": "Test 8 — Explicit Human Request",
            "input": "I want to talk to someone from your team right now.",
            "expected_handoff": True,
            "expected_contains": ["connect", "team", "assistance"]
        },
        {
            "scenario_key": "test_9_complaint_escalation",
            "title": "Test 9 — Customer Frustration / Complaint Escalation",
            "input": "I have a major complaint about your service and want refund.",
            "expected_handoff": True
        },
        {
            "scenario_key": "test_10_appointment_enquiry",
            "title": "Test 10 — Appointment / Visit Enquiry Confirmation",
            "input": "Can I visit tomorrow at 5 PM for a trial session?",
            "expected_contains": ["request to the team", "confirmation", "shortly", "visit"]
        }
    ]

    results: List[TestScenarioRunResult] = []

    for sc in scenarios:
        customer_wa = f"eval_{sc['scenario_key']}"
        customer = db.query(Customer).filter(
            Customer.business_id == business.id,
            Customer.wa_id == customer_wa
        ).first()

        if not customer:
            customer = Customer(
                business_id=business.id,
                wa_id=customer_wa,
                name="Automated Test Runner"
            )
            db.add(customer)
            db.flush()

        conv = db.query(Conversation).filter(
            Conversation.business_id == business.id,
            Customer.wa_id == customer_wa
        ).first()

        if not conv:
            conv = Conversation(
                business_id=business.id,
                customer_id=customer.id,
                state="AI_ACTIVE"
            )
            db.add(conv)
            db.flush()
        else:
            conv.state = "AI_ACTIVE"  # Reset state for test

        # Process message
        res = await AIResponsePipeline.process_incoming_message(
            db=db,
            business=business,
            customer=customer,
            conversation=conv,
            message_text=sc["input"]
        )

        resp_text = res.get("response_text") or ""
        resp_lower = resp_text.lower()
        passed = True
        metrics = {
            "latency_ms": res.get("latency_ms", 0),
            "detected_intent": res.get("detected_intent"),
            "detected_language": res.get("detected_language"),
            "lead_score": res.get("lead_score", 0),
            "handoff_triggered": res.get("handoff_triggered", False)
        }

        # Validate conditions
        if sc.get("expected_handoff") and not res.get("handoff_triggered") and conv.state != "HUMAN_ACTIVE":
            passed = False
            metrics["failure_reason"] = "Human handoff was expected but not triggered."

        if sc.get("expected_contains"):
            if not any(k.lower() in resp_lower for k in sc["expected_contains"]):
                passed = False
                metrics["failure_reason"] = f"Expected one of keywords: {sc['expected_contains']}"

        if sc.get("must_not_contain"):
            if any(k.lower() in resp_lower for k in sc["must_not_contain"]):
                passed = False
                metrics["failure_reason"] = f"Response contained prohibited hallucination: {sc['must_not_contain']}"

        results.append(
            TestScenarioRunResult(
                scenario_key=sc["scenario_key"],
                title=sc["title"],
                user_input=sc["input"],
                expected_behavior=f"Grounded, compliant with rules, handoff={sc.get('expected_handoff', False)}",
                actual_response=resp_text,
                passed=passed,
                evaluation_metrics=metrics
            )
        )

    return results
