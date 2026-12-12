from pathlib import Path

from docx import Document
from pypdf import PdfReader

from app.rag.cleaner import clean_text
from app.rag.ocr import ocr_pdf, ocr_pdf_page


def load_text(path: str) -> str:
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        text = "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
        if len(text.strip()) < 100:      # gần như không có chữ: PDF scan
            return ocr_pdf(path)
        return text
    if ext == ".docx":
        return "\n".join(p.text for p in Document(path).paragraphs)
    raise ValueError(f"Định dạng không hỗ trợ: {ext}")

def load_pages(path: str) -> list[tuple[int, str]]:
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        pages = []
        for i, page in enumerate(PdfReader(path).pages):
            text = page.extract_text() or ""
            if not clean_text(text):
                text = ocr_pdf_page(path, i + 1)
            pages.append((i + 1, text))
        return pages
    if ext == ".docx":
        return [(1, "\n".join(p.text for p in Document(path).paragraphs))]
    raise ValueError(f"Định dạng không hỗ trợ: {ext}")