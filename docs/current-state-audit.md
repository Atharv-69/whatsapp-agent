# Current State Audit — WhatsApp Business Assistant

*Audit Date: 2026-08-30*

This document provides a comprehensive technical audit of the codebase, backend services, database configuration, frontend components, and deployment status.

---

## 1. IMPLEMENTED & VERIFIED

### Multi-Tenant Core Backend (`backend/app/`)
- **FastAPI Application & Routing**: 13 API v1 route modules mounted with timing middleware and structured JSON logging.
- **Tenant Context Isolation**: `get_current_business_context` dependency extracts authenticated user and scopes every database query by `business_id`. Cross-tenant access is blocked.
- **Data Models (18 SQLAlchemy Models)**: `User`, `BusinessType`, `Business`, `BusinessUser`, `WhatsAppAccount`, `Customer`, `Conversation`, `Message`, `KnowledgeSource`, `KnowledgeChunk`, `FAQ`, `ServiceProduct`, `BusinessRule`, `Lead`, `LeadQualificationField`, `Enquiry`, `KnowledgeGap`, `Feedback`, `AnalyticsEvent`, `AuditLog`.
- **Authentication & Security**: Direct `bcrypt` password hashing (bypassing passlib 4.1 bug), JWT token issuance/verification, and RBAC (`owner`, `admin`).
- **Seed Templates**: Initial extensible business templates for **Gym**, **Restaurant**, **Coaching**, and **Real Estate** with domain FAQs and services.

### Grounded RAG & AI Engine (`backend/app/services/ai/`)
- **Deterministic Embeddings**: 128-dimensional CRC32 token and n-gram hash projection with L2 normalization (100% reproducible across OS/process runs).
- **Hybrid Retrieval**: Cosine similarity + keyword frequency match boosting (`KnowledgeRetriever.search_relevant_chunks`).
- **Strict Anti-Hallucination**: If zero approved chunks match, returns structured admission of missing information and logs a `KnowledgeGap`.
- **Owner Discount Guardrails**: Enforces hard maximum discount % (e.g. 10%) regardless of user negotiation prompts.
- **Lead Detection & Scoring**: Automatic intent classification, qualification data extraction (budget, location, timeline), and 0-100 lead score calculation.
- **Human Handoff State Machine**: Explicit transitions (`AI_ACTIVE` -> `HUMAN_ACTIVE` -> `RESUME_AI`) with AI response suppression during human takeover.
- **Missing Knowledge Gap Logging**: Automatic question clustering and 1-click resolution to approved FAQ.

### WhatsApp Provider Integration (`backend/app/services/whatsapp/`)
- **Meta WhatsApp Cloud API v20.0 (`MetaCloudWhatsAppProvider`)**: Webhook challenge verification (`hub.challenge`), HMAC SHA-256 signature verification (`X-Hub-Signature-256`), message parsing, status handling, and message dispatch.
- **In-Memory Mock Adapter (`MockWhatsAppProvider`)**: Zero-cost, offline deterministic testing provider.
- **Deduplication / Idempotency**: `wamid` uniqueness checks preventing duplicate message processing.

### Testing Suite (`backend/tests/`)
- **100% Passing Automated Pytest Suite (7 Suites)**:
  - `test_auth.py`
  - `test_tenant_isolation.py`
  - `test_whatsapp_webhooks.py`
  - `test_knowledge_rag.py`
  - `test_human_handoff.py`
  - `test_14_acceptance_scenarios.py` (Basic grounding, Unknown facts, Hindi, Hinglish, Discount rules, Lead detection, Qualification record, Human handoff, Complaint escalation, Visit booking, Tenant isolation, Upload staging, Knowledge gap logging, Webhook deduplication).

---

## 2. PARTIALLY IMPLEMENTED / REQUIRING POLISH

### Frontend Dashboard UI/UX (`frontend/src/`)
- **Error Normalization**: React error `"Objects are not valid as a React child (found: object with keys {type, loc, msg, input, ctx})"` occurs when Pydantic validation errors (`detail: [...]`) are rendered directly into JSX. A dedicated `formatApiError()` normalization layer is required.
- **UI/UX Visual Quality**: Current interface looks functional but needs a comprehensive redesign to look like a polished, high-converting B2B SaaS product for Indian SMB owners with a unified Design System (buttons, badges, modals, empty states, loading skeletons, error states).
- **Dependency Audit**: Next.js is on `14.1.4` and should be updated to a secure, stable release (`14.2.24`) without breaking dependencies.

---

## 3. MOCKED (Development & Testing Adapters)

- **AI Provider**: `MockAIProvider` (deterministic keyword/regex grounded responder) is used by default when `AI_PROVIDER=mock`. `GeminiProvider` and `OpenAIProvider` are implemented for production.
- **WhatsApp Provider**: `MockWhatsAppProvider` is used by default when `WHATSAPP_PROVIDER=mock`. `MetaCloudWhatsAppProvider` is implemented for production.

---

## 4. BROKEN / IDENTIFIED ISSUES

- **Unnormalized API Error Display in React**: When forms submit invalid inputs or Pydantic returns 422 validation arrays, React errors out trying to render `{type, loc, msg, input, ctx}` as text.
- **CORS Wildcard in Production**: `main.py` has `allow_origins=["*"]` which must be restricted to configured frontend domains in production.
- **Missing DB Health Check Endpoint**: `/health` exists but does not verify live database connectivity (`/health/ready`).

---

## 5. NOT IMPLEMENTED (Out of Scope for V1 MVP)

- Complex multi-channel billing/subscriptions
- Voice notes audio transcription (Whisper)
- Multi-number per business routing
- Native interactive WhatsApp button messages (Lists / Reply Buttons)

---

## 6. REQUIRES CREDENTIALS FOR LIVE DEPLOYMENT

To connect to live external APIs in production:
- **Meta WhatsApp Cloud API**: `META_PHONE_NUMBER_ID`, `META_WHATSAPP_TOKEN`, `META_APP_SECRET`, `META_VERIFY_TOKEN`.
- **AI LLM**: `GEMINI_API_KEY` (Google AI Studio) or `OPENAI_API_KEY`.
- **Database**: PostgreSQL connection string (`DATABASE_URL`).

---

## 7. REQUIRES DEPLOYMENT

- Cloud deployment on public hosting (Render / Railway / Fly.io / VPS / Vercel) with public HTTPS URL for Meta webhooks.
