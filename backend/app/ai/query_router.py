import json

from app.ai.gemini_client import generate

CAC_NHOM_CAU_HOI = {"RAG_LLM", "CSDL_RAG_LLM", "CSDL"}
NHOM_MAC_DINH = "CSDL_RAG_LLM"     

CHU_DE = [
    "Quy chế đào tạo", "Chương trình đào tạo", "Điểm và kết quả học tập",
    "Lịch học", "Quá trình tốt nghiệp", "Đăng ký học phần", "Khác",
]
CHU_DE_MAC_DINH = "Khác"

PROMPT_PHAN_LOAI_CAU_HOI = """Bạn là bộ phân loại câu hỏi của trợ lý học tập ảo cho sinh viên.
Hãy xếp câu hỏi vào ĐÚNG MỘT nhóm:
- RAG_LLM: hỏi kiến thức chung trong tài liệu nhà trường: quy chế đào tạo, quy định thi, điều kiện tốt nghiệp, chương trình đào tạo, tổng số tín chỉ, thủ tục,...
- CSDL: hỏi dữ liệu riêng của chính sinh viên đang hỏi: điểm, GPA, môn đã học, lịch học, thông tin cá nhân, lớp học phần của tôi,...
- CSDL_RAG_LLM: câu hỏi cần cả dữ liệu riêng của sinh viên lẫn kiến thức chung trong tài liệu nhà trường.

Ngoài ra hãy chọn MỘT chủ đề mà câu hỏi đang quan tâm, chỉ chọn trong danh sách: {danh_sach_chu_de}

Lịch sử hội thoại gần nhất:
{lich_su}

Câu hỏi: {cau_hoi}

Chỉ trả về JSON, không giải thích, đúng dạng: {{"nhom": "...", "chu_de": "..."}}"""


def phan_loai_cau_hoi(cau_hoi: str, lich_su: str = "") -> tuple[str, str]:
    """Trả về (nhóm xử lý, chủ đề). Lỗi hoặc giá trị lạ thì dùng giá trị mặc định."""
    prompt = PROMPT_PHAN_LOAI_CAU_HOI.format(
        danh_sach_chu_de=", ".join(CHU_DE),
        lich_su=lich_su or "(chưa có)",
        cau_hoi=cau_hoi,
    )
    try:
        raw = generate(prompt, system="Bạn là bộ phân loại câu hỏi. Chỉ trả về JSON.").strip()
        raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        du_lieu = json.loads(raw)
        nhom = str(du_lieu.get("nhom", "")).strip().upper()
        chu_de = str(du_lieu.get("chu_de", "")).strip()
    except Exception:
        return NHOM_MAC_DINH, CHU_DE_MAC_DINH       # Gemini lỗi hoặc trả JSON sai

    if nhom not in CAC_NHOM_CAU_HOI:
        nhom = NHOM_MAC_DINH
    if chu_de not in CHU_DE:
        chu_de = CHU_DE_MAC_DINH
    return nhom, chu_de