# WhatsApp Business Assistant — AI Employee for Indian SMBs

An autonomous AI-powered WhatsApp employee engineered for Indian Small and Medium Businesses (Gyms, Restaurants, Coaching Institutes, Real Estate, Clinics, and Services). It answers customer questions in English, Hindi, and Hinglish, captures and qualifies commercial leads, executes visit/appointment bookings, respects owner discount guardrails, and provides seamless human takeover with zero hallucinations.

---

## 🌟 Key Features

1. **Multi-Tenant SaaS Architecture**: Strict tenant isolation across all database queries and knowledge sources.
2. **Official Meta WhatsApp Cloud API v20.0 + Mock Provider**: Direct integration with Meta Graph API with signature verification and in-memory mock mode for zero-cost offline testing.
3. **Grounded RAG Pipeline**: Ingests FAQs, manual business data, website URLs (crawled with boilerplate removal), and documents (PDF, DOCX, TXT, CSV).
4. **Staging & Approval Queue**: Uploaded and crawled data must be reviewed and approved by the owner before going live to customers.
5. **No-Hallucination AI Engine**: Never invents pricing, dates, discounts, or policies. Falls back to admitting missing knowledge gracefully.
6. **Owner Discount Guardrails**: Enforces hard owner discount limits (e.g. 10% max) regardless of customer pressure.
7. **Lead Scoring & Dynamic Qualification**: Automatically detects commercial intent, extracts budget/location/timeline, and scores leads from 0 to 100.
8. **Human Handoff State Machine**: Instant human takeover (`HUMAN_ACTIVE`) suppresses AI responses while human representative chats, with 1-click **Resume AI Employee** control.
9. **Knowledge Gaps & 1-Click FAQ Loop**: Unanswered customer questions are aggregated into clusters and can be resolved into approved FAQs in one click.
10. **Modern Next.js 14 Web Dashboard**: Complete SaaS interface with Live WhatsApp Inbox, CRM profiles, Leads pipeline, Visit booking manager, Knowledge editor, and Interactive Test Sandbox with 1-Click 14-Acceptance Scenario Runner.

---

## 🚀 Quick Start Guide

### 1. Run Automated Backend Tests (100% Pass)
```bash
python -m pytest backend/tests -v
```

### 2. Start the Backend API Server
```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```
- API Base: `http://localhost:8000/api/v1`
- OpenAPI Swagger UI: `http://localhost:8000/docs`

### 3. Start the Next.js Frontend Dashboard
```bash
cd frontend
npm.cmd run dev
```
Open `http://localhost:3000` in your browser.

### 4. 1-Click Pilot Demonstrations
On the login screen (`/login`), click any of the 4 instant demo presets:
- **FitZone Gym Mumbai** (`gym`)
- **Spice Route Restaurant Delhi** (`restaurant`)
- **Apex IIT & NEET Academy Kota** (`coaching`)
- **Prime Realty Estates Bangalore** (`real_estate`)

---

## 🐳 Docker Deployment
To launch the entire platform in production with a single command:
```bash
docker-compose up -d --build
```

---

## 📚 Complete Documentation
- [System Architecture](docs/architecture.md)
- [Local Setup & Installation](docs/setup.md)
- [Production Deployment](docs/deployment.md)
- [Meta WhatsApp Integration](docs/whatsapp.md)
- [AI Engine & RAG](docs/ai.md)
- [Knowledge Base & Staging Approval](docs/knowledge-base.md)
- [Automated Testing & Benchmark](docs/testing.md)
- [Security & Privacy](docs/security.md)
- [Troubleshooting & Operations](docs/troubleshooting.md)
