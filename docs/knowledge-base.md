# Knowledge Base & Approval Queue Architecture

## 1. Multi-Source Ingestion
The system ingests business truth from 5 distinct sources:
1. **Manual Business Details**: Opening hours, address, contact instructions, pricing models.
2. **Approved FAQs**: Direct Q&A pairs.
3. **Website Crawler**: BeautifulSoup parser stripping nav, footer, script tags to extract core textual content.
4. **Document Ingestion**:
   - PDF: `pypdf` extraction.
   - Word DOCX: `python-docx` extraction.
   - Text & Markdown: Direct UTF-8 ingestion.
   - CSV / JSON: Structured row parsing.
5. **Product & Service Catalog**: In-stock catalog with prices, categories, and terms.

## 2. Staging & Approval Queue
To prevent inaccurate or confidential data from reaching customers:
- Any crawled website or uploaded document enters `pending_review` status.
- Chunks are pre-computed but marked unapproved.
- Business owner reviews chunks in the dashboard and clicks **Approve & Activate**.
- Only `approved` sources are retrieved by the RAG engine.
