"""initial_migration

Revision ID: 3b070824eab3
Revises: 
Create Date: 2026-09-01 22:16:53.166655

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '3b070824eab3'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. users
    op.create_table(
        'users',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('is_superuser', sa.Boolean(), nullable=True, default=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)

    # 2. business_types
    op.create_table(
        'business_types',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('key', sa.String(length=64), nullable=False),
        sa.Column('name', sa.String(length=128), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('default_rules_json', sa.JSON(), nullable=True),
        sa.Column('default_qualification_fields_json', sa.JSON(), nullable=True),
        sa.Column('default_faqs_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_business_types_key'), 'business_types', ['key'], unique=True)

    # 3. businesses
    op.create_table(
        'businesses',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('slug', sa.String(length=255), nullable=False),
        sa.Column('business_type_id', sa.String(length=36), sa.ForeignKey('business_types.id'), nullable=True),
        sa.Column('status', sa.String(length=32), nullable=True, default='active'),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('address', sa.Text(), nullable=True),
        sa.Column('phone', sa.String(length=32), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('website', sa.String(length=512), nullable=True),
        sa.Column('opening_hours_json', sa.JSON(), nullable=True),
        sa.Column('pricing_info', sa.Text(), nullable=True),
        sa.Column('policies', sa.Text(), nullable=True),
        sa.Column('contact_instructions', sa.Text(), nullable=True),
        sa.Column('custom_fields_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_businesses_slug'), 'businesses', ['slug'], unique=True)

    # 4. business_users
    op.create_table(
        'business_users',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('user_id', sa.String(length=36), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('role', sa.String(length=32), nullable=True, default='owner'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.UniqueConstraint('user_id', 'business_id', name='uq_user_business')
    )

    # 5. whatsapp_accounts
    op.create_table(
        'whatsapp_accounts',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('phone_number_id', sa.String(length=64), nullable=False),
        sa.Column('display_phone_number', sa.String(length=32), nullable=True),
        sa.Column('waba_id', sa.String(length=64), nullable=True),
        sa.Column('access_token', sa.Text(), nullable=True),
        sa.Column('webhook_verify_token', sa.String(length=128), nullable=True),
        sa.Column('provider', sa.String(length=32), nullable=True, default='mock'),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_whatsapp_accounts_phone_number_id'), 'whatsapp_accounts', ['phone_number_id'], unique=False)

    # 6. customers
    op.create_table(
        'customers',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('wa_id', sa.String(length=64), nullable=False),
        sa.Column('phone_number', sa.String(length=32), nullable=True),
        sa.Column('name', sa.String(length=255), nullable=True),
        sa.Column('language_preference', sa.String(length=16), nullable=True, default='en'),
        sa.Column('lead_status', sa.String(length=32), nullable=True, default='general_enquiry'),
        sa.Column('lead_score', sa.Integer(), nullable=True, default=0),
        sa.Column('interests_json', sa.JSON(), nullable=True),
        sa.Column('custom_data_json', sa.JSON(), nullable=True),
        sa.Column('first_seen_at', sa.DateTime(), nullable=True),
        sa.Column('last_seen_at', sa.DateTime(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.UniqueConstraint('business_id', 'wa_id', name='uq_business_customer_wa_id')
    )
    op.create_index(op.f('ix_customers_business_id'), 'customers', ['business_id'], unique=False)
    op.create_index(op.f('ix_customers_wa_id'), 'customers', ['wa_id'], unique=False)
    op.create_index('idx_customer_business_wa', 'customers', ['business_id', 'wa_id'], unique=False)

    # 7. conversations
    op.create_table(
        'conversations',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('customer_id', sa.String(length=36), sa.ForeignKey('customers.id'), nullable=False),
        sa.Column('whatsapp_account_id', sa.String(length=36), sa.ForeignKey('whatsapp_accounts.id'), nullable=True),
        sa.Column('state', sa.String(length=32), nullable=False, default='AI_ACTIVE'),
        sa.Column('intent', sa.String(length=64), nullable=True, default='general_enquiry'),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('handoff_reason', sa.Text(), nullable=True),
        sa.Column('last_message_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_conversations_business_id'), 'conversations', ['business_id'], unique=False)
    op.create_index(op.f('ix_conversations_customer_id'), 'conversations', ['customer_id'], unique=False)
    op.create_index(op.f('ix_conversations_state'), 'conversations', ['state'], unique=False)
    op.create_index('idx_conversation_business_state', 'conversations', ['business_id', 'state'], unique=False)

    # 8. messages
    op.create_table(
        'messages',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('conversation_id', sa.String(length=36), sa.ForeignKey('conversations.id'), nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('customer_id', sa.String(length=36), sa.ForeignKey('customers.id'), nullable=False),
        sa.Column('sender_type', sa.String(length=16), nullable=False),
        sa.Column('message_type', sa.String(length=32), nullable=True, default='text'),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('wa_message_id', sa.String(length=128), nullable=True),
        sa.Column('delivery_status', sa.String(length=32), nullable=True, default='sent'),
        sa.Column('raw_payload_json', sa.JSON(), nullable=True),
        sa.Column('ai_latency_ms', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_messages_business_id'), 'messages', ['business_id'], unique=False)
    op.create_index(op.f('ix_messages_conversation_id'), 'messages', ['conversation_id'], unique=False)
    op.create_index(op.f('ix_messages_created_at'), 'messages', ['created_at'], unique=False)
    op.create_index(op.f('ix_messages_wa_message_id'), 'messages', ['wa_message_id'], unique=False)
    op.create_index('idx_message_business_created', 'messages', ['business_id', 'created_at'], unique=False)

    # 9. knowledge_sources
    op.create_table(
        'knowledge_sources',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('source_type', sa.String(length=32), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('source_url_or_path', sa.String(length=512), nullable=True),
        sa.Column('approval_status', sa.String(length=32), nullable=True, default='approved'),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('priority', sa.Integer(), nullable=True, default=1),
        sa.Column('metadata_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_knowledge_sources_business_id'), 'knowledge_sources', ['business_id'], unique=False)

    # 10. knowledge_chunks
    op.create_table(
        'knowledge_chunks',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('knowledge_source_id', sa.String(length=36), sa.ForeignKey('knowledge_sources.id'), nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=True),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('chunk_index', sa.Integer(), nullable=True, default=0),
        sa.Column('embedding_json', sa.JSON(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_knowledge_chunks_business_id'), 'knowledge_chunks', ['business_id'], unique=False)
    op.create_index(op.f('ix_knowledge_chunks_knowledge_source_id'), 'knowledge_chunks', ['knowledge_source_id'], unique=False)

    # 11. faqs
    op.create_table(
        'faqs',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('question', sa.Text(), nullable=False),
        sa.Column('answer', sa.Text(), nullable=False),
        sa.Column('category', sa.String(length=64), nullable=True, default='General'),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('approval_status', sa.String(length=32), nullable=True, default='approved'),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_faqs_business_id'), 'faqs', ['business_id'], unique=False)

    # 12. services_products
    op.create_table(
        'services_products',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('category', sa.String(length=64), nullable=True),
        sa.Column('price', sa.Float(), nullable=True),
        sa.Column('price_formatted', sa.String(length=64), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('terms', sa.Text(), nullable=True),
        sa.Column('is_available', sa.Boolean(), nullable=True, default=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_services_products_business_id'), 'services_products', ['business_id'], unique=False)

    # 13. business_rules
    op.create_table(
        'business_rules',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('tone', sa.String(length=64), nullable=True, default='Professional'),
        sa.Column('languages_supported_json', sa.JSON(), nullable=True),
        sa.Column('discount_enabled', sa.Boolean(), nullable=True, default=True),
        sa.Column('max_discount_pct', sa.Float(), nullable=True, default=10.0),
        sa.Column('discount_rules_json', sa.JSON(), nullable=True),
        sa.Column('escalation_rules_json', sa.JSON(), nullable=True),
        sa.Column('never_rules_json', sa.JSON(), nullable=True),
        sa.Column('always_rules_json', sa.JSON(), nullable=True),
        sa.Column('raw_instructions', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_business_rules_business_id'), 'business_rules', ['business_id'], unique=True)

    # 14. leads
    op.create_table(
        'leads',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('customer_id', sa.String(length=36), sa.ForeignKey('customers.id'), nullable=False),
        sa.Column('conversation_id', sa.String(length=36), sa.ForeignKey('conversations.id'), nullable=True),
        sa.Column('status', sa.String(length=32), nullable=False, default='potential_lead'),
        sa.Column('score', sa.Integer(), nullable=True, default=0),
        sa.Column('estimated_budget', sa.String(length=64), nullable=True),
        sa.Column('preferred_location', sa.String(length=255), nullable=True),
        sa.Column('requirement_summary', sa.Text(), nullable=True),
        sa.Column('timeline', sa.String(length=64), nullable=True),
        sa.Column('collected_fields_json', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_leads_business_id'), 'leads', ['business_id'], unique=False)
    op.create_index(op.f('ix_leads_customer_id'), 'leads', ['customer_id'], unique=False)
    op.create_index(op.f('ix_leads_score'), 'leads', ['score'], unique=False)
    op.create_index(op.f('ix_leads_status'), 'leads', ['status'], unique=False)

    # 15. lead_qualification_fields
    op.create_table(
        'lead_qualification_fields',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('field_key', sa.String(length=64), nullable=False),
        sa.Column('question_prompt', sa.Text(), nullable=False),
        sa.Column('field_type', sa.String(length=32), nullable=True, default='text'),
        sa.Column('is_required', sa.Boolean(), nullable=True, default=False),
        sa.Column('priority', sa.Integer(), nullable=True, default=1),
        sa.Column('options_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_lead_qualification_fields_business_id'), 'lead_qualification_fields', ['business_id'], unique=False)

    # 16. enquiries
    op.create_table(
        'enquiries',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('customer_id', sa.String(length=36), sa.ForeignKey('customers.id'), nullable=False),
        sa.Column('conversation_id', sa.String(length=36), sa.ForeignKey('conversations.id'), nullable=True),
        sa.Column('requested_date', sa.String(length=32), nullable=True),
        sa.Column('requested_time', sa.String(length=32), nullable=True),
        sa.Column('purpose', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=32), nullable=False, default='PENDING'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('admin_response', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_enquiries_business_id'), 'enquiries', ['business_id'], unique=False)
    op.create_index(op.f('ix_enquiries_customer_id'), 'enquiries', ['customer_id'], unique=False)
    op.create_index(op.f('ix_enquiries_status'), 'enquiries', ['status'], unique=False)

    # 17. knowledge_gaps
    op.create_table(
        'knowledge_gaps',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('frequency', sa.Integer(), nullable=True, default=1),
        sa.Column('last_asked_at', sa.DateTime(), nullable=True),
        sa.Column('status', sa.String(length=32), nullable=True, default='open'),
        sa.Column('resolved_faq_id', sa.String(length=36), sa.ForeignKey('faqs.id'), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_knowledge_gaps_business_id'), 'knowledge_gaps', ['business_id'], unique=False)

    # 18. feedback
    op.create_table(
        'feedback',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('conversation_id', sa.String(length=36), sa.ForeignKey('conversations.id'), nullable=False),
        sa.Column('message_id', sa.String(length=36), sa.ForeignKey('messages.id'), nullable=True),
        sa.Column('rating', sa.Integer(), nullable=False),
        sa.Column('reason', sa.String(length=64), nullable=True),
        sa.Column('comment', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_feedback_business_id'), 'feedback', ['business_id'], unique=False)

    # 19. analytics_events
    op.create_table(
        'analytics_events',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=False),
        sa.Column('event_type', sa.String(length=64), nullable=False),
        sa.Column('payload_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_analytics_events_business_id'), 'analytics_events', ['business_id'], unique=False)
    op.create_index(op.f('ix_analytics_events_created_at'), 'analytics_events', ['created_at'], unique=False)
    op.create_index(op.f('ix_analytics_events_event_type'), 'analytics_events', ['event_type'], unique=False)

    # 20. audit_logs
    op.create_table(
        'audit_logs',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('business_id', sa.String(length=36), sa.ForeignKey('businesses.id'), nullable=True),
        sa.Column('user_id', sa.String(length=36), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('action', sa.String(length=64), nullable=False),
        sa.Column('target_type', sa.String(length=64), nullable=True),
        sa.Column('target_id', sa.String(length=64), nullable=True),
        sa.Column('details_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True)
    )
    op.create_index(op.f('ix_audit_logs_business_id'), 'audit_logs', ['business_id'], unique=False)
    op.create_index(op.f('ix_audit_logs_user_id'), 'audit_logs', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_table('audit_logs')
    op.drop_table('analytics_events')
    op.drop_table('feedback')
    op.drop_table('knowledge_gaps')
    op.drop_table('enquiries')
    op.drop_table('lead_qualification_fields')
    op.drop_table('leads')
    op.drop_table('business_rules')
    op.drop_table('services_products')
    op.drop_table('faqs')
    op.drop_table('knowledge_chunks')
    op.drop_table('knowledge_sources')
    op.drop_table('messages')
    op.drop_table('conversations')
    op.drop_table('customers')
    op.drop_table('whatsapp_accounts')
    op.drop_table('business_users')
    op.drop_table('businesses')
    op.drop_table('business_types')
    op.drop_table('users')
