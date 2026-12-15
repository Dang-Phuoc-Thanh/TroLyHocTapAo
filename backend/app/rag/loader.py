from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from pypdf import PdfReader

from app.rag.cleaner import clean_text
from app.rag.ocr import ocr_pdf, ocr_pdf_page

DUOI_HO_TRO = (".pdf", ".docx")
KHONG_CO_TRANG = 0      # file Word không có số trang thật


def _dong_cua_bang(bang: Table) -> list[str]:
    """Mỗi hàng của bảng thành 1 dòng, các ô cách nhau bởi ' | '.
    Ô gộp (merge) bị python-docx lặp lại nên bỏ ô trùng liền kề."""
    dong = []
    for hang in bang.rows:
        o = []
        for cell in hang.cells:
            chu = cell.text.strip()
            if chu and (not o or o[-1] != chu):
                o.append(chu)
        if o:
            dong.append(" | ".join(o))
    return dong


def _la_tieu_de(doan: Paragraph) -> bool:
    """Đoạn dùng kiểu Heading 1, Heading 2... của Word."""
    return doan.style is not None and doan.style.name.startswith("Heading")


def _doc_docx(path: str) -> list[str]:
    """Đọc đoạn văn và bảng theo đúng thứ tự trong file,
    mỗi khi gặp tiêu đề (Heading) thì bắt đầu một mục mới."""
    cac_muc: list[str] = []
    muc_hien_tai: list[str] = []
    for khoi in Document(path).iter_inner_content():
        if isinstance(khoi, Paragraph):
            chu = khoi.text.strip()
            if not chu:
                continue
            if _la_tieu_de(khoi) and muc_hien_tai:
                cac_muc.append("\n".join(muc_hien_tai))
                muc_hien_tai = []
            muc_hien_tai.append(chu)
        elif isinstance(khoi, Table):
            muc_hien_tai += _dong_cua_bang(khoi)
    if muc_hien_tai:
        cac_muc.append("\n".join(muc_hien_tai))
    return cac_muc


def load_text(path: str) -> str:
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        text = "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
        if len(text.strip()) < 100:      # gần như không có chữ: PDF scan
            return ocr_pdf(path)
        return text
    if ext == ".docx":
        return "\n\n".join(_doc_docx(path))
    raise ValueError(f"Định dạng không hỗ trợ: {ext}")


def load_pages(path: str) -> list[tuple[int, str]]:
    """Trả về danh sách (số trang, nội dung).
    PDF: mỗi trang 1 phần tử. DOCX: mỗi mục 1 phần tử, số trang = 0."""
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
        return [(KHONG_CO_TRANG, muc) for muc in _doc_docx(path)]
    raise ValueError(f"Định dạng không hỗ trợ: {ext}")