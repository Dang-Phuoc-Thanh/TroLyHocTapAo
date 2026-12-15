from app.core.config import settings
from app.rag.embedder import embed_texts
from app.rag.vector_store import MA_CTDT_CHUNG, query


def retrieve(cau_hoi: str, ma_ctdt: list[str] | None = None) -> list[dict]:
    """Tìm các đoạn tài liệu gần với câu hỏi nhất.
    ma_ctdt: danh sách mã chương trình đào tạo cần tìm (ví dụ ["26CNTTKS"]).
      - None hoặc rỗng: tìm trên mọi tài liệu.
      - Có giá trị: chỉ tìm trong các chương trình đó + tài liệu dùng chung (quy chế, quy định...)."""
    where = None
    if ma_ctdt:
        where = {"ma_ctdt": {"$in": [*ma_ctdt, MA_CTDT_CHUNG]}}
    vec = embed_texts([cau_hoi], task="RETRIEVAL_QUERY")[0]
    res = query(vec, settings.TOP_K, where)
    docs, metas, dists = res["documents"][0], res["metadatas"][0], res["distances"][0]
    return [{"noi_dung": d, "khoang_cach": x, **m} for d, m, x in zip(docs, metas, dists)]
