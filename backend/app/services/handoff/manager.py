from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.models import Conversation, Customer, Message, Lead
from app.core.logging import logger

class HandoffManager:
    VALID_STATES = ["AI_ACTIVE", "AI_ESCALATING", "HUMAN_ACTIVE", "AI_PAUSED", "RESUME_AI"]

    @staticmethod
    def should_escalate(
        message_text: str,
        intent: str,
        rules_escalations: Optional[List[Dict[str, Any]]] = None,
        unanswered_query: bool = False
    ) -> tuple[bool, Optional[str]]:
        """
        Evaluate whether the conversation must be handed off to human.
        """
        msg = message_text.lower()

        # 1. Customer explicitly requests a human
        if any(w in msg for w in ["talk to someone", "human", "agent", "executive", "representative", "manager", "connect me", "kisi se baat", "call me", "speak to", "real person"]):
            return True, "Customer requested human representative"

        # 2. Customer expresses frustration / complaint
        if any(w in msg for w in ["angry", "fraud", "worst service", "complaint", "cheat", "scam", "shikayat"]):
            return True, "Customer expressed dissatisfaction/complaint"

        # 3. Custom business escalation rules
        if rules_escalations:
            for rule in rules_escalations:
                trigger_word = rule.get("trigger", "").lower()
                if trigger_word and trigger_word in msg:
                    return True, rule.get("reason", f"Triggered rule: {trigger_word}")

        # 4. Sensitive action requiring owner confirmation
        if any(w in msg for w in ["refund", "cancel subscription", "legal", "police"]):
            return True, "Action requires business owner confirmation"

        return False, None

    @staticmethod
    def trigger_handoff(
        db: Session,
        conversation: Conversation,
        reason: str
    ) -> Conversation:
        """
        Transition conversation to HUMAN_ACTIVE and pause AI.
        """
        conversation.state = "HUMAN_ACTIVE"
        conversation.handoff_reason = reason
        db.commit()
        db.refresh(conversation)
        logger.info(f"Human handoff triggered for conversation {conversation.id}: {reason}")
        return conversation

    @staticmethod
    def resume_ai(
        db: Session,
        conversation: Conversation
    ) -> Conversation:
        """
        Return conversation control to AI.
        """
        conversation.state = "AI_ACTIVE"
        conversation.handoff_reason = None
        db.commit()
        db.refresh(conversation)
        logger.info(f"AI resumed for conversation {conversation.id}")
        return conversation

    @staticmethod
    def generate_handoff_summary(
        customer: Customer,
        conversation: Conversation,
        messages: List[Message],
        lead: Optional[Lead] = None
    ) -> Dict[str, Any]:
        """
        Produce a compact, factual summary for human dashboard takeover.
        """
        recent_texts = [f"{m.sender_type}: {m.content}" for m in messages[-6:]]
        summary_text = f"Customer {customer.name or customer.wa_id} requested assistance. "
        if lead and lead.requirement_summary:
            summary_text += f"Lead interest: {lead.requirement_summary}. Budget: {lead.estimated_budget or 'N/A'}. "
        
        return {
            "conversation_id": conversation.id,
            "customer_name": customer.name or "Unknown",
            "whatsapp_id": customer.wa_id,
            "escalation_reason": conversation.handoff_reason or "Assistance requested",
            "lead_score": lead.score if lead else customer.lead_score,
            "lead_status": lead.status if lead else customer.lead_status,
            "recent_messages": recent_texts,
            "summary": summary_text
        }
