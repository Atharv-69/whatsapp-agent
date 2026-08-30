import re
from typing import List, Dict, Any

class DocumentChunker:
    @staticmethod
    def chunk_text(
        text: str,
        chunk_size_words: int = 250,
        overlap_words: int = 40,
        title_prefix: str = ""
    ) -> List[Dict[str, Any]]:
        """
        Split text into overlapping semantic chunks.
        Respects paragraph boundaries where possible.
        """
        if not text or not text.strip():
            return []

        # Split text into paragraphs
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks: List[Dict[str, Any]] = []
        
        current_chunk_words: List[str] = []
        chunk_index = 0

        for para in paragraphs:
            para_words = para.split()
            
            # If paragraph itself is larger than chunk_size, split by word count
            if len(para_words) > chunk_size_words:
                i = 0
                while i < len(para_words):
                    sub_words = para_words[i:i + chunk_size_words]
                    chunk_text = " ".join(sub_words)
                    chunks.append({
                        "chunk_index": chunk_index,
                        "title": f"{title_prefix} Part {chunk_index + 1}" if title_prefix else f"Section {chunk_index + 1}",
                        "content": chunk_text,
                        "word_count": len(sub_words)
                    })
                    chunk_index += 1
                    i += max(1, chunk_size_words - overlap_words)
                continue

            # If adding this paragraph exceeds chunk size, finalize current chunk
            if len(current_chunk_words) + len(para_words) > chunk_size_words:
                if current_chunk_words:
                    chunk_text = " ".join(current_chunk_words)
                    chunks.append({
                        "chunk_index": chunk_index,
                        "title": f"{title_prefix} Part {chunk_index + 1}" if title_prefix else f"Section {chunk_index + 1}",
                        "content": chunk_text,
                        "word_count": len(current_chunk_words)
                    })
                    chunk_index += 1
                    # Keep overlap from previous words
                    current_chunk_words = current_chunk_words[-overlap_words:] if len(current_chunk_words) > overlap_words else []
                    
            current_chunk_words.extend(para_words)

        # Finalize remaining words
        if current_chunk_words:
            chunk_text = " ".join(current_chunk_words)
            chunks.append({
                "chunk_index": chunk_index,
                "title": f"{title_prefix} Part {chunk_index + 1}" if title_prefix else f"Section {chunk_index + 1}",
                "content": chunk_text,
                "word_count": len(current_chunk_words)
            })

        return chunks
