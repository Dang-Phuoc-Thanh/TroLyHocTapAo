from app.rag.chunker import chunk_text
from app.rag.cleaner import clean_text
from app.rag.embedder import embed_texts
from app.rag.loader import load_pages
from app.rag.vector_store import upsert_chunks


def index_document(doc_id: int, ten_file: str, danh_muc: str, path: str) -> int:
    chunks: list[str] = []
    trangs: list[int] = []

    # đọc từng trang, cắt đoạn trong trang đó và nhớ số trang
    for so_trang, van_ban in load_pages(path):
        for doan in chunk_text(clean_text(van_ban)):
            if not doan.strip():
                continue
            chunks.append(doan)
            trangs.append(so_trang)

    if not chunks:
        raise ValueError(f"Không trích xuất được nội dung có thể tìm kiếm từ tài liệu: {ten_file}")

    upsert_chunks(doc_id, ten_file, danh_muc, chunks, embed_texts(chunks), trangs)
    return len(chunks)