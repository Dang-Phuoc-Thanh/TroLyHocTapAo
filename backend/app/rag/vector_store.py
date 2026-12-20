import chromadb

from app.core.config import settings

_client = chromadb.PersistentClient(path=settings.CHROMA_PATH)
_col= _client.get_or_create_collection("tai_lieu",metadata={"hnsw:space":"cosine"})

def delete_document(doc_id:int):
    _col.delete(where={"doc_id":doc_id})

def dem_doan(doc_id:int)->int:
    """Số đoạn của tài liệu còn trong ChromaDB (dùng để kiểm tra sau khi xóa)."""
    return len(_col.get(where={"doc_id":doc_id},include=[])["ids"])

def danh_sach_doc_id()->set[int]:
    """Mọi doc_id đang có trong ChromaDB (dùng cho script dọn dữ liệu mồ côi)."""
    return {m["doc_id"] for m in _col.get(include=["metadatas"])["metadatas"]}

MA_CTDT_CHUNG = "CHUNG"     # nhãn cho tài liệu áp dụng chung (quy chế, quy định...)

def upsert_chunks(doc_id, ten_file, danh_muc, chunks, vectors, trangs, ma_ctdt=None, hoc_kys=None):
    delete_document(doc_id)
    _col.add(
        ids=[f"{doc_id}-{i}" for i in range(len(chunks))],
        documents=chunks,
        embeddings=vectors,
        metadatas=[
            {"doc_id": doc_id, "ten_file": ten_file, "danh_muc": danh_muc,
             "chunk": i, "trang": trangs[i], "ma_ctdt": ma_ctdt or MA_CTDT_CHUNG,
             "hoc_ky": hoc_kys[i] if hoc_kys else 0}
            for i in range(len(chunks))
        ],
    )

def query(vector:list[float],top_k:int,where:dict|None=None):
    # where=None: tìm trên mọi tài liệu; có where: chỉ tìm trong các đoạn khớp điều kiện metadata
    return _col.query(query_embeddings=[vector],n_results=top_k,where=where)
