import logging

from app.rag.chunker import TrangThai, chunk_text
from app.rag.kiem_tra_cheo import kiem_tra_cheo
from app.rag.cleaner import clean_text
from app.rag.embedder import embed_texts
from app.rag.loader import load_pages
from app.rag.vector_store import upsert_chunks

logger = logging.getLogger(__name__)


def _tieu_de(ten_file: str, danh_muc: str, ma_ctdt: str | None, ten_ctdt: str | None) -> str:
    """Dòng gắn ở đầu mỗi đoạn, ví dụ:
    [Chương trình đào tạo | Công nghệ thông tin - Kỹ sư - Khóa 2022 (22CNTTKS) | CNTT_7480201_KS22_Cut.pdf]"""
    if ma_ctdt:
        pham_vi = f"{ten_ctdt} ({ma_ctdt})" if ten_ctdt else ma_ctdt
    else:
        pham_vi = "Áp dụng chung cho mọi chương trình"
    return f"[{danh_muc} | {pham_vi} | {ten_file}]"


def index_document(
    doc_id: int,
    ten_file: str,
    danh_muc: str,
    path: str,
    ma_ctdt: str | None = None,
    ten_ctdt: str | None = None,
) -> int:
    chunks: list[str] = []
    trangs: list[int] = []
    hoc_kys: list[int] = []
    tieu_de = _tieu_de(ten_file, danh_muc, ma_ctdt, ten_ctdt)
    tt = TrangThai()        # dùng chung cho mọi trang để nhớ mục/bảng đang đọc

    # đối chiếu mã môn ở bảng kế hoạch với danh mục học phần, tự sửa mã OCR đọc sai
    pages, canh_bao = kiem_tra_cheo(load_pages(path))
    for dong in canh_bao:
        logger.warning("%s: %s", ten_file, dong)

    # đọc từng trang, cắt đoạn trong trang đó và nhớ số trang + học kỳ
    for so_trang, van_ban in pages:
        for doan, hoc_ky in chunk_text(clean_text(van_ban), tt):
            if not doan.strip():
                continue
            chunks.append(f"{tieu_de}\n{doan}")
            trangs.append(so_trang)
            hoc_kys.append(hoc_ky)

    if not chunks:
        raise ValueError(f"Không trích xuất được nội dung có thể tìm kiếm từ tài liệu: {ten_file}")

    upsert_chunks(doc_id, ten_file, danh_muc, chunks, embed_texts(chunks), trangs, ma_ctdt, hoc_kys)
    return len(chunks)

  