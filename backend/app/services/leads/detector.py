import re
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.models import LeadQualificationField, Lead, Customer

class LeadDetector:
    COMMERCIAL_KEYWORDS = [
        "price", "pricing", "fees", "cost", "how much", "kitna", "discount", "offer",
        "admission", "enroll", "join", "membership", "flat", "bhk", "property", "buy",
        "purchase", "visit", "demo", "trial", "batch", "course", "table booking", "order",
        "appointment", "schedule", "interested", "chahiye", "lena hai"
    ]

    HIGH_INTENT_KEYWORDS = [
        "ready to buy", "immediate", "today", "tomorrow", "this week", "book now",
        "admission lena hai", "join karna hai", "site visit", "final price",
        "where to pay", "payment link", "gpay", "upi", "pay now", "confirm booking"
    ]

    @classmethod
    def detect_intent(cls, message: str) -> str:
        msg = message.lower().strip()
        
        # Check human request first
        if any(w in msg for w in ["human", "agent", "person", "executive", "talk to", "speak to", "call me", "kisi se baat"]):
            return "human_request"
            
        # Check complaint
        if any(w in msg for w in ["bad service", "fraud", "complaint", "worst", "refund", "not working", "kharab", "ganda", "shikayat"]):
            return "complaint"

        # Check visit/appointment enquiry
        if any(w in msg for w in ["visit", "appointment", "demo", "trial", "site visit", "slot", "aana chahta"]):
            return "booking_enquiry"

        # Check discount
        if any(w in msg for w in ["discount", "offer", "coupon", "kam karo", "kam hoga"]):
            return "discount_request"

        # Check high intent
        if any(w in msg for w in cls.HIGH_INTENT_KEYWORDS):
            return "high_intent_lead"

        # Check commercial lead intent
        if any(w in msg for w in cls.COMMERCIAL_KEYWORDS):
            return "potential_lead"

        return "general_enquiry"

    @classmethod
    def extract_lead_fields(cls, message: str, current_fields: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract structured customer attributes from conversational message.
        """
        msg = message.lower()
        extracted = dict(current_fields)

        # 1. Budget extraction
        budget_match = re.search(r'(?:₹|rs\.?|inr|budget|around|upto|under)?\s*(\d+[\d,]*\s*(?:k|lac|lakh|cr|crore|thousand)?)', msg)
        if budget_match and any(b in msg for b in ["budget", "₹", "rs", "lakh", "lac", "k", "crore", "cr", "under", "around"]):
            extracted["budget"] = budget_match.group(0).strip()

        # 2. Timeline extraction
        if any(w in msg for w in ["immediate", "today", "asap", "urgently", "turant"]):
            extracted["timeline"] = "Immediate"
        elif any(w in msg for w in ["this week", "next week", "is hafte"]):
            extracted["timeline"] = "Within 1-2 weeks"
        elif any(w in msg for w in ["next month", "1 month", "2 months"]):
            extracted["timeline"] = "1-2 months"

        # 3. Location extraction
        loc_match = re.search(r'(?:in|at|near|location|area)\s+([a-zA-Z\s]+)', message, re.IGNORECASE)
        if loc_match and len(loc_match.group(1).strip().split()) <= 4:
            loc_candidate = loc_match.group(1).strip()
            if not any(w in loc_candidate.lower() for w in ["the", "a", "my", "your", "this", "that"]):
                extracted["preferred_location"] = loc_candidate

        # 4. Property type / Service Requirement
        if any(w in msg for w in ["1bhk", "2bhk", "3bhk", "4bhk", "villa", "plot"]):
            bhk = re.search(r'([1-4]\s*bhk|villa|plot)', msg)
            if bhk:
                extracted["property_type"] = bhk.group(1).upper().replace(" ", "")

        if any(w in msg for w in ["neet", "jee", "upsc", "ssc", "class 11", "class 12", "foundation"]):
            course = re.search(r'(neet|jee|upsc|ssc|class\s*1[0-2]|foundation)', msg)
            if course:
                extracted["course_interest"] = course.group(1).upper()

        if any(w in msg for w in ["personal training", "weight loss", "muscle gain", "crossfit", "yoga"]):
            extracted["fitness_goal"] = re.search(r'(personal training|weight loss|muscle gain|crossfit|yoga)', msg).group(1).title()

        return extracted
