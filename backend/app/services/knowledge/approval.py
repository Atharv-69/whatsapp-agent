from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.models import KnowledgeSource, KnowledgeChunk, Business
from app.services.knowledge.chunker import DocumentChunker
from app.services.knowledge.vector_store import VectorEmbedder

class KnowledgeApprovalService:
    @staticmethod
    def ingest_and_chunk_source(
        db: Session,
        business_id: str,
        source_type: str,
        title: str,
        content: str,
        source_url_or_path: Optional[str] = None,
        approval_status: str = "approved",
        priority: int = 1,
        metadata: Optional[Dict[str, Any]] = None
    ) -> KnowledgeSource:
        """
        Create a knowledge source and generate indexed chunks.
        """
        source = KnowledgeSource(
            business_id=business_id,
            source_type=source_type,
            title=title,
            source_url_or_path=source_url_or_path,
            approval_status=approval_status,
            is_active=True,
            priority=priority,
            metadata_json=metadata or {}
        )
        db.add(source)
        db.flush()

        chunks_data = DocumentChunker.chunk_text(
            text=content,
            chunk_size_words=250,
            overlap_words=35,
            title_prefix=title
        )

        for item in chunks_data:
            embedding = VectorEmbedder.generate_embedding(f"{item['title']} {item['content']}")
            chunk = KnowledgeChunk(
                knowledge_source_id=source.id,
                business_id=business_id,
                title=item["title"],
                content=item["content"],
                chunk_index=item["chunk_index"],
                embedding_json=embedding,
                is_active=True
            )
            db.add(chunk)

        db.commit()
        db.refresh(source)
        return source

    @staticmethod
    def update_approval_status(
        db: Session,
        business_id: str,
        source_id: str,
        approval_status: str,
        is_active: bool = True
    ) -> Optional[KnowledgeSource]:
        """
        Update approval status (e.g. approve scraped website content)
        """
        source = db.query(KnowledgeSource).filter(
            KnowledgeSource.id == source_id,
            KnowledgeSource.business_id == business_id
        ).first()

        if not source:
            return None

        source.approval_status = approval_status
        source.is_active = is_active
        db.commit()
        db.refresh(source)
        return source
