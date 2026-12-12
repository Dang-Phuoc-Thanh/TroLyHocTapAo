from app.core.config import settings
from app.rag.embedder import embed_texts
from app.rag.vector_store import query


def retrieve(cau_hoi: str) -> list[dict]:
    vec = embed_texts([cau_hoi], task="RETRIEVAL_QUERY")[0]
    res = query(vec, settings.TOP_K)
    docs, metas, dists = res["documents"][0], res["metadatas"][0], res["distances"][0]
    return [{"noi_dung": d, "khoang_cach": x, **m} for d, m, x in zip(docs, metas, dists)]