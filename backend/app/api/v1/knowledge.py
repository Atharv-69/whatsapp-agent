from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, KnowledgeSource, KnowledgeChunk, FAQ, ServiceProduct
from app.schemas.schemas import (
    KnowledgeSourceCreate, KnowledgeSourceResponse, KnowledgeSourceApproval,
    WebsiteScrapeRequest, FAQCreate, FAQUpdate, FAQResponse,
    ServiceProductCreate, ServiceProductResponse
)
from app.services.knowledge.parser import DocumentParser
from app.services.knowledge.approval import KnowledgeApprovalService

router = APIRouter(prefix="/knowledge", tags=["Knowledge Base"])

# --- SOURCES ---

@router.get("/sources", response_model=List[KnowledgeSourceResponse])
def list_knowledge_sources(
    approval_status: Optional[str] = Query(None),
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    query = db.query(KnowledgeSource).filter(KnowledgeSource.business_id == business.id)
    if approval_status:
        query = query.filter(KnowledgeSource.approval_status == approval_status)
    
    sources = query.order_by(KnowledgeSource.created_at.desc()).all()
    results = []
    for s in sources:
        count = db.query(KnowledgeChunk).filter(KnowledgeChunk.knowledge_source_id == s.id).count()
        s_dict = {
            "id": s.id,
            "business_id": s.business_id,
            "source_type": s.source_type,
            "title": s.title,
            "source_url_or_path": s.source_url_or_path,
            "approval_status": s.approval_status,
            "is_active": s.is_active,
            "priority": s.priority,
            "metadata_json": s.metadata_json,
            "created_at": s.created_at,
            "updated_at": s.updated_at,
            "chunk_count": count
        }
        results.append(s_dict)
    return results

@router.post("/sources", response_model=KnowledgeSourceResponse)
def create_manual_knowledge_source(
    req: KnowledgeSourceCreate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    if not req.content:
        raise HTTPException(status_code=400, detail="Content cannot be empty")

    source = KnowledgeApprovalService.ingest_and_chunk_source(
        db=db,
        business_id=business.id,
        source_type=req.source_type,
        title=req.title,
        content=req.content,
        source_url_or_path=req.source_url_or_path,
        approval_status="approved",
        priority=req.priority
    )
    return source

@router.post("/sources/scrape", response_model=KnowledgeSourceResponse)
async def scrape_website_source(
    req: WebsiteScrapeRequest,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    """
    Scrape website content. Scraped knowledge enters 'pending_review' state
    requiring explicit owner approval before becoming authoritative.
    """
    scraped = await DocumentParser.scrape_website(req.url, max_pages=req.max_pages)
    if scraped.get("status") == "error":
        raise HTTPException(status_code=400, detail=f"Failed to crawl URL: {scraped.get('error')}")

    content = scraped.get("content", "")
    if not content:
        raise HTTPException(status_code=400, detail="No readable text content found at URL")

    title = req.title or scraped.get("title") or req.url
    source = KnowledgeApprovalService.ingest_and_chunk_source(
        db=db,
        business_id=business.id,
        source_type="website",
        title=title,
        content=content,
        source_url_or_path=req.url,
        approval_status="pending_review",  # Staged for approval
        priority=1,
        metadata={"scraped_url": req.url, "page_title": scraped.get("title")}
    )
    return source

@router.post("/sources/upload", response_model=KnowledgeSourceResponse)
async def upload_document_source(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    file_bytes = await file.read()
    filename = file.filename or "uploaded_doc"
    ext = filename.split(".")[-1].lower()
    
    extracted_text = ""
    try:
        if ext == "pdf":
            extracted_text = DocumentParser.parse_pdf(file_bytes)
        elif ext in ("docx", "doc"):
            extracted_text = DocumentParser.parse_docx(file_bytes)
        elif ext in ("csv", "tsv"):
            extracted_text = DocumentParser.parse_csv(file_bytes)
        elif ext in ("txt", "md", "json"):
            extracted_text = file_bytes.decode("utf-8", errors="replace")
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file format .{ext}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error parsing file: {str(e)}")

    if not extracted_text.strip():
        raise HTTPException(status_code=400, detail="Uploaded file contained no extractable text")

    doc_title = title or filename
    source = KnowledgeApprovalService.ingest_and_chunk_source(
        db=db,
        business_id=business.id,
        source_type="document",
        title=doc_title,
        content=extracted_text,
        source_url_or_path=filename,
        approval_status="pending_review",  # Requires review
        priority=1,
        metadata={"filename": filename, "file_size": len(file_bytes), "file_type": ext}
    )
    return source

@router.post("/sources/{source_id}/approve", response_model=KnowledgeSourceResponse)
def approve_knowledge_source(
    source_id: str,
    req: KnowledgeSourceApproval,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    source = KnowledgeApprovalService.update_approval_status(
        db=db,
        business_id=business.id,
        source_id=source_id,
        approval_status=req.approval_status,
        is_active=req.is_active if req.is_active is not None else True
    )
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source

@router.delete("/sources/{source_id}")
def delete_knowledge_source(
    source_id: str,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner"])),
    db: Session = Depends(get_db)
):
    source = db.query(KnowledgeSource).filter(
        KnowledgeSource.id == source_id,
        KnowledgeSource.business_id == business.id
    ).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    db.delete(source)
    db.commit()
    return {"status": "success", "message": "Knowledge source deleted"}

# --- FAQS ---

@router.get("/faqs", response_model=List[FAQResponse])
def list_faqs(
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    faqs = db.query(FAQ).filter(FAQ.business_id == business.id).order_by(FAQ.created_at.desc()).all()
    return faqs

@router.post("/faqs", response_model=FAQResponse)
def create_faq(
    req: FAQCreate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    faq = FAQ(
        business_id=business.id,
        question=req.question,
        answer=req.answer,
        category=req.category or "General",
        approval_status="approved",
        is_active=True
    )
    db.add(faq)
    db.commit()
    db.refresh(faq)

    # Ingest as chunk into vector store
    KnowledgeApprovalService.ingest_and_chunk_source(
        db=db,
        business_id=business.id,
        source_type="faq",
        title=f"FAQ: {req.question[:60]}",
        content=f"Q: {req.question}\nA: {req.answer}",
        approval_status="approved"
    )

    return faq

@router.put("/faqs/{faq_id}", response_model=FAQResponse)
def update_faq(
    faq_id: str,
    req: FAQUpdate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    faq = db.query(FAQ).filter(FAQ.id == faq_id, FAQ.business_id == business.id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")

    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(faq, field, value)
    db.commit()
    db.refresh(faq)
    return faq

@router.delete("/faqs/{faq_id}")
def delete_faq(
    faq_id: str,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    faq = db.query(FAQ).filter(FAQ.id == faq_id, FAQ.business_id == business.id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")
    db.delete(faq)
    db.commit()
    return {"status": "success", "message": "FAQ deleted"}

# --- PRODUCTS & SERVICES ---

@router.get("/services", response_model=List[ServiceProductResponse])
def list_services(
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    services = db.query(ServiceProduct).filter(ServiceProduct.business_id == business.id).all()
    return services

@router.post("/services", response_model=ServiceProductResponse)
def create_service(
    req: ServiceProductCreate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    service = ServiceProduct(
        business_id=business.id,
        name=req.name,
        category=req.category,
        price=req.price,
        price_formatted=req.price_formatted,
        description=req.description,
        terms=req.terms,
        is_available=True
    )
    db.add(service)
    db.commit()
    db.refresh(service)

    # Ingest into vector store
    desc_str = f"Service/Product: {req.name}\nPrice: {req.price_formatted or req.price or 'Contact for price'}\nDescription: {req.description or ''}\nTerms: {req.terms or ''}"
    KnowledgeApprovalService.ingest_and_chunk_source(
        db=db,
        business_id=business.id,
        source_type="service_catalog",
        title=f"Service: {req.name}",
        content=desc_str,
        approval_status="approved"
    )

    return service

@router.delete("/services/{service_id}")
def delete_service(
    service_id: str,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner"])),
    db: Session = Depends(get_db)
):
    service = db.query(ServiceProduct).filter(ServiceProduct.id == service_id, ServiceProduct.business_id == business.id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    db.delete(service)
    db.commit()
    return {"status": "success", "message": "Service deleted"}
