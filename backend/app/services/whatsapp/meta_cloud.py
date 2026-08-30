import hmac
import hashlib
import httpx
from typing import Dict, Any, List, Optional
from app.services.whatsapp.base import (
    WhatsAppProvider, IncomingWhatsAppMessage, WhatsAppDeliveryStatus
)
from app.core.config import settings
from app.core.logging import logger

class MetaCloudWhatsAppProvider(WhatsAppProvider):
    def __init__(self):
        self.api_version = settings.META_WA_API_VERSION
        self.base_url = settings.META_WA_API_BASE_URL

    def verify_webhook_signature(
        self,
        payload_bytes: bytes,
        signature_header: Optional[str],
        app_secret: Optional[str]
    ) -> bool:
        """
        Verify Meta X-Hub-Signature-256 header.
        Format: sha256=<hex_digest>
        """
        if not app_secret:
            # If app secret is not configured in dev, skip verification with warning
            logger.warning("Meta app secret not configured; skipping signature verification")
            return True
            
        if not signature_header or not signature_header.startswith("sha256="):
            logger.error("Missing or malformed X-Hub-Signature-256 header")
            return False

        expected_sig = signature_header.split("sha256=")[1].strip()
        computed_sig = hmac.new(
            key=app_secret.encode("utf-8"),
            msg=payload_bytes,
            digestmod=hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(expected_sig, computed_sig)

    async def send_text_message(
        self,
        to_wa_id: str,
        text: str,
        phone_number_id: str,
        access_token: Optional[str] = None,
        reply_to_message_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send a WhatsApp text message via Meta Graph API v20.0.
        """
        if not access_token:
            raise ValueError("Meta access token is required to send messages")

        url = f"{self.base_url}/{self.api_version}/{phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        # Clean phone number (strip '+' or leading '00')
        clean_recipient = to_wa_id.replace("+", "").replace(" ", "").strip()
        
        payload: Dict[str, Any] = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": clean_recipient,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": text
            }
        }
        
        if reply_to_message_id:
            payload["context"] = {"message_id": reply_to_message_id}

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
                logger.info(f"Meta WhatsApp message sent successfully to {clean_recipient}", extra={"response": data})
                return data
            except httpx.HTTPStatusError as e:
                error_body = e.response.text
                logger.error(f"Meta WhatsApp API HTTP error: {e.response.status_code} - {error_body}")
                raise RuntimeError(f"Meta WhatsApp API error: {error_body}") from e
            except Exception as e:
                logger.error(f"Meta WhatsApp API request failed: {str(e)}")
                raise

    def parse_webhook(
        self,
        payload: Dict[str, Any]
    ) -> tuple[List[IncomingWhatsAppMessage], List[WhatsAppDeliveryStatus]]:
        """
        Parse standard Meta WhatsApp Cloud API webhook JSON payload.
        """
        messages: List[IncomingWhatsAppMessage] = []
        statuses: List[WhatsAppDeliveryStatus] = []

        if payload.get("object") != "whatsapp_business_account":
            return messages, statuses

        entries = payload.get("entry", [])
        for entry in entries:
            changes = entry.get("changes", [])
            for change in changes:
                value = change.get("value", {})
                metadata = value.get("metadata", {})
                phone_number_id = metadata.get("phone_number_id", "")
                
                # Extract contacts to map names
                contacts = value.get("contacts", [])
                contact_names = {}
                for c in contacts:
                    wa_id = c.get("wa_id")
                    profile = c.get("profile", {})
                    if wa_id and "name" in profile:
                        contact_names[wa_id] = profile["name"]

                # Process incoming messages
                raw_messages = value.get("messages", [])
                for msg in raw_messages:
                    msg_id = msg.get("id")
                    from_wa = msg.get("from")
                    timestamp = int(msg.get("timestamp", 0))
                    msg_type = msg.get("type", "text")
                    
                    text_body = ""
                    if msg_type == "text":
                        text_body = msg.get("text", {}).get("body", "")
                    elif msg_type == "button":
                        text_body = msg.get("button", {}).get("text", "")
                    elif msg_type == "interactive":
                        interactive = msg.get("interactive", {})
                        int_type = interactive.get("type")
                        if int_type == "button_reply":
                            text_body = interactive.get("button_reply", {}).get("title", "")
                        elif int_type == "list_reply":
                            text_body = interactive.get("list_reply", {}).get("title", "")
                    elif msg_type == "location":
                        loc = msg.get("location", {})
                        text_body = f"Location: {loc.get('name', '')} ({loc.get('latitude')}, {loc.get('longitude')})"
                    else:
                        text_body = f"[{msg_type} message]"

                    messages.append(
                        IncomingWhatsAppMessage(
                            message_id=msg_id,
                            from_wa_id=from_wa,
                            from_name=contact_names.get(from_wa),
                            phone_number_id=phone_number_id,
                            timestamp=timestamp,
                            message_type=msg_type,
                            text_body=text_body,
                            raw_data=msg
                        )
                    )

                # Process delivery statuses (sent, delivered, read, failed)
                raw_statuses = value.get("statuses", [])
                for st in raw_statuses:
                    st_id = st.get("id")
                    recipient_id = st.get("recipient_id")
                    status_val = st.get("status", "sent")
                    timestamp = int(st.get("timestamp", 0))
                    errors = st.get("errors")
                    
                    statuses.append(
                        WhatsAppDeliveryStatus(
                            message_id=st_id,
                            recipient_id=recipient_id,
                            status=status_val,
                            timestamp=timestamp,
                            error_details={"errors": errors} if errors else None
                        )
                    )

        return messages, statuses
