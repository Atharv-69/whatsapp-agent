export interface User {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  is_superuser: boolean;
  created_at: string;
}

export interface Business {
  id: string;
  name: string;
  slug: string;
  business_type_id: string | null;
  status: string;
  description: string | null;
  address: string | null;
  phone: string | null;
  email: string | null;
  website: string | null;
  opening_hours_json: Record<string, any> | null;
  pricing_info: string | null;
  policies: string | null;
  contact_instructions: string | null;
  custom_fields_json: Record<string, any> | null;
}

export interface Customer {
  id: string;
  business_id: string;
  wa_id: string;
  phone_number: string | null;
  name: string | null;
  language_preference: string;
  lead_status: string;
  lead_score: number;
  interests_json: string[];
  custom_data_json: Record<string, any>;
  first_seen_at: string;
  last_seen_at: string;
  notes: string | null;
}

export interface Message {
  id: string;
  conversation_id: string;
  business_id: string;
  customer_id: string;
  sender_type: "customer" | "ai" | "human_agent" | "system";
  message_type: string;
  content: string;
  wa_message_id: string | null;
  delivery_status: string;
  ai_latency_ms: number | null;
  created_at: string;
}

export interface Conversation {
  id: string;
  business_id: string;
  customer_id: string;
  customer?: Customer;
  whatsapp_account_id: string | null;
  state: "AI_ACTIVE" | "AI_ESCALATING" | "HUMAN_ACTIVE" | "AI_PAUSED" | "RESUME_AI";
  intent: string | null;
  summary: string | null;
  handoff_reason: string | null;
  last_message_at: string;
  created_at: string;
  updated_at: string;
  last_message?: Message;
  messages?: Message[];
}

export interface Lead {
  id: string;
  business_id: string;
  customer_id: string;
  customer?: Customer;
  conversation_id: string | null;
  status: string;
  score: number;
  estimated_budget: string | null;
  preferred_location: string | null;
  requirement_summary: string | null;
  timeline: string | null;
  collected_fields_json: Record<string, any>;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface Enquiry {
  id: string;
  business_id: string;
  customer_id: string;
  customer?: Customer;
  conversation_id: string | null;
  requested_date: string | null;
  requested_time: string | null;
  purpose: string | null;
  status: "PENDING" | "CONFIRMED" | "REJECTED" | "RESCHEDULED";
  notes: string | null;
  admin_response: string | null;
  created_at: string;
  updated_at: string;
}

export interface KnowledgeSource {
  id: string;
  business_id: string;
  source_type: string;
  title: string;
  source_url_or_path: string | null;
  approval_status: "pending_review" | "approved" | "rejected";
  is_active: boolean;
  priority: number;
  metadata_json: Record<string, any> | null;
  created_at: string;
  updated_at: string;
  chunk_count?: number;
}

export interface FAQ {
  id: string;
  business_id: string;
  question: string;
  answer: string;
  category: string;
  is_active: boolean;
  approval_status: string;
  created_at: string;
}

export interface ServiceProduct {
  id: string;
  business_id: string;
  name: string;
  category: string | null;
  price: number | null;
  price_formatted: string | null;
  description: string | null;
  terms: string | null;
  is_available: boolean;
  created_at: string;
}

export interface BusinessRule {
  id: string;
  business_id: string;
  tone: string;
  languages_supported_json: string[];
  discount_enabled: boolean;
  max_discount_pct: number;
  discount_rules_json: Record<string, any>;
  escalation_rules_json: any[];
  never_rules_json: string[];
  always_rules_json: string[];
  raw_instructions: string | null;
}

export interface KnowledgeGap {
  id: string;
  business_id: string;
  question_text: string;
  frequency: number;
  last_asked_at: string;
  status: "open" | "resolved" | "ignored";
  resolved_faq_id: string | null;
  created_at: string;
}

export interface AnalyticsSummary {
  total_conversations: number;
  ai_responses_count: number;
  ai_resolution_rate_pct: number;
  human_handoffs_count: number;
  total_leads_count: number;
  qualified_leads_count: number;
  high_intent_leads_count: number;
  conversions_count: number;
  open_enquiries_count: number;
  knowledge_gaps_count: number;
  average_response_latency_ms: number;
  language_distribution: Record<string, number>;
  intent_distribution: Record<string, number>;
  daily_conversations: { date: string; conversations: number }[];
}

export interface WhatsAppAccount {
  id: string;
  business_id: string;
  phone_number_id: string;
  display_phone_number: string | null;
  waba_id: string | null;
  provider: string;
  is_active: boolean;
}
