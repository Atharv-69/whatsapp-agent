# AI Engine, RAG & Prompt Architecture

## 1. Zero-Hallucination Grounded Architecture
The AI engine implements a strict 12-step deterministic pipeline:
1. **Deduplication Check**: Ensures no duplicate processing of `wamid`.
2. **Customer CRM Resolution**: Retrieves or creates customer record with language preference.
3. **Human Control State Check**: If conversation is `HUMAN_ACTIVE` or `AI_PAUSED`, AI generation is suppressed immediately.
4. **Text Normalization & Language Detection**: Detects English, Hindi (Devanagari), or Hinglish (Romanized Hindi).
5. **Commercial Intent Classification**: Flags pricing, timing, human handoff, complaints, and appointment requests.
6. **Human Escalation Check**: Detects explicit human requests or urgent complaints and triggers takeover.
7. **Grounded RAG Retrieval**: Fetches top matching approved chunks using hybrid CRC32 vector embedding + keyword boosting.
8. **Knowledge Gap Recording**: If zero chunks match a customer question, logs a `KnowledgeGap` and admits unknown without hallucinating.
9. **Lead Qualification & Scoring**: Dynamically evaluates commercial intent and scores lead between 0-100.
10. **Prompt Construction**: Injects approved facts, business rules, discount ceilings, and dynamic qualification questions into system prompt.
11. **LLM Execution**: Calls Gemini 1.5 Flash, OpenAI GPT-4o, or local Mock provider.
12. **Audit Logging & Message Persistence**: Records AI latency, delivery status, and conversation summary.

## 2. Multi-Language Support
- **English**: Clear, polite, business tone.
- **Hindi (हिन्दी)**: Native Devanagari script responses.
- **Hinglish**: Natural conversational Romanized Hindi ("Humare monthly plans ₹1,500 se start hote hain...").
