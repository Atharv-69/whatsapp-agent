import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, Text, DateTime,
    ForeignKey, JSON, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.core.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    business_associations = relationship("BusinessUser", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")

class BusinessType(Base):
    __tablename__ = "business_types"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    key = Column(String(64), unique=True, index=True, nullable=False)  # 'restaurant', 'gym', 'coaching', 'real_estate', 'custom'
    name = Column(String(128), nullable=False)
    description = Column(Text, nullable=True)
    default_rules_json = Column(JSON, default=dict)
    default_qualification_fields_json = Column(JSON, default=list)
    default_faqs_json = Column(JSON, default=list)
    created_at = Column(DateTime, default=utc_now)
    
    businesses = relationship("Business", back_populates="business_type")

class Business(Base):
    __tablename__ = "businesses"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, index=True, nullable=False)
    business_type_id = Column(String(36), ForeignKey("business_types.id"), nullable=True)
    status = Column(String(32), default="active")  # 'pending_approval', 'active', 'suspended'
    description = Column(Text, nullable=True)
    address = Column(Text, nullable=True)
    phone = Column(String(32), nullable=True)
    email = Column(String(255), nullable=True)
    website = Column(String(512), nullable=True)
    opening_hours_json = Column(JSON, default=dict)
    pricing_info = Column(Text, nullable=True)
    policies = Column(Text, nullable=True)
    contact_instructions = Column(Text, nullable=True)
    custom_fields_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    business_type = relationship("BusinessType", back_populates="businesses")
    user_associations = relationship("BusinessUser", back_populates="business", cascade="all, delete-orphan")
    whatsapp_accounts = relationship("WhatsAppAccount", back_populates="business", cascade="all, delete-orphan")
    customers = relationship("Customer", back_populates="business", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="business", cascade="all, delete-orphan")
    knowledge_sources = relationship("KnowledgeSource", back_populates="business", cascade="all, delete-orphan")
    knowledge_chunks = relationship("KnowledgeChunk", back_populates="business", cascade="all, delete-orphan")
    faqs = relationship("FAQ", back_populates="business", cascade="all, delete-orphan")
    services = relationship("ServiceProduct", back_populates="business", cascade="all, delete-orphan")
    rules = relationship("BusinessRule", back_populates="business", uselist=False, cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="business", cascade="all, delete-orphan")
    qualification_fields = relationship("LeadQualificationField", back_populates="business", cascade="all, delete-orphan")
    enquiries = relationship("Enquiry", back_populates="business", cascade="all, delete-orphan")
    knowledge_gaps = relationship("KnowledgeGap", back_populates="business", cascade="all, delete-orphan")
    analytics_events = relationship("AnalyticsEvent", back_populates="business", cascade="all, delete-orphan")

class BusinessUser(Base):
    __tablename__ = "business_users"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    business_id = Column(String(36), ForeignKey("businesses.id"), nullable=False)
    role = Column(String(32), default="owner")  # 'owner', 'admin'
    created_at = Column(DateTime, default=utc_now)
    
    user = relationship("User", back_populates="business_associations")
    business = relationship("Business", back_populates="user_associations")
    
    __table_args__ = (
        UniqueConstraint("user_id", "business_id", name="uq_user_business"),
    )

class WhatsAppAccount(Base):
    __tablename__ = "whatsapp_accounts"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), nullable=False)
    phone_number_id = Column(String(64), index=True, nullable=False)
    display_phone_number = Column(String(32), nullable=True)
    waba_id = Column(String(64), nullable=True)  # WhatsApp Business Account ID
    access_token = Column(Text, nullable=True)
    webhook_verify_token = Column(String(128), nullable=True)
    provider = Column(String(32), default="mock")  # 'meta' or 'mock'
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utc_now)
    
    business = relationship("Business", back_populates="whatsapp_accounts")
    conversations = relationship("Conversation", back_populates="whatsapp_account")

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    wa_id = Column(String(64), index=True, nullable=False)  # WhatsApp user ID / phone number
    phone_number = Column(String(32), nullable=True)
    name = Column(String(255), nullable=True)
    language_preference = Column(String(16), default="en")  # 'en', 'hi', 'hinglish'
    lead_status = Column(String(32), default="general_enquiry")
    lead_score = Column(Integer, default=0)
    interests_json = Column(JSON, default=list)
    custom_data_json = Column(JSON, default=dict)
    first_seen_at = Column(DateTime, default=utc_now)
    last_seen_at = Column(DateTime, default=utc_now)
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    
    business = relationship("Business", back_populates="customers")
    conversations = relationship("Conversation", back_populates="customer", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="customer", cascade="all, delete-orphan")
    enquiries = relationship("Enquiry", back_populates="customer", cascade="all, delete-orphan")
    
    __table_args__ = (
        UniqueConstraint("business_id", "wa_id", name="uq_business_customer_wa_id"),
        Index("idx_customer_business_wa", "business_id", "wa_id"),
    )

