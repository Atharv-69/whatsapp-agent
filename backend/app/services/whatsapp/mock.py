import time
import uuid
from typing import Dict, Any, List, Optional
from app.services.whatsapp.base import (
    WhatsAppProvider, IncomingWhatsAppMessage, WhatsAppDeliveryStatus
)
from app.core.logging import logger

class MockWhatsAppProvider(WhatsAppProvider):
    """
    Mock WhatsApp Provider for local development, sandbox testing,
    and automated integration testing without Meta credentials.
    """
    def __init__(self):
        self.sent_messages: List[Dict[str, Any]] = []

    def verify_webhook_signature(
        self,
        payload_bytes: bytes,
        signature_header: Optional[str],
        app_secret: Optional[str]
    ) -> bool:
        # In mock mode, allow all payloads or test invalid signature if header is explicitly 'invalid'
        if signature_header == "invalid":
            return False
        return True

    async def send_text_message(
        self,
        to_wa_id: str,
        text: str,
        phone_number_id: str,
        access_token: Optional[str] = None,
        reply_to_message_id: Optional[str] = None
    ) -> Dict[str, Any]:
        msg_id = f"wamid.mock_{uuid.uuid4().hex[:12]}"
        record = {
            "id": msg_id,
            "to": to_wa_id,
            "text": text,
            "phone_number_id": phone_number_id,
            "reply_to_message_id": reply_to_message_id,
            "timestamp": int(time.time()),
            "status": "sent"
        }
        self.sent_messages.append(record)
        logger.info(f"[MOCK WHATSAPP] Outbound message to {to_wa_id}: {text}")
        return {
            "messaging_product": "whatsapp",
            "contacts": [{"input": to_wa_id, "wa_id": to_wa_id}],
            "messages": [{"id": msg_id}]
        }

    def parse_webhook(
        self,
        payload: Dict[str, Any]
    ) -> tuple[List[IncomingWhatsAppMessage], List[WhatsAppDeliveryStatus]]:
        # If standard Meta format, parse normally
        if payload.get("object") == "whatsapp_business_account":
            from app.services.whatsapp.meta_cloud import MetaCloudWhatsAppProvider
            return MetaCloudWhatsAppProvider().parse_webhook(payload)
            
        # Also support simplified mock payload structure
        messages: List[IncomingWhatsAppMessage] = []
        statuses: List[WhatsAppDeliveryStatus] = []
        
        if "from_wa_id" in payload and "text" in payload:
            msg_id = payload.get("message_id", f"wamid.mock_in_{uuid.uuid4().hex[:8]}")
            messages.append(
                IncomingWhatsAppMessage(
                    message_id=msg_id,
                    from_wa_id=str(payload["from_wa_id"]),
                    from_name=payload.get("from_name", "Customer"),
                    phone_number_id=str(payload.get("phone_number_id", "mock_phone_123")),
                    timestamp=int(payload.get("timestamp", time.time())),
                    message_type=payload.get("message_type", "text"),
                    text_body=str(payload["text"]),
                    raw_data=payload
                )
            )
            
        return messages, statuses

    def get_last_sent_message(self, to_wa_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        if not self.sent_messages:
            return None
        if to_wa_id:
            for msg in reversed(self.sent_messages):
                if msg["to"] == to_wa_id:
                    return msg
            return None
        return self.sent_messages[-1]

    def clear_sent(self):
        self.sent_messages.clear()
