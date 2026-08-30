# System Architecture — WhatsApp Business Assistant

## 1. Overview
The WhatsApp Business Assistant is an enterprise-grade AI employee engineered for Indian Small and Medium Businesses (SMBs). It answers customer inquiries, assists sales, captures and qualifies commercial leads, executes appointment and visit bookings, and coordinates human handoff with strict zero-hallucination guardrails.

```
+-----------------------------------------------------------------------------------+
|                            Customer on WhatsApp                                   |
|                     (English, Hindi, Hinglish natural chats)                     |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
|               Meta WhatsApp Cloud API v20.0 (Webhook / Graph API)                 |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
|                   FastAPI Backend Multi-Tenant Engine Layer                       |
|  +-----------------------------------------------------------------------------+  |
|  | Webhook Ingestion -> SHA256 HMAC Signature Verification -> Deduplication    |  |
|  +-----------------------------------------------------------------------------+  |
|  | Tenant Isolation Context -> User / Business Context Resolution               |  |
|  +-----------------------------------------------------------------------------+  |
|  | Human Handoff State Machine: AI_ACTIVE | HUMAN_ACTIVE | AI_PAUSED           |  |
|  +-----------------------------------------------------------------------------+  |
|  | AI Response Engine:                                                         |  |
|  |  1. Multilingual Normalization (EN/HI/Hinglish)                              |  |
|  |  2. Commercial Intent & Lead Qualification Extractor (0-100 score)           |  |
|  |  3. Grounded Hybrid RAG Retriever (Cosine + CRC32 Vector + Keyword Boost)   |  |
|  |  4. Strict Anti-Hallucination & Owner Discount Ceiling Rule Enforcement     |  |
|  |  5. LLM Engine (Gemini 1.5 Flash / OpenAI GPT-4o / Mock Local Evaluator)    |  |
|  |  6. Missing Knowledge Gap Logging & 1-Click FAQ Loop                         |  |
|  +-----------------------------------------------------------------------------+  |
|  | Data Layer: SQLAlchemy ORM (SQLite / PostgreSQL) with 90-Day Auto Retention |  |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
|                        Next.js 14 SaaS Web Dashboard                              |
|   Live WhatsApp Inbox | CRM Profiles | Lead Pipeline | Staging Approval Queue     |
|       Knowledge Base | Dynamic Qualification Builder | AI Test Sandbox             |
+-----------------------------------------------------------------------------------+
```

## 2. Core Architectural Principles
1. **Strict Multi-Tenancy**: Every database table includes `business_id` scoping. No query executes without tenant isolation.
2. **Grounded RAG & No Hallucinations**: Knowledge is strictly partitioned into approved chunks. If an inquiry cannot be answered with high confidence from approved knowledge, the system admits the gap gracefully without inventing facts.
3. **Owner Business Rules & Discount Guardrails**: Owner rules (max discount %, mandatory inclusions/exclusions, tone) are enforced at the pipeline level.
4. **Clean Provider Abstraction**:
   - `WhatsAppProvider`: Switches between `MetaCloudWhatsAppProvider` and `MockWhatsAppProvider`.
   - `AIProvider`: Switches between `GeminiProvider`, `OpenAIProvider`, and `MockAIProvider`.
5. **Data Minimization & Security**: 90-day retention policies, direct bcrypt password hashing, and structured JSON security audit logs.
