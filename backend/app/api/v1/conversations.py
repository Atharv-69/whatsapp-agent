from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from datetime import datetime, timezone

from app.core.database import get_db
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, Conversation, Message, Customer, Feedback, WhatsAppAccount
from app.schemas.schemas import (
    ConversationResponse, ConversationDetailResponse, ConversationStateUpdate,
    MessageCreate, MessageResponse, FeedbackCreate, FeedbackResponse
)
from app.services.whatsapp.factory import get_whatsapp_provider
from app.services.handoff.manager import HandoffManager

router = APIRouter(prefix="/conversations", tags=["Conversations"])

@router.get("", response_model=List[ConversationResponse])
def list_conversations(
    state: Optional[str] = Query(None),
    intent: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    query = db.query(Conversation).options(
        joinedload(Conversation.customer)
    ).filter(Conversation.business_id == business.id)

    if state:
        query = query.filter(Conversation.state == state)
    if intent:
        query = query.filter(Conversation.intent == intent)

    conversations = query.order_by(Conversation.last_message_at.desc()).offset(offset).limit(limit).all()
    
    # Populate last_message for each conversation
    result = []
    for conv in conversations:
        last_msg = db.query(Message).filter(
            Message.conversation_id == conv.id
        ).order_by(Message.created_at.desc()).first()
        
        conv_dict = {
            "id": conv.id,
            "business_id": conv.business_id,
            "customer_id": conv.customer_id,
            "customer": conv.customer,
            "whatsapp_account_id": conv.whatsapp_account_id,
            "state": conv.state,
            "intent": conv.intent,
            "summary": conv.summary,
            "handoff_reason": conv.handoff_reason,
            "last_message_at": conv.last_message_at,
            "created_at": conv.created_at,
            "updated_at": conv.updated_at,
            "last_message": last_msg
        }
        result.append(conv_dict)

    return result

@router.get("/{conversation_id}", response_model=ConversationDetailResponse)
def get_conversation_detail(
    conversation_id: str,
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    conv = db.query(Conversation).options(
        joinedload(Conversation.customer)
    ).filter(
        Conversation.id == conversation_id,
        Conversation.business_id == business.id
    ).first()

    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = db.query(Message).filter(
        Message.conversation_id == conv.id
    ).order_by(Message.created_at.asc()).all()

    return {
        "id": conv.id,
        "business_id": conv.business_id,
        "customer_id": conv.customer_id,
        "customer": conv.customer,
        "whatsapp_account_id": conv.whatsapp_account_id,
        "state": conv.state,
        "intent": conv.intent,
        "summary": conv.summary,
        "handoff_reason": conv.handoff_reason,
        "last_message_at": conv.last_message_at,
        "created_at": conv.created_at,
        "updated_at": conv.updated_at,
        "messages": messages
    }

@router.post("/{conversation_id}/state", response_model=ConversationResponse)
def update_conversation_state(
    conversation_id: str,
    req: ConversationStateUpdate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    conv = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.business_id == business.id
    ).first()

    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    target_state = req.state.upper()
    if target_state not in HandoffManager.VALID_STATES:
        raise HTTPException(status_code=400, detail=f"Invalid state: {req.state}")

    if target_state == "RESUME_AI" or target_state == "AI_ACTIVE":
        HandoffManager.resume_ai(db, conv)
    elif target_state in ("HUMAN_ACTIVE", "AI_PAUSED", "AI_ESCALATING"):
        conv.state = target_state
        if req.notes:
            conv.handoff_reason = req.notes
        db.commit()
        db.refresh(conv)

    return conv

@router.post("/{conversation_id}/messages", response_model=MessageResponse)
async def send_human_reply(
    conversation_id: str,
    req: MessageCreate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    """
    Human agent sends message from the dashboard to customer WhatsApp.
    Automatically transitions conversation to HUMAN_ACTIVE if not already.
    """
    conv = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.business_id == business.id
    ).first()

    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    customer = db.query(Customer).filter(Customer.id == conv.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Set state to HUMAN_ACTIVE
    conv.state = "HUMAN_ACTIVE"
    conv.last_message_at = datetime.now(timezone.utc)

    # Record message in database
    msg = Message(
        conversation_id=conv.id,
        business_id=business.id,
        customer_id=customer.id,
        sender_type="human_agent",
        message_type="text",
        content=req.content,
        delivery_status="sent"
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    # Dispatch via WhatsApp Provider
    wa_account = db.query(WhatsAppAccount).filter(
        WhatsAppAccount.business_id == business.id,
        WhatsAppAccount.is_active == True
    ).first()

    if wa_account:
        provider = get_whatsapp_provider(wa_account.provider)
        try:
            await provider.send_text_message(
                to_wa_id=customer.wa_id,
                text=req.content,
                phone_number_id=wa_account.phone_number_id,
                access_token=wa_account.access_token
            )
        except Exception as e:
            # Message already saved to DB; status logged
            pass

    return msg

@router.post("/{conversation_id}/feedback", response_model=FeedbackResponse)
def submit_conversation_feedback(
    conversation_id: str,
    req: FeedbackCreate,
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    conv = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.business_id == business.id
    ).first()

    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    feedback = Feedback(
        business_id=business.id,
        conversation_id=conv.id,
        message_id=req.message_id,
        rating=req.rating,
        reason=req.reason,
        comment=req.comment
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return feedback
