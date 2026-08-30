from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models.models import Lead, Customer

class LeadScorer:
    @staticmethod
    def calculate_score(
        intent: str,
        collected_fields: Dict[str, Any],
        has_visited: bool = False
    ) -> Tuple[int, str]:
        """
        Calculate lead score from 0 to 100 based on commercial factors.
        Returns: (score, status)
        Status: 'general_enquiry', 'potential_lead', 'qualified_lead', 'high_intent_lead'
        """
        score = 10

        # Base intent score
        if intent == "high_intent_lead":
            score += 45
        elif intent in ("potential_lead", "discount_request", "booking_enquiry"):
            score += 25
        elif intent == "general_enquiry":
            score += 10

        # Budget articulated (+20)
        if collected_fields.get("budget"):
            score += 20

        # Specific requirement / course / property articulated (+15)
        if any(collected_fields.get(k) for k in ["property_type", "course_interest", "fitness_goal", "requirements"]):
            score += 15

        # Urgency / Timeline (+15)
        timeline = collected_fields.get("timeline", "")
        if timeline == "Immediate":
            score += 20
        elif "week" in timeline.lower():
            score += 10

        # Location provided (+10)
        if collected_fields.get("preferred_location"):
            score += 10

        # Visit / Trial enquiry requested (+15)
        if has_visited or intent == "booking_enquiry":
            score += 15

        # Cap score between 0 and 100
        score = max(0, min(100, score))

        # Status categorization
        if score >= 80:
            status = "high_intent_lead"
        elif score >= 60:
            status = "qualified_lead"
        elif score >= 30:
            status = "potential_lead"
        else:
            status = "general_enquiry"

        return score, status