class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    customer_id = Column(String(36), ForeignKey("customers.id"), index=True, nullable=False)
    whatsapp_account_id = Column(String(36), ForeignKey("whatsapp_accounts.id"), nullable=True)
    
    # State machine: AI_ACTIVE, AI_ESCALATING, HUMAN_ACTIVE, AI_PAUSED, RESUME_AI
    state = Column(String(32), default="AI_ACTIVE", index=True, nullable=False)
    intent = Column(String(64), default="general_enquiry")
    summary = Column(Text, nullable=True)
    handoff_reason = Column(Text, nullable=True)
    last_message_at = Column(DateTime, default=utc_now)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    business = relationship("Business", back_populates="conversations")
    customer = relationship("Customer", back_populates="conversations")
    whatsapp_account = relationship("WhatsAppAccount", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="conversation")
    enquiries = relationship("Enquiry", back_populates="conversation")
    feedback = relationship("Feedback", back_populates="conversation", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_conversation_business_state", "business_id", "state"),
    )

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    conversation_id = Column(String(36), ForeignKey("conversations.id"), index=True, nullable=False)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    customer_id = Column(String(36), ForeignKey("customers.id"), nullable=False)
    
    sender_type = Column(String(16), nullable=False)  # 'customer', 'ai', 'human_agent', 'system'
    message_type = Column(String(32), default="text")  # 'text', 'interactive', 'button', 'image', 'location'
    content = Column(Text, nullable=False)
    wa_message_id = Column(String(128), index=True, nullable=True)
    delivery_status = Column(String(32), default="sent")  # 'sent', 'delivered', 'read', 'failed'
    raw_payload_json = Column(JSON, default=dict)
    ai_latency_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=utc_now, index=True)
    
    conversation = relationship("Conversation", back_populates="messages")
    feedback = relationship("Feedback", back_populates="message", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_message_business_created", "business_id", "created_at"),
    )

class KnowledgeSource(Base):
    __tablename__ = "knowledge_sources"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    source_type = Column(String(32), nullable=False)  # 'manual', 'faq', 'website', 'document', 'policy', 'service_catalog'
    title = Column(String(255), nullable=False)
    source_url_or_path = Column(String(512), nullable=True)
    approval_status = Column(String(32), default="approved")  # 'pending_review', 'approved', 'rejected'
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=1)
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    business = relationship("Business", back_populates="knowledge_sources")
    chunks = relationship("KnowledgeChunk", back_populates="knowledge_source", cascade="all, delete-orphan")

class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    knowledge_source_id = Column(String(36), ForeignKey("knowledge_sources.id"), index=True, nullable=False)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    title = Column(String(255), nullable=True)
    content = Column(Text, nullable=False)
    chunk_index = Column(Integer, default=0)
    embedding_json = Column(JSON, nullable=True)  # List[float] embedding vector
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utc_now)
    
    knowledge_source = relationship("KnowledgeSource", back_populates="chunks")
    business = relationship("Business", back_populates="knowledge_chunks")

class FAQ(Base):
    __tablename__ = "faqs"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(64), default="General")
    is_active = Column(Boolean, default=True)
    approval_status = Column(String(32), default="approved")
    created_at = Column(DateTime, default=utc_now)
    
    business = relationship("Business", back_populates="faqs")

class ServiceProduct(Base):
    __tablename__ = "services_products"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    name = Column(String(255), nullable=False)
    category = Column(String(64), nullable=True)
    price = Column(Float, nullable=True)
    price_formatted = Column(String(64), nullable=True)  # e.g., "₹1,500/month"
    description = Column(Text, nullable=True)
    terms = Column(Text, nullable=True)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utc_now)
    
    business = relationship("Business", back_populates="services")

