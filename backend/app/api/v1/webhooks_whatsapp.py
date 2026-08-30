import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, Request, Response, Query, HTTPException, status, Header
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.core.logging import logger
from app.models.models import (
    Business, WhatsAppAccount, Customer, Conversation, Message
)
from app.services.whatsapp.factory import get_whatsapp_provider
from app.services.ai.pipeline import AIResponsePipeline

router = APIRouter(prefix="/webhooks/whatsapp", tags=["WhatsApp Webhook"])

@router.get("")
@router.get("/")
def verify_whatsapp_webhook(
    hub_mode: Optional[str] = Query(None, alias="hub.mode"),
    hub_verify_token: Optional[str] = Query(None, alias="hub.verify_token"),
    hub_challenge: Optional[str] = Query(None, alias="hub.challenge"),
    db: Session = Depends(get_db)
):
    """
    Official Meta WhatsApp Cloud API Webhook Verification Endpoint.
    """
    logger.info(f"Webhook verification challenge received: mode={hub_mode}, token={hub_verify_token}")
    
    if hub_mode == "subscribe" and hub_verify_token:
        # Check against global setting or registered WhatsApp accounts
        if hub_verify_token == settings.WHATSAPP_WEBHOOK_VERIFY_TOKEN:
            return Response(content=hub_challenge, media_type="text/plain")
            
        account = db.query(WhatsAppAccount).filter(
            WhatsAppAccount.webhook_verify_token == hub_verify_token
        ).first()
        if account:
            return Response(content=hub_challenge, media_type="text/plain")

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Webhook verification failed: invalid verify token"
    )

@router.post("")
@router.post("/")
async def handle_whatsapp_webhook(
    request: Request,
    x_hub_signature_256: Optional[str] = Header(None, alias="X-Hub-Signature-256"),
    db: Session = Depends(get_db)
):
    """
    Official Meta WhatsApp Cloud API Incoming Message & Status Handler.
    """
    body_bytes = await request.body()
    provider = get_whatsapp_provider()

    # Signature verification
    if settings.WHATSAPP_APP_SECRET and not provider.verify_webhook_signature(
        payload_bytes=body_bytes,
        signature_header=x_hub_signature_256,
        app_secret=settings.WHATSAPP_APP_SECRET
    ):
        logger.error("Invalid webhook signature")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid signature")

    try:
        payload = json.loads(body_bytes.decode("utf-8"))
    except Exception as e:
        logger.error(f"Malformed webhook JSON: {str(e)}")
        return {"status": "error", "message": "Invalid JSON"}

    messages, statuses = provider.parse_webhook(payload)

    # 1. Update delivery statuses
    for st in statuses:
        if st.message_id:
            msg_record = db.query(Message).filter(Message.wa_message_id == st.message_id).first()
            if msg_record:
                msg_record.delivery_status = st.status
                db.commit()

    # 2. Process incoming messages
    for msg in messages:
        # Idempotency Check: Check if message ID already processed
        if msg.message_id:
            existing = db.query(Message).filter(Message.wa_message_id == msg.message_id).first()
            if existing:
                logger.info(f"Duplicate webhook message {msg.message_id} ignored (idempotent)")
                continue

        # Match Business Tenant from WhatsApp phone_number_id
        wa_account = None
        if msg.phone_number_id:
            wa_account = db.query(WhatsAppAccount).filter(
                WhatsAppAccount.phone_number_id == msg.phone_number_id,
                WhatsAppAccount.is_active == True
            ).first()

        # Fallback to first active business if not mapped
        if not wa_account:
            wa_account = db.query(WhatsAppAccount).filter(WhatsAppAccount.is_active == True).first()

        if not wa_account:
            logger.error(f"No active WhatsApp account found for incoming message {msg.from_wa_id}")
            continue

        business = wa_account.business

        # Resolve or create Customer
        customer = db.query(Customer).filter(
            Customer.business_id == business.id,
            Customer.wa_id == msg.from_wa_id
        ).first()

        if not customer:
            customer = Customer(
                business_id=business.id,
                wa_id=msg.from_wa_id,
                phone_number=msg.from_wa_id,
                name=msg.from_name or "WhatsApp Customer",
                first_seen_at=datetime.now(timezone.utc),
                last_seen_at=datetime.now(timezone.utc)
            )
            db.add(customer)
            db.flush()
        elif msg.from_name and (not customer.name or customer.name == "WhatsApp Customer"):
            customer.name = msg.from_name

        # Resolve or create Active Conversation
        conversation = db.query(Conversation).filter(
            Conversation.business_id == business.id,
            Conversation.customer_id == customer.id
        ).order_by(Conversation.created_at.desc()).first()

        if not conversation:
            conversation = Conversation(
                business_id=business.id,
                customer_id=customer.id,
                whatsapp_account_id=wa_account.id,
                state="AI_ACTIVE"
            )
            db.add(conversation)
            db.flush()

        # Run the AI Response Pipeline
        result = await AIResponsePipeline.process_incoming_message(
            db=db,
            business=business,
            customer=customer,
            conversation=conversation,
            message_text=msg.text_body,
            wa_message_id=msg.message_id,
            whatsapp_account=wa_account
        )

        # Dispatch outgoing WhatsApp message if AI response generated and not suppressed
        ai_reply = result.get("response_text")
        if ai_reply and not result.get("suppressed"):
            try:
                wa_resp = await provider.send_text_message(
                    to_wa_id=msg.from_wa_id,
                    text=ai_reply,
                    phone_number_id=wa_account.phone_number_id,
                    access_token=wa_account.access_token,
                    reply_to_message_id=msg.message_id
                )
                logger.info(f"Outgoing WhatsApp response dispatched to {msg.from_wa_id}")
            except Exception as e:
                logger.error(f"Failed to dispatch WhatsApp message to {msg.from_wa_id}: {str(e)}")

    return {"status": "success", "processed_messages": len(messages), "processed_statuses": len(statuses)}

@router.post("/simulate")
async def simulate_incoming_message(
    payload: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """
    Simulation endpoint for testing WhatsApp interactions directly from the dashboard / tests.
    Payload: { "business_id": "...", "from_wa_id": "...", "from_name": "...", "text": "..." }
    """
    business_id = payload.get("business_id")
    if not business_id:
        biz = db.query(Business).first()
        if not biz:
            raise HTTPException(status_code=404, detail="No business exists in system")
        business_id = biz.id

    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    from_wa_id = str(payload.get("from_wa_id", "919999988888"))
    from_name = payload.get("from_name", "Test User")
    text = payload.get("text", "")

    # Customer
    customer = db.query(Customer).filter(
        Customer.business_id == business.id,
        Customer.wa_id == from_wa_id
    ).first()

    if not customer:
        customer = Customer(
            business_id=business.id,
            wa_id=from_wa_id,
            phone_number=from_wa_id,
            name=from_name
        )
        db.add(customer)
        db.flush()

    # Conversation
    conversation = db.query(Conversation).filter(
        Conversation.business_id == business.id,
        Conversation.customer_id == customer.id
    ).order_by(Conversation.created_at.desc()).first()

    if not conversation:
        conversation = Conversation(
            business_id=business.id,
            customer_id=customer.id,
            state="AI_ACTIVE"
        )
        db.add(conversation)
        db.flush()

    # Pipeline
    result = await AIResponsePipeline.process_incoming_message(
        db=db,
        business=business,
        customer=customer,
        conversation=conversation,
        message_text=text
    )

    return {
        "status": "success",
        "conversation_id": conversation.id,
        "customer_id": customer.id,
        "pipeline_result": result
    }
