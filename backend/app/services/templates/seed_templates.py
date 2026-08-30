from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.models import BusinessType

TEMPLATES_DATA: List[Dict[str, Any]] = [
    {
        "key": "restaurant",
        "name": "Restaurant & Cafe",
        "description": "Template for restaurants, cafes, cloud kitchens, and bakeries.",
        "default_rules_json": {
            "tone": "Warm and Professional",
            "max_discount_pct": 10.0,
            "never_rules": ["Never promise home delivery outside standard delivery zone", "Never confirm table reservation without owner approval", "Never quote unlisted dish prices"],
            "always_rules": ["Suggest chef specials when asked for recommendations", "Provide exact dietary tags (Veg/Non-Veg/Jain) when asked"]
        },
        "default_qualification_fields_json": [
            {"field_key": "party_size", "question_prompt": "How many guests will be joining?", "is_required": True, "priority": 1},
            {"field_key": "preferred_time", "question_prompt": "What time would you prefer to visit?", "is_required": True, "priority": 2},
            {"field_key": "dietary_preference", "question_prompt": "Any specific dietary preferences (Veg, Jain, etc.)?", "is_required": False, "priority": 3}
        ],
        "default_faqs_json": [
            {"question": "What are your opening hours?", "answer": "We are open daily from 11:00 AM to 11:00 PM for dine-in and takeaway.", "category": "Timings"},
            {"question": "Do you offer home delivery?", "answer": "Yes, we offer direct delivery within a 5 km radius.", "category": "Delivery"},
            {"question": "Can I reserve a table for this evening?", "answer": "Yes! Please share your party size and preferred time. We will submit your reservation request to the team for instant confirmation.", "category": "Reservations"}
        ]
    },
    {
        "key": "gym",
        "name": "Gym & Fitness Club",
        "description": "Template for gyms, fitness clubs, crossfit boxes, and yoga studios.",
        "default_rules_json": {
            "tone": "Energetic and Professional",
            "max_discount_pct": 10.0,
            "never_rules": ["Never invent membership prices not listed in approved plans", "Never promise personal trainer availability without checking schedule"],
            "always_rules": ["Invite prospective members for a free 1-day trial session", "Highlight equipment and trainer qualifications"]
        },
        "default_qualification_fields_json": [
            {"field_key": "fitness_goal", "question_prompt": "What is your main fitness goal (e.g., Weight loss, Muscle gain, General fitness)?", "is_required": True, "priority": 1},
            {"field_key": "preferred_time_slot", "question_prompt": "Do you prefer morning (6 AM - 10 AM) or evening (5 PM - 10 PM) workouts?", "is_required": False, "priority": 2},
            {"field_key": "experience_level", "question_prompt": "Are you a beginner or have you worked out before?", "is_required": False, "priority": 3}
        ],
        "default_faqs_json": [
            {"question": "What is your monthly gym fee?", "answer": "Our standard membership starts at ₹1,500/month. We also offer quarterly (₹3,800) and annual (₹12,000) packages.", "category": "Pricing"},
            {"question": "What are the gym timings?", "answer": "Monday to Saturday: 6:00 AM - 10:00 PM. Sunday: 7:00 AM - 1:00 PM.", "category": "Timings"},
            {"question": "Do you provide personal trainers?", "answer": "Yes, certified personal trainers are available. Personal training packages start at ₹3,000/month.", "category": "Training"}
        ]
    },
    {
        "key": "coaching",
        "name": "Coaching & Training Institute",
        "description": "Template for competitive exam coaching, tuition centers, and skill academies.",
        "default_rules_json": {
            "tone": "Academic, Encouraging and Professional",
            "max_discount_pct": 5.0,
            "never_rules": ["Never guarantee exam results or specific ranks", "Never quote unlisted scholarship discounts without score verification"],
            "always_rules": ["Encourage booking a free demo class", "Collect student class/exam target details"]
        },
        "default_qualification_fields_json": [
            {"field_key": "target_exam", "question_prompt": "Which exam or class are you preparing for (e.g., NEET, JEE, Class 10/12)?", "is_required": True, "priority": 1},
            {"field_key": "student_name", "question_prompt": "May I know the student's name?", "is_required": True, "priority": 2},
            {"field_key": "current_standard", "question_prompt": "Which grade or standard is the student currently studying in?", "is_required": False, "priority": 3}
        ],
        "default_faqs_json": [
            {"question": "What courses do you offer?", "answer": "We offer comprehensive coaching programs for NEET, JEE (Main & Advanced), and CBSE Classes 9 to 12.", "category": "Courses"},
            {"question": "When do new batches start?", "answer": "New foundation batches commence on the 1st and 15th of every month. Weekend batches are also available.", "category": "Admissions"},
            {"question": "Can I attend a demo class before joining?", "answer": "Yes! We provide 2 free demo classes so you can experience our faculty and teaching methodology.", "category": "Demo"}
        ]
    },
    {
        "key": "real_estate",
        "name": "Real Estate Agency / Developer",
        "description": "Template for property dealers, real estate agents, and builders.",
        "default_rules_json": {
            "tone": "Trustworthy, Knowledgeable and Professional",
            "max_discount_pct": 0.0,
            "never_rules": ["Never commit to price reductions without builder approval", "Never claim property possession dates not verified in RERA documents"],
            "always_rules": ["Collect budget range and preferred location", "Offer on-site property visit with pickup assistance"]
        },
        "default_qualification_fields_json": [
            {"field_key": "budget", "question_prompt": "What is your target budget range for this property?", "is_required": True, "priority": 1},
            {"field_key": "property_type", "question_prompt": "Are you looking for a 1BHK, 2BHK, 3BHK, Villa, or Commercial space?", "is_required": True, "priority": 2},
            {"field_key": "preferred_location", "question_prompt": "Which specific localities or sectors are you interested in?", "is_required": True, "priority": 3},
            {"field_key": "purchase_timeline", "question_prompt": "How soon are you planning to make a purchase (e.g. Immediate, 1-3 months)?", "is_required": False, "priority": 4}
        ],
        "default_faqs_json": [
            {"question": "What properties are currently available?", "answer": "We have ready-to-move and under-construction 2BHK and 3BHK luxury apartments starting from ₹45 Lakhs.", "category": "Properties"},
            {"question": "Are your properties RERA approved?", "answer": "Yes, 100% of our listed projects are RERA registered with clear titles and bank loan approvals.", "category": "Compliance"},
            {"question": "Can I schedule a site visit?", "answer": "Certainly! Please let us know your preferred date and time, and our property advisor will assist you on-site.", "category": "Site Visits"}
        ]
    },
    {
        "key": "custom",
        "name": "Custom Business",
        "description": "Generic starter template suitable for any Indian SMB.",
        "default_rules_json": {
            "tone": "Professional and Courteous",
            "max_discount_pct": 10.0,
            "never_rules": ["Never fabricate pricing, discounts, or policies"],
            "always_rules": ["Answer accurately from approved business information"]
        },
        "default_qualification_fields_json": [
            {"field_key": "requirement", "question_prompt": "How can we help you today?", "is_required": True, "priority": 1}
        ],
        "default_faqs_json": [
            {"question": "What are your business hours?", "answer": "We are open Monday to Saturday from 9:00 AM to 7:00 PM.", "category": "General"}
        ]
    }
]

def seed_business_types(db: Session):
    for item in TEMPLATES_DATA:
        existing = db.query(BusinessType).filter(BusinessType.key == item["key"]).first()
        if not existing:
            bt = BusinessType(
                key=item["key"],
                name=item["name"],
                description=item["description"],
                default_rules_json=item["default_rules_json"],
                default_qualification_fields_json=item["default_qualification_fields_json"],
                default_faqs_json=item["default_faqs_json"]
            )
            db.add(bt)
    db.commit()
