import json

from app.ai.gemini_client import generate

CAC_NHOM_CAU_HOI = {"RAG_LLM", "CSDL_RAG_LLM", "CSDL"}
NHOM_MAC_DINH = "CSDL_RAG_LLM"

CHU_DE = [
    "Quy chế đào tạo", "Chương trình đào tạo", "Điểm và kết quả học tập",
    "Lịch học", "Quá trình tốt nghiệp", "Đăng ký học phần", "Khác",
]
CHU_DE_MAC_DINH = "Khác"

# Câu hỏi nhắc tới một chương trình/năm KHÔNG có trong hệ thống (ví dụ hỏi năm 2030).
# Khi đó chỉ tìm trong tài liệu dùng chung, không lấy nhầm chương trình của sinh viên.
MA_CTDT_KHONG_CO = "KHONG_CO"

PROMPT_PHAN_LOAI_CAU_HOI = """Bạn là bộ phân loại câu hỏi của trợ lý học tập ảo cho sinh viên.
Hãy xếp câu hỏi vào ĐÚNG MỘT nhóm:
- RAG_LLM: hỏi kiến thức chung trong tài liệu nhà trường: quy chế đào tạo, quy định thi, điều kiện tốt nghiệp, chương trình đào tạo, tổng số tín chỉ, thủ tục,...
- CSDL: hỏi dữ liệu riêng của chính sinh viên đang hỏi: điểm, GPA, môn đã học, lịch học, thông tin cá nhân, lớp học phần của tôi,...
- CSDL_RAG_LLM: câu hỏi cần cả dữ liệu riêng của sinh viên lẫn kiến thức chung trong tài liệu nhà trường.

Ngoài ra hãy chọn MỘT chủ đề mà câu hỏi đang quan tâm, chỉ chọn trong danh sách: {danh_sach_chu_de}

Cuối cùng, xác định câu hỏi đang nói về CHƯƠNG TRÌNH ĐÀO TẠO nào ("ma_ctdt"), chỉ chọn mã trong danh sách sau
(mỗi dòng: mã | tên chương trình | bậc đào tạo | năm hiệu lực):
{danh_sach_ctdt}
Chương trình của sinh viên đang hỏi: {ctdt_sinh_vien}
Quy tắc chọn "ma_ctdt":
- Câu hỏi hoặc lịch sử hội thoại nêu rõ năm/khóa (ví dụ "năm 2026", "khóa 26", "K2026" đều là năm hiệu lực 2026), bậc (Kỹ sư, Cử nhân) hoặc ngành → chọn các mã khớp.
- Thông tin nào câu hỏi không nêu thì lấy theo chương trình của sinh viên. Ví dụ sinh viên học Công nghệ thông tin - Kỹ sư K2022 hỏi "chương trình năm 2026" → chọn chương trình Công nghệ thông tin - Kỹ sư năm 2026.
- Hỏi so sánh hoặc nhiều chương trình cùng khớp → trả về tất cả các mã khớp.
- Câu hỏi không nhắc tới năm, bậc hay ngành nào → trả về [] (hệ thống tự dùng chương trình của sinh viên).
- Câu hỏi nhắc tới năm/bậc/ngành mà danh sách KHÔNG có chương trình nào khớp → trả về ["{ma_khong_co}"].

Lịch sử hội thoại gần nhất:
{lich_su}

Câu hỏi: {cau_hoi}

Chỉ trả về JSON, không giải thích, đúng dạng: {{"nhom": "...", "chu_de": "...", "ma_ctdt": ["..."]}}"""


def _dong_ctdt(ds_ctdt: list[dict]) -> str:
    if not ds_ctdt:
        return "(chưa có chương trình nào)"
    return "\n".join(
        f"- {c['ma_chuong_trinh_dao_tao']} | {c['ten_chuong_trinh_dao_tao']} | {c['ma_bac_dao_tao']} | {c['nam_hieu_luc']}"
        for c in ds_ctdt
    )


def _loc_ma_ctdt(gia_tri, ma_hop_le: set[str]) -> list[str]:
    """Chỉ giữ mã có thật trong CSDL (Gemini có thể bịa mã), bỏ trùng, giữ thứ tự."""
    if not isinstance(gia_tri, list):
        return []
    ket_qua = []
    for ma in gia_tri:
        ma = str(ma).strip().upper()
        if (ma in ma_hop_le or ma == MA_CTDT_KHONG_CO) and ma not in ket_qua:
            ket_qua.append(ma)
    if MA_CTDT_KHONG_CO in ket_qua and len(ket_qua) > 1:
        ket_qua.remove(MA_CTDT_KHONG_CO)    # đã có mã thật thì bỏ nhãn "không có"
    return ket_qua


def phan_loai_cau_hoi(
    cau_hoi: str,
    lich_su: str = "",
    ds_ctdt: list[dict] | None = None,
    ctdt_sinh_vien: str | None = None,
) -> tuple[str, str, list[str]]:
    """Trả về (nhóm xử lý, chủ đề, danh sách mã chương trình đào tạo câu hỏi nhắc tới).
    ds_ctdt: kết quả chuong_trinh_service.danh_sach_chuong_trinh (cùng dữ liệu API /chuong-trinh-dao-tao).
    Lỗi hoặc giá trị lạ thì dùng giá trị mặc định; mã chương trình rỗng = không nêu chương trình cụ thể."""
    ds_ctdt = ds_ctdt or []
    prompt = PROMPT_PHAN_LOAI_CAU_HOI.format(
        danh_sach_chu_de=", ".join(CHU_DE),
        danh_sach_ctdt=_dong_ctdt(ds_ctdt),
        ctdt_sinh_vien=ctdt_sinh_vien or "(không rõ)",
        ma_khong_co=MA_CTDT_KHONG_CO,
        lich_su=lich_su or "(chưa có)",
        cau_hoi=cau_hoi,
    )
    try:
        raw = generate(prompt, system="Bạn là bộ phân loại câu hỏi. Chỉ trả về JSON.").strip()
        raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        du_lieu = json.loads(raw)
        nhom = str(du_lieu.get("nhom", "")).strip().upper()
        chu_de = str(du_lieu.get("chu_de", "")).strip()
        ma_ctdt = _loc_ma_ctdt(du_lieu.get("ma_ctdt"), {c["ma_chuong_trinh_dao_tao"] for c in ds_ctdt})
    except Exception:
        return NHOM_MAC_DINH, CHU_DE_MAC_DINH, []       # Gemini lỗi hoặc trả JSON sai

    if nhom not in CAC_NHOM_CAU_HOI:
        nhom = NHOM_MAC_DINH
    if chu_de not in CHU_DE:
        chu_de = CHU_DE_MAC_DINH
    return nhom, chu_de, ma_ctdt
