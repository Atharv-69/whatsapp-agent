# Troubleshooting & Operations Guide

## 1. Webhook Verification Errors
- **Symptom**: Meta developer portal reports "The URL couldn't be validated".
- **Fix**: Ensure your `META_VERIFY_TOKEN` in `.env` matches the verify token entered in Meta portal. Ensure your endpoint responds with the `hub.challenge` integer parameter.

## 2. WhatsApp Messages Not Delivering
- **Symptom**: Webhook receives messages, but no reply arrives on customer WhatsApp.
- **Checklist**:
  1. Is `WHATSAPP_PROVIDER=meta_cloud` in your `.env`?
  2. Is your Meta System User Access Token valid and not expired?
  3. Has the customer initiated a conversation within the 24-hour service window?

## 3. RAG Retrieval Returning No Answers
- **Symptom**: AI replies "I don't have that specific information available right now."
- **Fix**: Check the Knowledge Base in the dashboard. If the source was uploaded or crawled, verify that it was approved in the **Staging Approval Queue**.

## 4. Human Agent Takeover
- **Symptom**: AI is not answering after human representative sent a message.
- **Fix**: This is by design! When a human agent sends a message or clicks "Take Over", the conversation transitions to `HUMAN_ACTIVE`. Click **Resume AI Employee** in the chat header when done.
