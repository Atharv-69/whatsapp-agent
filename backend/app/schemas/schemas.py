from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, EmailStr, Field

# ----------------- AUTH & USERS -----------------

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"
    business: Optional["BusinessResponse"] = None

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    exp: Optional[int] = None

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str
    business_name: str
    business_type_key: Optional[str] = "custom"  # 'restaurant', 'gym', 'coaching', 'real_estate', 'custom'

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: Optional[str]
    is_active: bool
    is_superuser: bool
    created_at: datetime

    class Config:
        from_attributes = True

# ----------------- BUSINESS & TYPES -----------------

class BusinessTypeResponse(BaseModel):
    id: str
    key: str
    name: str
    description: Optional[str]
    default_rules_json: Optional[Dict[str, Any]] = None
    default_qualification_fields_json: Optional[List[Dict[str, Any]]] = None
    default_faqs_json: Optional[List[Dict[str, Any]]] = None

    class Config:
        from_attributes = True

class BusinessCreate(BaseModel):
    name: str
    slug: Optional[str] = None
    business_type_key: Optional[str] = "custom"
    description: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None

class BusinessUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None
    opening_hours_json: Optional[Dict[str, Any]] = None
    pricing_info: Optional[str] = None
    policies: Optional[str] = None
    contact_instructions: Optional[str] = None
    custom_fields_json: Optional[Dict[str, Any]] = None

class BusinessResponse(BaseModel):
    id: str
    name: str
    slug: str
    business_type_id: Optional[str]
    status: str
    description: Optional[str]
    address: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    website: Optional[str]
    opening_hours_json: Optional[Dict[str, Any]]
    pricing_info: Optional[str]
    policies: Optional[str]
    contact_instructions: Optional[str]
    custom_fields_json: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ----------------- WHATSAPP ACCOUNT -----------------

class WhatsAppAccountCreate(BaseModel):
    phone_number_id: str
    display_phone_number: Optional[str] = None
    waba_id: Optional[str] = None
    access_token: Optional[str] = None
    webhook_verify_token: Optional[str] = None
    provider: str = "mock"  # 'meta' or 'mock'

class WhatsAppAccountUpdate(BaseModel):
    phone_number_id: Optional[str] = None
    display_phone_number: Optional[str] = None
    waba_id: Optional[str] = None
    access_token: Optional[str] = None
    webhook_verify_token: Optional[str] = None
    provider: Optional[str] = None
    is_active: Optional[bool] = None

class WhatsAppAccountResponse(BaseModel):
    id: str
    business_id: str
    phone_number_id: str
    display_phone_number: Optional[str]
    waba_id: Optional[str]
    provider: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# ----------------- CUSTOMERS -----------------

class CustomerResponse(BaseModel):
    id: str
    business_id: str
    wa_id: str
    phone_number: Optional[str]
    name: Optional[str]
    language_preference: str
    lead_status: str
    lead_score: int
    interests_json: Optional[List[str]] = []
    custom_data_json: Optional[Dict[str, Any]] = {}
    first_seen_at: datetime
    last_seen_at: datetime
    notes: Optional[str]

    class Config:
        from_attributes = True

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    language_preference: Optional[str] = None
    lead_status: Optional[str] = None
    lead_score: Optional[int] = None
    notes: Optional[str] = None

# ----------------- MESSAGES & CONVERSATIONS -----------------

class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    business_id: str
    customer_id: str
    sender_type: str  # 'customer', 'ai', 'human_agent', 'system'
    message_type: str
    content: str
    wa_message_id: Optional[str]
    delivery_status: str
    ai_latency_ms: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    content: str
    message_type: str = "text"

class ConversationResponse(BaseModel):
    id: str
    business_id: str
    customer_id: str
    customer: Optional[CustomerResponse] = None
    whatsapp_account_id: Optional[str]
    state: str  # 'AI_ACTIVE', 'AI_ESCALATING', 'HUMAN_ACTIVE', 'AI_PAUSED', 'RESUME_AI'
    intent: Optional[str]
    summary: Optional[str]
    handoff_reason: Optional[str]
    last_message_at: datetime
    created_at: datetime
    updated_at: datetime
    last_message: Optional[MessageResponse] = None

    class Config:
        from_attributes = True

