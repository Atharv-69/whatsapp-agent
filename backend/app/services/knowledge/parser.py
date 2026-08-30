import io
import re
import csv
import httpx
from bs4 import BeautifulSoup
from typing import Dict, Any, List, Optional
from app.core.logging import logger

class DocumentParser:
    @staticmethod
    def parse_text(content: str) -> str:
        """Clean and normalize plain text or markdown."""
        cleaned = re.sub(r'\r\n', '\n', content)
        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
        return cleaned.strip()

    @staticmethod
    def parse_pdf(file_bytes: bytes) -> str:
        """Extract text from PDF using pypdf."""
        import pypdf
        text_parts = []
        try:
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(f"--- Page {i+1} ---\n{page_text.strip()}")
            return "\n\n".join(text_parts)
        except Exception as e:
            logger.error(f"Error parsing PDF: {str(e)}")
            raise ValueError(f"Failed to parse PDF document: {str(e)}")

    @staticmethod
    def parse_docx(file_bytes: bytes) -> str:
        """Extract text from DOCX using python-docx."""
        import docx
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            
            # Also extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        paragraphs.append(row_text)
                        
            return "\n\n".join(paragraphs)
        except Exception as e:
            logger.error(f"Error parsing DOCX: {str(e)}")
            raise ValueError(f"Failed to parse DOCX document: {str(e)}")

    @staticmethod
    def parse_csv(file_bytes: bytes) -> str:
        """Extract structured CSV data into clear textual representation."""
        try:
            decoded = file_bytes.decode("utf-8", errors="replace")
            reader = csv.reader(io.StringIO(decoded))
            rows = list(reader)
            if not rows:
                return ""
            header = rows[0]
            entries = []
            for row in rows[1:]:
                item_str = ", ".join(f"{header[i]}: {row[i]}" for i in range(min(len(header), len(row))))
                entries.append(item_str)
            return "\n".join(entries)
        except Exception as e:
            logger.error(f"Error parsing CSV: {str(e)}")
            raise ValueError(f"Failed to parse CSV document: {str(e)}")

    @staticmethod
    async def scrape_website(url: str, max_pages: int = 1) -> Dict[str, Any]:
        """
        Extract clean text content from a website URL.
        Strips navigation, footers, scripts, styles, ads.
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        if not url.startswith("http://") and not url.startswith("https://"):
            url = f"https://{url}"

        try:
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                resp = await client.get(url, headers=headers)
                resp.raise_for_status()
                html = resp.text

            soup = BeautifulSoup(html, "html.parser")
            
            # Extract page title
            title = soup.title.string.strip() if soup.title and soup.title.string else url

            # Remove unwanted tags
            for tag in soup(["script", "style", "nav", "footer", "aside", "noscript", "svg", "header", "form"]):
                tag.decompose()

            # Extract main text
            text = soup.get_text(separator="\n")
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            cleaned_body = "\n".join(lines)
            
            # Compress extra whitespace
            cleaned_body = re.sub(r'\n{3,}', '\n\n', cleaned_body)

            return {
                "url": url,
                "title": title,
                "content": cleaned_body,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Failed to scrape URL {url}: {str(e)}")
            return {
                "url": url,
                "title": url,
                "content": "",
                "status": "error",
                "error": str(e)
            }
