# Deployment Status & Production Architecture

## 1. Local Development vs Online Production Matrix

| Component | Local Development | Online Production Deployment |
| :--- | :--- | :--- |
| **Frontend URL** | `http://localhost:3000` | `https://wp-assistant.vercel.app` (or custom domain) |
| **Backend URL** | `http://localhost:8000/api/v1` | `https://api.wp-assistant.com/api/v1` (Render / Railway / VPS) |
| **Database** | SQLite (`sqlite:///./app.db`) | Managed PostgreSQL (`postgresql://...`) |
| **WhatsApp Provider** | `MockWhatsAppProvider` | `MetaCloudWhatsAppProvider` (Meta Graph API v20.0) |
| **AI LLM Provider** | `MockAIProvider` (Deterministic) | `GeminiProvider` (Gemini 1.5 Flash) / `OpenAIProvider` |
| **Webhook Endpoint** | Simulated via `/simulate` | Public HTTPS Webhook at `/api/v1/webhooks/whatsapp` |
| **Health Probes** | `GET /health` | `GET /health` & `GET /health/ready` (DB readiness) |

---

## 2. Production Deployment Configurations

### A. Docker & Container Deployment
- Root `docker-compose.yml` provides a one-command containerized production deployment.
- `backend/Dockerfile` utilizes a lightweight Python 3.12 slim image with uvicorn.
- `frontend/Dockerfile` utilizes a multi-stage Node.js 20 alpine builder and runner for minimal production image size (<150MB).

### B. Free / Low-Cost Cloud Providers (₹0–₹1,000 / month)
1. **Frontend**: Vercel Free Tier (Next.js native edge deployment with automatic SSL).
2. **Backend**: Render Web Service / Railway Starter / Fly.io ($0–$5/mo).
3. **Database**: Managed PostgreSQL (Neon / Supabase Free Tier or Render Managed Postgres).
4. **Meta WhatsApp API**: First 1,000 service conversations per month are 100% free under Meta's Cloud API pricing.

---

## 3. Production Verification Checklist

- [x] API Error Normalization Layer (`formatApiError`) active across all UI components.
- [x] Zero raw React child rendering errors when Pydantic returns validation errors.
- [x] Design System established (`Button`, `Badge`, `Card`, `Input`, `StatCard`, `EmptyState`, `Skeleton`, `ErrorAlert`).
- [x] All 10 SaaS pages redesigned with modern visual hierarchy and responsive layouts.
- [x] 100% automated pytest pass rate across all 7 test suites (14 acceptance scenarios).
- [x] Health checks (`/health` and `/health/ready`) responding with operational status.
- [x] Production Next.js build compilation tested and verified with zero errors.