class ConversationDetailResponse(ConversationResponse):
    messages: List[MessageResponse] = []

class ConversationStateUpdate(BaseModel):
    state: str  # 'AI_ACTIVE', 'AI_PAUSED', 'HUMAN_ACTIVE', 'RESUME_AI'
    notes: Optional[str] = None

# ----------------- KNOWLEDGE BASE -----------------

class FAQCreate(BaseModel):
    question: str
    answer: str
    category: Optional[str] = "General"

class FAQUpdate(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None
    category: Optional[str] = None
    is_active: Optional[bool] = None

class FAQResponse(BaseModel):
    id: str
    business_id: str
    question: str
    answer: str
    category: str
    is_active: bool
    approval_status: str
    created_at: datetime

    class Config:
        from_attributes = True

class ServiceProductCreate(BaseModel):
    name: str
    category: Optional[str] = None
    price: Optional[float] = None
    price_formatted: Optional[str] = None
    description: Optional[str] = None
    terms: Optional[str] = None

class ServiceProductResponse(BaseModel):
    id: str
    business_id: str
    name: str
    category: Optional[str]
    price: Optional[float]
    price_formatted: Optional[str]
    description: Optional[str]
    terms: Optional[str]
    is_available: bool
    created_at: datetime

    class Config:
        from_attributes = True

class KnowledgeSourceCreate(BaseModel):
    source_type: str  # 'manual', 'faq', 'website', 'document', 'policy'
    title: str
    content: Optional[str] = None
    source_url_or_path: Optional[str] = None
    priority: int = 1

class KnowledgeSourceResponse(BaseModel):
    id: str
    business_id: str
    source_type: str
    title: str
    source_url_or_path: Optional[str]
    approval_status: str  # 'pending_review', 'approved', 'rejected'
    is_active: bool
    priority: int
    metadata_json: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    chunk_count: Optional[int] = 0

    class Config:
        from_attributes = True

class KnowledgeSourceApproval(BaseModel):
    approval_status: str  # 'approved' or 'rejected'
    is_active: Optional[bool] = True

class WebsiteScrapeRequest(BaseModel):
    url: str
    title: Optional[str] = None
    max_pages: int = 1

# ----------------- BUSINESS RULES -----------------

class BusinessRuleUpdate(BaseModel):
    tone: Optional[str] = "Professional"
    languages_supported_json: Optional[List[str]] = ["English", "Hindi", "Hinglish"]
    discount_enabled: Optional[bool] = True
    max_discount_pct: Optional[float] = 10.0
    discount_rules_json: Optional[Dict[str, Any]] = None
    escalation_rules_json: Optional[List[Dict[str, Any]]] = None
    never_rules_json: Optional[List[str]] = None
    always_rules_json: Optional[List[str]] = None
    raw_instructions: Optional[str] = None

class BusinessRuleResponse(BaseModel):
    id: str
    business_id: str
    tone: str
    languages_supported_json: List[str]
    discount_enabled: bool
    max_discount_pct: float
    discount_rules_json: Dict[str, Any]
    escalation_rules_json: List[Any]
    never_rules_json: List[str]
    always_rules_json: List[str]
    raw_instructions: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ----------------- LEADS & QUALIFICATION -----------------

class LeadQualificationFieldCreate(BaseModel):
    field_key: str
    question_prompt: str
    field_type: str = "text"
    is_required: bool = False
    priority: int = 1
    options_json: Optional[List[str]] = []

class LeadQualificationFieldResponse(BaseModel):
    id: str
    business_id: str
    field_key: str
    question_prompt: str
    field_type: str
    is_required: bool
    priority: int
    options_json: List[str]
    created_at: datetime

    class Config:
        from_attributes = True

class LeadResponse(BaseModel):
    id: str
    business_id: str
    customer_id: str
    customer: Optional[CustomerResponse] = None
    conversation_id: Optional[str]
    status: str
    score: int
    estimated_budget: Optional[str]
    preferred_location: Optional[str]
    requirement_summary: Optional[str]
    timeline: Optional[str]
    collected_fields_json: Optional[Dict[str, Any]]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class LeadUpdate(BaseModel):
    status: Optional[str] = None
    score: Optional[int] = None
    estimated_budget: Optional[str] = None
    preferred_location: Optional[str] = None
    requirement_summary: Optional[str] = None
    timeline: Optional[str] = None
    notes: Optional[str] = None

# ----------------- ENQUIRIES -----------------

class EnquiryCreate(BaseModel):
    customer_wa_id: str
    customer_name: Optional[str] = None
    requested_date: Optional[str] = None
    requested_time: Optional[str] = None
    purpose: Optional[str] = None
    notes: Optional[str] = None

class EnquiryUpdate(BaseModel):
    status: str  # 'PENDING', 'CONFIRMED', 'REJECTED', 'RESCHEDULED'
    admin_response: Optional[str] = None
    requested_date: Optional[str] = None
    requested_time: Optional[str] = None
    notes: Optional[str] = None

class EnquiryResponse(BaseModel):
    id: str
    business_id: str
    customer_id: str
    customer: Optional[CustomerResponse] = None
    conversation_id: Optional[str]
    requested_date: Optional[str]
    requested_time: Optional[str]
    purpose: Optional[str]
    status: str
    notes: Optional[str]
    admin_response: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ----------------- KNOWLEDGE GAPS -----------------

class KnowledgeGapResponse(BaseModel):
    id: str
    business_id: str
    question_text: str
    frequency: int
    last_asked_at: datetime
    status: str
    resolved_faq_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class KnowledgeGapResolve(BaseModel):
    answer: str
    category: Optional[str] = "General"

# ----------------- FEEDBACK -----------------

class FeedbackCreate(BaseModel):
    conversation_id: str
    message_id: Optional[str] = None
    rating: int  # 1 or -1
    reason: Optional[str] = None
    comment: Optional[str] = None

class FeedbackResponse(BaseModel):
    id: str
    business_id: str
    conversation_id: str
    message_id: Optional[str]
    rating: int
    reason: Optional[str]
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# ----------------- ANALYTICS -----------------

class AnalyticsSummaryResponse(BaseModel):
    total_conversations: int
    ai_responses_count: int
    ai_resolution_rate_pct: Optional[float] = None
    human_handoffs_count: int
    total_leads_count: int
    qualified_leads_count: int
    high_intent_leads_count: int
    conversions_count: int
    open_enquiries_count: int
    knowledge_gaps_count: int
    average_response_latency_ms: int
    language_distribution: Dict[str, int]
    intent_distribution: Dict[str, int]
    daily_conversations: List[Dict[str, Any]]

# ----------------- TESTING SANDBOX -----------------

class SandboxChatRequest(BaseModel):
    message: str
    customer_wa_id: Optional[str] = "test_user_999"
    customer_name: Optional[str] = "Test Customer"
    simulate_language: Optional[str] = None  # 'en', 'hi', 'hinglish'

class SandboxChatResponse(BaseModel):
    response: str
    detected_language: str
    detected_intent: str
    lead_score: int
    lead_status: str
    handoff_triggered: bool
    handoff_reason: Optional[str] = None
    grounded_chunks_used: List[Dict[str, Any]] = []
    rules_applied: List[str] = []
    latency_ms: int

class TestScenarioRunRequest(BaseModel):
    scenario_key: str  # 'restaurant_hours', 'gym_unknown_price', 'hindi_query', 'discount_enforcement', 'handoff_request', etc.
    template_key: Optional[str] = "gym"

class TestScenarioRunResult(BaseModel):
    scenario_key: str
    title: str
    user_input: str
    expected_behavior: str
    actual_response: str
    passed: bool
    evaluation_metrics: Dict[str, Any]
