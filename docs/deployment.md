# Production Deployment Guide

## 1. Docker Compose Deployment (Recommended)
The entire application stack (FastAPI Backend + Next.js Frontend + Data Volume) can be spun up using Docker Compose:

1. Clone the repository on your production server (e.g. AWS EC2, DigitalOcean Droplet, Hetzner):
   ```bash
   git clone <repo_url>
   cd wp-agent
   ```
2. Configure `.env`:
   ```bash
   cp .env.example .env
   ```
   Set your `SECRET_KEY`, `GEMINI_API_KEY` (or `OPENAI_API_KEY`), and `META_WHATSAPP_TOKEN`.
3. Launch with Docker Compose:
   ```bash
   docker-compose up -d --build
   ```
4. Check status and logs:
   ```bash
   docker-compose logs -f
   ```

## 2. Cloud Platform Deployments

### A. Backend on Render / Railway / Fly.io
- Build Command: `pip install -r backend/requirements.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Set Environment Variables:
  - `DATABASE_URL`: Your PostgreSQL connection string
  - `SECRET_KEY`: Random 32+ character string
  - `AI_PROVIDER`: `gemini` or `openai`
  - `WHATSAPP_PROVIDER`: `meta_cloud`
  - `GEMINI_API_KEY`: Your Google AI Studio key

### B. Frontend on Vercel
- Root Directory: `frontend`
- Framework Preset: `Next.js`
- Environment Variables:
  - `NEXT_PUBLIC_API_URL`: `https://your-backend-api.onrender.com/api/v1`

## 3. Meta WhatsApp Cloud Webhook Configuration
1. Log in to [Meta for Developers](https://developers.facebook.com/).
2. Select your WhatsApp App -> Configuration -> Webhook.
3. Callback URL: `https://your-backend-domain.com/api/v1/webhooks/whatsapp`
4. Verify Token: `wp_assistant_verify_token` (or matching value in `.env`).
5. Subscribe to Webhook fields: `messages`, `message_deliveries`.
