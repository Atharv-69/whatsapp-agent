from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, KnowledgeGap, FAQ
from app.schemas.schemas import KnowledgeGapResponse, KnowledgeGapResolve, FAQResponse
from app.services.knowledge.approval import KnowledgeApprovalService

router = APIRouter(prefix="/knowledge-gaps", tags=["Knowledge Gaps"])

@router.get("", response_model=List[KnowledgeGapResponse])
def list_knowledge_gaps(
    status: str = Query("open"),
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    gaps = db.query(KnowledgeGap).filter(
        KnowledgeGap.business_id == business.id,
        KnowledgeGap.status == status
    ).order_by(KnowledgeGap.frequency.desc(), KnowledgeGap.last_asked_at.desc()).all()
    return gaps

@router.post("/{gap_id}/resolve", response_model=FAQResponse)
def resolve_knowledge_gap(
    gap_id: str,
    req: KnowledgeGapResolve,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    gap = db.query(KnowledgeGap).filter(
        KnowledgeGap.id == gap_id,
        KnowledgeGap.business_id == business.id
    ).first()

    if not gap:
        raise HTTPException(status_code=404, detail="Knowledge gap not found")

    # Create FAQ
    faq = FAQ(
        business_id=business.id,
        question=gap.question_text,
        answer=req.answer,
        category=req.category or "General",
        approval_status="approved",
        is_active=True
    )
    db.add(faq)
    db.flush()

    # Ingest into vector store
    KnowledgeApprovalService.ingest_and_chunk_source(
        db=db,
        business_id=business.id,
        source_type="faq",
        title=f"FAQ: {gap.question_text[:60]}",
        content=f"Q: {gap.question_text}\nA: {req.answer}",
        approval_status="approved"
    )

    # Mark gap resolved
    gap.status = "resolved"
    gap.resolved_faq_id = faq.id
    db.commit()
    db.refresh(faq)

    return faq

@router.post("/{gap_id}/ignore")
def ignore_knowledge_gap(
    gap_id: str,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    gap = db.query(KnowledgeGap).filter(
        KnowledgeGap.id == gap_id,
        KnowledgeGap.business_id == business.id
    ).first()

    if not gap:
        raise HTTPException(status_code=404, detail="Knowledge gap not found")

    gap.status = "ignored"
    db.commit()
    return {"status": "success", "message": "Knowledge gap ignored"}
