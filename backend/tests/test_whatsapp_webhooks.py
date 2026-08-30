import pytest
import json

def test_meta_webhook_challenge_verification(client):
    # Valid verify token
    resp = client.get("/api/v1/webhooks/whatsapp?hub.mode=subscribe&hub.verify_token=wp_verify_token_secure_2026&hub.challenge=987654321")
    assert resp.status_code == 200
    assert resp.text == "987654321"

    # Invalid verify token
    invalid_resp = client.get("/api/v1/webhooks/whatsapp?hub.mode=subscribe&hub.verify_token=wrong_token&hub.challenge=12345")
    assert invalid_resp.status_code == 403

def test_incoming_webhook_and_idempotency(client):
    # 1. Register a test business
    reg_resp = client.post("/api/v1/auth/register", json={
        "email": "owner@coaching.com",
        "password": "password123",
        "full_name": "Dr. Raman",
        "business_name": "Apex IIT Academy",
        "business_type_key": "coaching"
    })
    token = reg_resp.json()["access_token"]
    biz_id = reg_resp.json()["business"]["id"]

    # Get WhatsApp phone_number_id
    wa_acc = client.get("/api/v1/businesses/whatsapp-account", headers={"Authorization": f"Bearer {token}"}).json()
    phone_number_id = wa_acc["phone_number_id"]

    # Construct Meta Cloud Webhook Payload
    webhook_payload = {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "waba_12345",
            "changes": [{
                "value": {
                    "messaging_product": "whatsapp",
                    "metadata": {
                        "display_phone_number": "919876543210",
                        "phone_number_id": phone_number_id
                    },
                    "contacts": [{
                        "profile": {"name": "Aakash Gupta"},
                        "wa_id": "919811122233"
                    }],
                    "messages": [{
                        "from": "919811122233",
                        "id": "wamid.HBgNNzk4MTEyMjIzMxUCMRIA",
                        "timestamp": "1710000000",
                        "text": {"body": "What courses do you offer?"},
                        "type": "text"
                    }]
                },
                "field": "messages"
            }]
        }]
    }

    # 2. First Webhook Dispatch
    resp1 = client.post("/api/v1/webhooks/whatsapp", json=webhook_payload)
    assert resp1.status_code == 200
    assert resp1.json()["processed_messages"] == 1

    # Verify message was stored in DB
    convs = client.get("/api/v1/conversations", headers={"Authorization": f"Bearer {token}"}).json()
    assert len(convs) == 1
    conv_id = convs[0]["id"]
    detail = client.get(f"/api/v1/conversations/{conv_id}", headers={"Authorization": f"Bearer {token}"}).json()
    assert len(detail["messages"]) == 2  # 1 customer + 1 AI response
    assert detail["customer"]["name"] == "Aakash Gupta"

    # 3. Duplicate Webhook Dispatch (Exact same message ID) -> Idempotency check
    resp2 = client.post("/api/v1/webhooks/whatsapp", json=webhook_payload)
    assert resp2.status_code == 200

    # Total messages should still remain 2, not duplicated
    detail2 = client.get(f"/api/v1/conversations/{conv_id}", headers={"Authorization": f"Bearer {token}"}).json()
    assert len(detail2["messages"]) == 2
