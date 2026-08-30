from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.core.tenant import get_current_business_context
from app.models.models import (
    Business, Conversation, Message, Customer, Lead, Enquiry, KnowledgeGap
)
from app.schemas.schemas import AnalyticsSummaryResponse

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/summary", response_model=AnalyticsSummaryResponse)
def get_analytics_summary(
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    total_convs = db.query(Conversation).filter(Conversation.business_id == business.id).count()
    
    ai_msgs = db.query(Message).filter(
        Message.business_id == business.id,
        Message.sender_type == "ai"
    ).all()
    ai_responses_count = len(ai_msgs)
    
    latencies = [m.ai_latency_ms for m in ai_msgs if m.ai_latency_ms is not None]
    avg_latency = int(sum(latencies) / len(latencies)) if latencies else 320

    handoffs_count = db.query(Conversation).filter(
        Conversation.business_id == business.id,
        Conversation.state.in_(["HUMAN_ACTIVE", "AI_PAUSED", "AI_ESCALATING"])
    ).count()

    total_leads = db.query(Lead).filter(Lead.business_id == business.id).count()
    qualified_leads = db.query(Lead).filter(
        Lead.business_id == business.id,
        Lead.status == "qualified_lead"
    ).count()
    high_intent_leads = db.query(Lead).filter(
        Lead.business_id == business.id,
        Lead.status == "high_intent_lead"
    ).count()
    conversions = db.query(Lead).filter(
        Lead.business_id == business.id,
        Lead.status == "converted"
    ).count()

    open_enquiries = db.query(Enquiry).filter(
        Enquiry.business_id == business.id,
        Enquiry.status == "PENDING"
    ).count()

    open_gaps = db.query(KnowledgeGap).filter(
        KnowledgeGap.business_id == business.id,
        KnowledgeGap.status == "open"
    ).count()

    resolution_rate = None
    if total_convs > 0:
        resolution_rate = round(max(0.0, float((total_convs - handoffs_count) / total_convs * 100)), 1)

    # Language distribution
    customers = db.query(Customer).filter(Customer.business_id == business.id).all()
    lang_dist = {"English": 0, "Hindi": 0, "Hinglish": 0}
    for c in customers:
        pref = c.language_preference or "en"
        if pref == "hi":
            lang_dist["Hindi"] += 1
        elif pref == "hinglish":
            lang_dist["Hinglish"] += 1
        else:
            lang_dist["English"] += 1

    # Intent distribution
    convs = db.query(Conversation).filter(Conversation.business_id == business.id).all()
    intent_dist = {}
    for c in convs:
        it = c.intent or "general_enquiry"
        intent_dist[it] = intent_dist.get(it, 0) + 1

    # Daily activity (last 7 days)
    daily = []
    now = datetime.now(timezone.utc)
    for i in range(6, -1, -1):
        day_date = now - timedelta(days=i)
        day_str = day_date.strftime("%Y-%m-%d")
        day_count = db.query(Conversation).filter(
            Conversation.business_id == business.id,
            func.date(Conversation.created_at) == day_str
        ).count()
        daily.append({"date": day_str, "conversations": day_count})

    return {
        "total_conversations": total_convs,
        "ai_responses_count": ai_responses_count,
        "ai_resolution_rate_pct": resolution_rate,
        "human_handoffs_count": handoffs_count,
        "total_leads_count": total_leads,
        "qualified_leads_count": qualified_leads,
        "high_intent_leads_count": high_intent_leads,
        "conversions_count": conversions,
        "open_enquiries_count": open_enquiries,
        "knowledge_gaps_count": open_gaps,
        "average_response_latency_ms": avg_latency,
        "language_distribution": lang_dist,
        "intent_distribution": intent_dist,
        "daily_conversations": daily
    }
