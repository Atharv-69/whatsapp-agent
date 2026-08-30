# High-Level Architecture & Technical Specifications

## 1. Tech Stack
- **Backend Framework**: Python 3.12, FastAPI, Pydantic v2, Uvicorn, AnyIO.
- **Database & ORM**: SQLAlchemy 2.0 (SQLite for development, PostgreSQL ready for cloud).
- **Security & RBAC**: JWT Bearer Tokens (python-jose), direct bcrypt password hashing with salt, role-based endpoint gating (`owner`, `admin`).
- **WhatsApp Provider**: Meta WhatsApp Cloud API v20.0 (HMAC SHA-256 webhook validation) and Local In-Memory Mock Provider.
- **AI & RAG Engine**: Hybrid dense 128-dimensional CRC32 deterministic vector embedding + keyword match ranking, Google Gemini 1.5 Flash, OpenAI GPT-4o, Local Mock AI Provider.
- **Frontend Dashboard**: Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS, Lucide Icons, Axios.
- **Document Parsing**: `pypdf` for PDFs, `python-docx` for Word documents, `beautifulsoup4` for semantic HTML web scraping.

## 2. Multi-Tenant Schema
```
+---------------+     +---------------+     +-----------------------+
|     User      |1---N| BusinessUser  |N---1|       Business        |
+---------------+     +---------------+     +-----------------------+
                                                        |1
                                                        |
              +-------------------+---------------------+-------------------+
              |N                  |N                    |N                  |N
      +---------------+   +---------------+     +---------------+   +---------------+
      |  WhatsAppAcc  |   |   Customer    |     |KnowledgeSource|   | BusinessRule  |
      +---------------+   +---------------+     +---------------+   +---------------+
                                  |1                    |1
                                  |                     |
                          +-------+-------+             |N
                          |N              |N    +---------------+
                  +---------------+ +-----------+ KnowledgeChunk|
                  | Conversation  | |   Lead    | +---------------+
                  +---------------+ +-----------+
                          |1
                          |N
                  +---------------+
                  |    Message    |
                  +---------------+
```

## 3. Human Handoff State Machine
```
   [ AI_ACTIVE ]  <--------------------------+
         |                                   |
         | (Human request / complaint)       | (Resume AI Employee)
         v                                   |
   [ HUMAN_ACTIVE ] -------------------------+
   (AI strictly paused, human replies freely)
```
