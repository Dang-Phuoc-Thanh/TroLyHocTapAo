import re
import unicodedata

from app.core.config import settings
from app.rag.embedder import embed_texts
from app.rag.vector_store import MA_CTDT_CHUNG, query

# "học kỳ 2", "học kì 3", "kỳ thứ 7", "HK5"
_HOC_KY = re.compile(r"(?:học\s*k[yỳì]|\bk[yỳì]|\bhk)\s*(?:thứ\s*)?(\d{1,2})\b", re.IGNORECASE)
SO_DOAN_HOC_KY = 4      # số đoạn lấy thêm từ bảng kế hoạch của đúng học kỳ được hỏi


def _tach_hoc_ky(cau_hoi: str) -> int | None:
    """Lấy số học kỳ trong câu hỏi, không có thì trả None."""
    m = _HOC_KY.search(unicodedata.normalize("NFC", cau_hoi))
    if m and 1 <= int(m.group(1)) <= 12:
        return int(m.group(1))
    return None


def _tim(vec: list[float], so_luong: int, dieu_kien: list[dict]) -> list[dict]:
    """Tìm theo vector, kèm các điều kiện lọc metadata (ghép bằng $and)."""
    if not dieu_kien:
        where = None
    elif len(dieu_kien) == 1:
        where = dieu_kien[0]
    else:
        where = {"$and": dieu_kien}
    res = query(vec, so_luong, where)
    docs, metas, dists = res["documents"][0], res["metadatas"][0], res["distances"][0]
    return [{"noi_dung": d, "khoang_cach": x, **m} for d, m, x in zip(docs, metas, dists)]


def retrieve(cau_hoi: str, ma_ctdt: list[str] | None = None) -> list[dict]:
    """Tìm các đoạn tài liệu gần với câu hỏi nhất.
    ma_ctdt: danh sách mã chương trình đào tạo cần tìm (ví dụ ["26CNTTKS"]).
      - None hoặc rỗng: tìm trên mọi tài liệu.
      - Có giá trị: chỉ tìm trong các chương trình đó + tài liệu dùng chung (quy chế, quy định...).
    Nếu câu hỏi có "học kỳ N": lấy trước các đoạn kế hoạch đào tạo của đúng học kỳ N."""
    dieu_kien = []
    if ma_ctdt:
        dieu_kien.append({"ma_ctdt": {"$in": [*ma_ctdt, MA_CTDT_CHUNG]}})
    vec = embed_texts([cau_hoi], task="RETRIEVAL_QUERY")[0]

    ket_qua: list[dict] = []
    hoc_ky = _tach_hoc_ky(cau_hoi)
    if hoc_ky:
        ket_qua = _tim(vec, SO_DOAN_HOC_KY, dieu_kien + [{"hoc_ky": hoc_ky}])

    da_co = {(c["doc_id"], c["chunk"]) for c in ket_qua}
    for c in _tim(vec, settings.TOP_K, dieu_kien):
        if (c["doc_id"], c["chunk"]) not in da_co:
            ket_qua.append(c)
    return ket_qua