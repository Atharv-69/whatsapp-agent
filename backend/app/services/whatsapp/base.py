from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

class IncomingWhatsAppMessage(BaseModel):
    message_id: str
    from_wa_id: str
    from_name: Optional[str] = None
    phone_number_id: str
    timestamp: int
    message_type: str = "text"  # 'text', 'interactive', 'button', 'image', 'location'
    text_body: str = ""
    raw_data: Dict[str, Any] = {}

class WhatsAppDeliveryStatus(BaseModel):
    message_id: str
    recipient_id: str
    status: str  # 'sent', 'delivered', 'read', 'failed'
    timestamp: int
    error_details: Optional[Dict[str, Any]] = None

class WhatsAppProvider(ABC):
    @abstractmethod
    async def send_text_message(
        self,
        to_wa_id: str,
        text: str,
        phone_number_id: str,
        access_token: Optional[str] = None,
        reply_to_message_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send a WhatsApp text message."""
        pass

    @abstractmethod
    def verify_webhook_signature(
        self,
        payload_bytes: bytes,
        signature_header: Optional[str],
        app_secret: Optional[str]
    ) -> bool:
        """Verify Meta X-Hub-Signature-256."""
        pass

    @abstractmethod
    def parse_webhook(
        self,
        payload: Dict[str, Any]
    ) -> tuple[List[IncomingWhatsAppMessage], List[WhatsAppDeliveryStatus]]:
        """Parse incoming webhook payload into normalized messages and delivery status updates."""
        pass