class BusinessRule(Base):
    __tablename__ = "business_rules"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), unique=True, index=True, nullable=False)
    tone = Column(String(64), default="Professional")
    languages_supported_json = Column(JSON, default=lambda: ["English", "Hindi", "Hinglish"])
    discount_enabled = Column(Boolean, default=True)
    max_discount_pct = Column(Float, default=10.0)
    discount_rules_json = Column(JSON, default=dict)
    escalation_rules_json = Column(JSON, default=list)
    never_rules_json = Column(JSON, default=list)
    always_rules_json = Column(JSON, default=list)
    raw_instructions = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    business = relationship("Business", back_populates="rules")

class Lead(Base):
    __tablename__ = "leads"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    customer_id = Column(String(36), ForeignKey("customers.id"), index=True, nullable=False)
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=True)
    
    # Classification: general_enquiry, potential_lead, qualified_lead, high_intent_lead, converted, lost
    status = Column(String(32), default="potential_lead", index=True, nullable=False)
    score = Column(Integer, default=0, index=True)
    estimated_budget = Column(String(64), nullable=True)
    preferred_location = Column(String(255), nullable=True)
    requirement_summary = Column(Text, nullable=True)
    timeline = Column(String(64), nullable=True)
    collected_fields_json = Column(JSON, default=dict)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    business = relationship("Business", back_populates="leads")
    customer = relationship("Customer", back_populates="leads")
    conversation = relationship("Conversation", back_populates="leads")

class LeadQualificationField(Base):
    __tablename__ = "lead_qualification_fields"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    field_key = Column(String(64), nullable=False)  # 'budget', 'location', 'timeline', 'requirements', etc.
    question_prompt = Column(Text, nullable=False)
    field_type = Column(String(32), default="text")  # 'text', 'number', 'choice', 'date'
    is_required = Column(Boolean, default=False)
    priority = Column(Integer, default=1)
    options_json = Column(JSON, default=list)
    created_at = Column(DateTime, default=utc_now)
    
    business = relationship("Business", back_populates="qualification_fields")

class Enquiry(Base):
    __tablename__ = "enquiries"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    customer_id = Column(String(36), ForeignKey("customers.id"), index=True, nullable=False)
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=True)
    
    requested_date = Column(String(32), nullable=True)
    requested_time = Column(String(32), nullable=True)
    purpose = Column(Text, nullable=True)
    # Status: PENDING, CONFIRMED, REJECTED, RESCHEDULED
    status = Column(String(32), default="PENDING", index=True, nullable=False)
    notes = Column(Text, nullable=True)
    admin_response = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    business = relationship("Business", back_populates="enquiries")
    customer = relationship("Customer", back_populates="enquiries")
    conversation = relationship("Conversation", back_populates="enquiries")

class KnowledgeGap(Base):
    __tablename__ = "knowledge_gaps"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    question_text = Column(Text, nullable=False)
    frequency = Column(Integer, default=1)
    last_asked_at = Column(DateTime, default=utc_now)
    status = Column(String(32), default="open")  # 'open', 'resolved', 'ignored'
    resolved_faq_id = Column(String(36), ForeignKey("faqs.id"), nullable=True)
    created_at = Column(DateTime, default=utc_now)
    
    business = relationship("Business", back_populates="knowledge_gaps")

class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=False)
    message_id = Column(String(36), ForeignKey("messages.id"), nullable=True)
    rating = Column(Integer, nullable=False)  # 1 (thumbs up) or -1 (thumbs down)
    reason = Column(String(64), nullable=True)  # 'incorrect_info', 'not_helpful', 'wrong_language', 'should_have_handed_off', 'other'
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    
    conversation = relationship("Conversation", back_populates="feedback")
    message = relationship("Message", back_populates="feedback")

class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=False)
    event_type = Column(String(64), index=True, nullable=False)
    payload_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=utc_now, index=True)
    
    business = relationship("Business", back_populates="analytics_events")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    business_id = Column(String(36), ForeignKey("businesses.id"), index=True, nullable=True)
    user_id = Column(String(36), ForeignKey("users.id"), index=True, nullable=True)
    action = Column(String(64), nullable=False)
    target_type = Column(String(64), nullable=True)
    target_id = Column(String(64), nullable=True)
    details_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=utc_now)
    
    user = relationship("User", back_populates="audit_logs")
