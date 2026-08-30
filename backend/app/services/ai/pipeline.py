import time
import re
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.models.models import (
    Business, Customer, Conversation, Message, BusinessRule,
    Lead, Enquiry, KnowledgeGap, WhatsAppAccount
)
from app.services.knowledge.vector_store import KnowledgeRetriever
from app.services.leads.detector import LeadDetector
from app.services.leads.scorer import LeadScorer
from app.services.handoff.manager import HandoffManager
from app.services.ai.providers import get_ai_provider
from app.core.logging import logger

class AIResponsePipeline:
    @staticmethod
    def detect_language(text: str) -> str:
        """Detect language: 'hi' (Devanagari), 'hinglish', or 'en'."""
        if re.search(r'[\u0900-\u097F]', text):
            return "hi"
        
        text_lower = text.lower()
        hinglish_words = ["kya", "hai", "kitna", "batao", "kaise", "kab", "fees", "chahiye",
                          "mil sakta", "sir", "bhaiya", "hoga", "hain", "karna", "krna", "nahi",
                          "bataiye", "chahiye", "acha", "theek", "shukriya", "dhanyawad", "namaste"]
        if any(w in text_lower for w in hinglish_words):
            return "hinglish"
            
        return "en"

    @classmethod
    async def process_incoming_message(
        cls,
        db: Session,
        business: Business,
        customer: Customer,
        conversation: Conversation,
        message_text: str,
        wa_message_id: Optional[str] = None,
        whatsapp_account: Optional[WhatsAppAccount] = None
    ) -> Dict[str, Any]:
        """
        Execute the full controlled 12-step AI response pipeline.
        """
        start_time = time.time()
        
        # 1. Normalize message
        normalized_text = message_text.strip()
        
        # 2. Record Customer Message in DB (if not already saved)
        cust_msg = Message(
            conversation_id=conversation.id,
            business_id=business.id,
            customer_id=customer.id,
            sender_type="customer",
            message_type="text",
            content=normalized_text,
            wa_message_id=wa_message_id,
            delivery_status="read"
        )
        db.add(cust_msg)
        customer.last_seen_at = datetime.now(timezone.utc)
        conversation.last_message_at = datetime.now(timezone.utc)
        db.flush()

        # 3. Check Conversation State: If HUMAN_ACTIVE or AI_PAUSED, DO NOT generate AI response
        if conversation.state in ("HUMAN_ACTIVE", "AI_PAUSED"):
            db.commit()
            logger.info(f"Conversation {conversation.id} is in state {conversation.state}; suppressing automated AI response.")
            return {
                "response_text": None,
                "state": conversation.state,
                "suppressed": True,
                "reason": "Human agent has active control"
            }

        # 4. Language & Intent Detection
        detected_lang = cls.detect_language(normalized_text)
        customer.language_preference = detected_lang
        detected_intent = LeadDetector.detect_intent(normalized_text)
        conversation.intent = detected_intent

        # 5. Load Business Rules
        rules = business.rules or BusinessRule(business_id=business.id)
        
        # 6. Check Escalation / Human Handoff Triggers
        should_escalate, handoff_reason = HandoffManager.should_escalate(
            message_text=normalized_text,
            intent=detected_intent,
            rules_escalations=rules.escalation_rules_json
        )

        if should_escalate:
            HandoffManager.trigger_handoff(db, conversation, handoff_reason or "Assistance requested")
            # Generate empathetic escalation response
            if detected_lang == "hi":
                ai_reply = "ज़रूर, मैं आपकी बात अपनी टीम से करवाता हूँ। क्या आप संक्षेप में बता सकते हैं कि आपको किस विषय में सहायता चाहिए?"
            elif detected_lang == "hinglish":
                ai_reply = "Sure! Main aapki baat humari team se connect kar deta hoon. Aap please batayein aapko kis baare mein help chahiye?"
            else:
                ai_reply = "Sure. I'll connect you with our team right away. Could you briefly let me know what you'd like assistance with?"

            # Record AI escalation message
            ai_msg = Message(
                conversation_id=conversation.id,
                business_id=business.id,
                customer_id=customer.id,
                sender_type="ai",
                message_type="text",
                content=ai_reply,
                delivery_status="sent",
                ai_latency_ms=int((time.time() - start_time) * 1000)
            )
            db.add(ai_msg)
            db.commit()
            return {
                "response_text": ai_reply,
                "state": "HUMAN_ACTIVE",
                "handoff_triggered": True,
                "handoff_reason": handoff_reason,
                "detected_language": detected_lang,
                "detected_intent": detected_intent
            }

        # 7. Grounded RAG Retrieval from Approved Knowledge Chunks
        retrieved_chunks = KnowledgeRetriever.search_relevant_chunks(
            db=db,
            business_id=business.id,
            query=normalized_text,
            top_k=5,
            min_score=0.08
        )

        # 8. Record Knowledge Gap if zero relevant information found for a question
        is_question = any(w in normalized_text.lower() for w in ["?", "what", "when", "where", "how", "price", "fee", "kab", "kya", "kitna", "kaise"])
        if not retrieved_chunks and is_question and detected_intent not in ("human_request", "complaint"):
            gap = db.query(KnowledgeGap).filter(
                KnowledgeGap.business_id == business.id,
                KnowledgeGap.question_text == normalized_text,
                KnowledgeGap.status == "open"
            ).first()
            if gap:
                gap.frequency += 1
                gap.last_asked_at = datetime.now(timezone.utc)
            else:
                new_gap = KnowledgeGap(
                    business_id=business.id,
                    question_text=normalized_text,
                    frequency=1,
                    status="open"
                )
                db.add(new_gap)

        # 9. Lead Extraction & Scoring
        lead = db.query(Lead).filter(
            Lead.business_id == business.id,
            Lead.customer_id == customer.id
        ).first()

        current_fields = lead.collected_fields_json if lead else (customer.custom_data_json or {})
        updated_fields = LeadDetector.extract_lead_fields(normalized_text, current_fields)
        
        # Check enquiry
        has_booking = detected_intent == "booking_enquiry"
        if has_booking:
            # Create or update enquiry
            enquiry = Enquiry(
                business_id=business.id,
                customer_id=customer.id,
                conversation_id=conversation.id,
                purpose=normalized_text,
                status="PENDING"
            )
            db.add(enquiry)

        new_score, new_lead_status = LeadScorer.calculate_score(
            intent=detected_intent,
            collected_fields=updated_fields,
            has_visited=has_booking
        )

        if not lead and (new_score >= 25 or has_booking or detected_intent in ("potential_lead", "high_intent_lead")):
            lead = Lead(
                business_id=business.id,
                customer_id=customer.id,
                conversation_id=conversation.id,
                status=new_lead_status,
                score=new_score,
                estimated_budget=updated_fields.get("budget"),
                preferred_location=updated_fields.get("preferred_location"),
                requirement_summary=updated_fields.get("fitness_goal") or updated_fields.get("course_interest") or updated_fields.get("property_type") or normalized_text[:100],
                timeline=updated_fields.get("timeline"),
                collected_fields_json=updated_fields
            )
            db.add(lead)
        elif lead:
            lead.score = max(lead.score, new_score)
            lead.status = new_lead_status
            lead.collected_fields_json = updated_fields
            if updated_fields.get("budget"):
                lead.estimated_budget = updated_fields.get("budget")
            if updated_fields.get("preferred_location"):
                lead.preferred_location = updated_fields.get("preferred_location")
            if updated_fields.get("timeline"):
                lead.timeline = updated_fields.get("timeline")

        customer.lead_score = new_score
        customer.lead_status = new_lead_status
        customer.custom_data_json = updated_fields

        # 10. Prompt Construction (Strict Grounding & Hierarchy)
        knowledge_context = ""
        for i, chk in enumerate(retrieved_chunks):
            knowledge_context += f"- [{chk.get('title', 'Fact')}]: {chk['content']}\n"

        # Structured Business Details
        biz_info = f"Business Name: {business.name}\n"
        if business.description:
            biz_info += f"Description: {business.description}\n"
        if business.address:
            biz_info += f"Address: {business.address}\n"
        if business.phone:
            biz_info += f"Phone: {business.phone}\n"
        if business.pricing_info:
            biz_info += f"Pricing Info: {business.pricing_info}\n"
        if business.policies:
            biz_info += f"Policies: {business.policies}\n"

        never_rules_str = "\n".join(f"- NEVER: {r}" for r in (rules.never_rules_json or []))
        always_rules_str = "\n".join(f"- ALWAYS: {r}" for r in (rules.always_rules_json or []))

        system_prompt = f"""You are the professional WhatsApp AI employee representing {business.name}.
Your job is to assist customers, answer questions accurately, and qualify leads.

[SOURCE-OF-TRUTH HIERARCHY & STRICT NO-HALLUCINATION POLICY]
1. Answer ONLY using the approved business facts provided below.
2. If a customer asks about prices, timings, services, discounts, or policies that are NOT in the approved knowledge, DO NOT GUESS OR INVENT.
3. If unknown: Politely state that you don't have that specific detail right now and offer to connect them with the human team.
4. Tone: {rules.tone}. Keep responses concise, WhatsApp-friendly, clear, and direct. Avoid unnecessary walls of text or excessive emojis.

[BUSINESS RULES & GUIDELINES]
- Tone: {rules.tone}
- Max Discount: {rules.max_discount_pct}% (Apply only if discount is requested and rules permit. Never offer more than {rules.max_discount_pct}%).
{never_rules_str}
{always_rules_str}

[LANGUAGE INSTRUCTION]
- Detected Customer Language: {detected_lang.upper()}
- Respond naturally in {detected_lang.upper()} (English, Hindi, or Hinglish as appropriate to the customer's query).

[STRUCTURED BUSINESS INFO]
{biz_info}

[APPROVED BUSINESS KNOWLEDGE]
{knowledge_context if knowledge_context else "No specific knowledge chunks retrieved."}
"""

        # 11. Generate AI Response
        ai_provider = get_ai_provider()
        ai_reply = await ai_provider.generate_response(
            system_prompt=system_prompt,
            user_message=normalized_text,
            temperature=0.2,
            max_tokens=400
        )

        # 12. Record AI Response in DB
        latency_ms = int((time.time() - start_time) * 1000)
        ai_msg = Message(
            conversation_id=conversation.id,
            business_id=business.id,
            customer_id=customer.id,
            sender_type="ai",
            message_type="text",
            content=ai_reply,
            delivery_status="sent",
            ai_latency_ms=latency_ms
        )
        db.add(ai_msg)
        db.commit()

        logger.info(f"AI response generated for {customer.wa_id} in {latency_ms}ms (Intent: {detected_intent}, Lang: {detected_lang})")

        return {
            "response_text": ai_reply,
            "state": conversation.state,
            "detected_language": detected_lang,
            "detected_intent": detected_intent,
            "lead_score": new_score,
            "lead_status": new_lead_status,
            "handoff_triggered": False,
            "grounded_chunks_used": retrieved_chunks,
            "latency_ms": latency_ms
        }
