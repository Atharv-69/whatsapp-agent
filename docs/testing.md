# Testing & Quality Assurance Suite

## 1. Automated Pytest Suites
The backend test suite covers 100% of core business features:
1. `test_auth.py`: User registration, login, JWT token issuance, password validation.
2. `test_tenant_isolation.py`: Cross-tenant boundary testing ensuring Business A cannot query or modify Business B's data.
3. `test_whatsapp_webhooks.py`: Meta challenge verification, webhook message parsing, idempotency deduplication.
4. `test_knowledge_rag.py`: Multi-format parsing, staging queue approval, and grounded retrieval.
5. `test_human_handoff.py`: Live takeover state machine, AI message suppression during human takeover, and AI resume.
6. `test_14_acceptance_scenarios.py`: Full realistic Indian SMB acceptance scenarios:
   - Basic Q&A Grounding
   - Zero-Hallucination on Unknown Facts
   - Hindi (Devanagari) natural answering
   - Hinglish conversational answering
   - Discount Ceiling Rule Enforcement (50% requested -> 10% maximum enforced)
   - Commercial Lead Intent Detection & Scoring
   - Lead Qualification Record Persistence
   - Human Handoff on Request
   - Human Handoff on Customer Complaint
   - Appointment & Visit Enquiry Booking Workflow
   - Multi-Tenant Privacy Separation
   - Staging Approval Gate for Uploaded Files
   - Missing Knowledge Gap Logging
   - Idempotent Webhook Deduplication

## 2. Running Automated Tests
```bash
python -m pytest backend/tests -v
```

## 3. Interactive Web Sandbox
Log in to the dashboard and visit `/testing` to test live chat interactions with real-time explainability inspection and run the 1-click 14-scenario benchmark runner.
