# Current Environment & Deployment Architecture

## 1. Local Development Environment

- **Frontend Server**:
  - URL: `http://localhost:3000`
  - Framework: Next.js 14 (App Router) + React 18 + Tailwind CSS
  - Start Command: `npm.cmd run dev` (or `npm.cmd run start` for production build)
- **Backend API Server**:
  - URL: `http://localhost:8000/api/v1`
  - Interactive Docs: `http://localhost:8000/docs`
  - Framework: FastAPI + Uvicorn
  - Start Command: `uvicorn app.main:app --reload --port 8000`
- **Database**:
  - Engine: SQLite (`sqlite:///./app.db`) for local offline development & tests
  - Mode: Multi-tenant isolated tables
- **Providers**:
  - AI: `MockAIProvider` (Zero-cost, offline deterministic)
  - WhatsApp: `MockWhatsAppProvider` (Local in-memory message bus)

---

## 2. Production Deployment Environment

- **Architecture**:
  ```
  [Internet]
      ↓
  [Production Web Dashboard (Next.js)] -> https://wp-assistant.vercel.app / VPS
      ↓
  [Production API Gateway (FastAPI)] -> https://api.wp-assistant.com / VPS / Render
      ↓
  [Production PostgreSQL (with pgvector / connection pooling)]
      ↓
  [Meta WhatsApp Cloud API v20.0 + Google Gemini / OpenAI LLM]
  ```
- **Backend Service**:
  - Host: Linux Docker Container (Render / Fly.io / AWS EC2 / VPS)
  - Port: 8000 (HTTPS reverse proxied via Nginx / Cloudflare)
  - Health Endpoint: `GET /health` & `GET /health/ready`
- **Frontend Service**:
  - Host: Vercel / Netlify / Docker Node runner
  - Environment: `NEXT_PUBLIC_API_URL=https://<api-domain>/api/v1`
- **Database**:
  - Provider: Managed PostgreSQL (Neon / Supabase / Render Postgres / AWS RDS)
  - URL Format: `postgresql://user:password@host:5432/dbname`
- **WhatsApp Webhook URL**:
  - Public Endpoint: `https://<api-domain>/api/v1/webhooks/whatsapp`
  - Verify Token: `wp_assistant_verify_token`
