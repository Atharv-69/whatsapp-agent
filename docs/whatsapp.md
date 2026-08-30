# WhatsApp Integration Guide — Meta Cloud API v20.0

## 1. Overview
The platform integrates directly with Meta's official WhatsApp Business Cloud API (Graph API v20.0) while providing an in-memory `MockWhatsAppProvider` for testing without external credentials.

## 2. Webhook Ingestion & Security
- **HMAC SHA256 Signature Verification**: In production mode (`WHATSAPP_PROVIDER=meta_cloud`), all incoming webhooks are validated against the `X-Hub-Signature-256` header using your Meta App Secret.
- **Idempotency & Deduplication**: Each incoming WhatsApp message ID (`wamid`) is checked in the `Message` table. Duplicates sent by Meta retry policies are ignored safely.
- **Message Types Supported**: Text messages, status delivery updates (`delivered`, `read`, `sent`), customer replies.

## 3. Webhook Simulation for Local Testing
To test incoming WhatsApp messages locally without registering a Meta developer app:
- **POST** `/api/v1/webhooks/whatsapp/simulate`
- Payload:
  ```json
  {
    "business_id": "your_business_id",
    "from_wa_id": "919876543210",
    "from_name": "Aarav Patel",
    "text": "What are your monthly gym fees?"
  }
  ```
The system will run the full AI pipeline, generate the grounded response, and return the result.
