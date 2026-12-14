from app.rag.chunker import chunk_text
from app.rag.cleaner import clean_text
from app.rag.embedder import embed_texts
from app.rag.loader import load_pages
from app.rag.vector_store import upsert_chunks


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
    tieu_de = _tieu_de(ten_file, danh_muc, ma_ctdt, ten_ctdt)

    # đọc từng trang, cắt đoạn trong trang đó và nhớ số trang
    for so_trang, van_ban in load_pages(path):
        for doan in chunk_text(clean_text(van_ban)):
            if not doan.strip():
                continue
            chunks.append(f"{tieu_de}\n{doan}")
            trangs.append(so_trang)

    if not chunks:
        raise ValueError(f"Không trích xuất được nội dung có thể tìm kiếm từ tài liệu: {ten_file}")

    upsert_chunks(doc_id, ten_file, danh_muc, chunks, embed_texts(chunks), trangs, ma_ctdt)
    return len(chunks)