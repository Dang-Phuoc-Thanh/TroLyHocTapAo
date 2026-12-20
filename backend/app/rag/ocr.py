import io
import logging
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf
from google import genai
from google.genai import types
from pydantic import BaseModel
from pypdf import PdfReader, PdfWriter

from app.core.config import settings
from app.rag.do_bang import CAN_SOAT, danh_dau_chua_chac, doi_chieu

logger = logging.getLogger(__name__)

PAGES_PER_BATCH=4
OCR_PAGE_ATTEMPTS = 3
PROMPT = (
     "Đây là các trang của một văn bản tiếng Việt được scan. "
    "Hãy chép lại CHÍNH XÁC toàn bộ chữ trong các trang này, giữ nguyên thứ tự, "
    "tiêu đề và số liệu. Bảng biểu chuyển thành các dòng, mỗi hàng một dòng, "
    "các ô cách nhau bằng dấu ' | '. Bỏ qua trang trống. "
    "Chỉ trả về nội dung văn bản, không thêm lời bình."
    " Với bảng có cột Học kỳ là ô gộp: ghi số học kỳ ở đầu MỌI dòng, xác định nhóm theo đường kẻ ngang "
    "ngăn cách các nhóm, không theo vị trí con số. Nhóm dòng ở đầu trang không có số học kỳ "
    "(ô gộp từ trang trước) thì để trống ô học kỳ, ví dụ: ' | 5505194 | TH Cơ sở dữ liệu I | 1 | ...'."

)

# ===== OCR từng trang: gửi ảnh trang, Gemini trả JSON chia nhóm theo học kỳ =====
DPI_OCR = 220       # độ phân giải ảnh trang gửi cho Gemini


class MonHocOcr(BaseModel):
    ma_hp: str
    ten_hp: str
    so_tin_chi: str
    loai_hp: str


class NhomHocKy(BaseModel):
    hoc_ky: int | None          # None = nhóm ở đầu trang, ô học kỳ gộp từ trang trước
    mon: list[MonHocOcr]


class TrangOcr(BaseModel):
    truoc_bang: str             # chữ phía trên bảng kế hoạch (hoặc cả trang nếu không có bảng)
    ke_hoach: list[NhomHocKy]   # rỗng nếu trang không có bảng kế hoạch đào tạo
    sau_bang: str               # chữ phía dưới bảng kế hoạch


PROMPT_JSON = (
    "Đây là một trang văn bản tiếng Việt được scan. Trả về JSON theo schema.\n"
    "1. Nếu trang có BẢNG KẾ HOẠCH ĐÀO TẠO (các cột: Học kỳ | Mã HP | Tên học phần | Số tín chỉ | Loại HP):\n"
    "   - Cột Học kỳ là ô gộp. Trước tiên hãy xác định các NHÓM dòng: mỗi nhóm được ngăn bởi ĐƯỜNG KẺ NGANG "
    "trong cột Học kỳ và có MỘT ô học kỳ chung. Con số học kỳ nằm ở giữa nhóm, KHÔNG nằm ở dòng đầu nhóm.\n"
    "   - Mỗi nhóm là một phần tử của 'ke_hoach'; 'mon' gồm MỌI dòng nằm giữa hai đường kẻ của nhóm đó.\n"
    "   - Nhóm ở đầu trang mà ô học kỳ trống (ô gộp từ trang trước) thì hoc_ky = null.\n"
    "   - Chép đúng mã học phần, tên, số tín chỉ, loại học phần như trong ảnh.\n"
    "2. Chữ phía trên bảng kế hoạch ghi vào 'truoc_bang', phía dưới ghi vào 'sau_bang'. "
    "Mỗi tiêu đề mục (ví dụ '2.4. Kế hoạch đào tạo') ghi trên MỘT DÒNG RIÊNG, không nối bằng ' | '. "
    "Bảng khác (không phải kế hoạch đào tạo) chuyển thành các dòng, các ô cách nhau bằng ' | ', ghi vào 'truoc_bang'.\n"
    "3. Nếu trang không có bảng kế hoạch: toàn bộ chữ ghi vào 'truoc_bang', 'ke_hoach' = [], 'sau_bang' = ''.\n"
    "Chép CHÍNH XÁC, giữ nguyên thứ tự, không thêm lời bình."
)


def _anh_trang(path: str, page_number: int) -> bytes:
    """Dựng ảnh PNG của 1 trang PDF bằng PyMuPDF (rõ hơn gửi nguyên PDF scan)."""
    with pymupdf.open(path) as pdf:
        return pdf[page_number - 1].get_pixmap(dpi=DPI_OCR).tobytes("png")


def _sang_van_ban(trang: TrangOcr) -> str:
    """JSON -> văn bản dạng dòng mà chunker hiểu: 'học kỳ | mã | tên | tín chỉ | loại'.
    Nhóm hoc_ky = null ghi ô học kỳ trống, chunker sẽ lấy học kỳ của trang trước."""
    dong = [trang.truoc_bang.strip()]
    if trang.ke_hoach:
        dong.append("Học kỳ | Mã HP | Tên học phần | Số tín chỉ | Loại HP")
        for nhom in trang.ke_hoach:
            hk = str(nhom.hoc_ky) if nhom.hoc_ky else ""
            for m in nhom.mon:
                dong.append(f"{hk} | {m.ma_hp} | {m.ten_hp} | {m.so_tin_chi} | {m.loai_hp}".strip())
    dong.append(trang.sau_bang.strip())
    return "\n".join(d for d in dong if d)


_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def ocr_pdf(path:str)->str:
    cache=Path(path+" .ocr.txt")
    if cache.is_file() and cache.stat().st_size > 0:
        cached_text = cache.read_text(encoding="utf-8")
        if cached_text.strip():
            return cached_text

    client=_get_client()
    reader= PdfReader(path)
    total = len(reader.pages)
    parts: list[str]=[]

    for start in range(0,total, PAGES_PER_BATCH):
        writer=PdfWriter()
        for i in range(start,min(start +PAGES_PER_BATCH, total)):
            writer.add_page(reader.pages[i])
        buf =io.BytesIO()
        writer.write(buf)

        print(f"OCR trang {start + 1}-{min(start + PAGES_PER_BATCH, total)} / {total} ...")
        batch_text = None
        last_error = None
        for attempt in range(3):
            try:
                res=client.models.generate_content(
                    model=settings.GEMINI_CHAT_MODEL,
                    contents=[
                        types.Part.from_bytes(data=buf.getvalue(), mime_type="application/pdf"),
                        PROMPT
                    ],
                )
                batch_text = (res.text or "").strip()
                if not batch_text:
                    raise RuntimeError("Gemini trả về nội dung OCR rỗng")
                break
            except Exception as e:
                last_error = e
                logger.exception(
                    "OCR request failed: pages=%s-%s attempt=%s/3 model=%s",
                    start + 1,
                    min(start + PAGES_PER_BATCH, total),
                    attempt + 1,
                    settings.GEMINI_CHAT_MODEL,
                )
                if attempt < 2:
                    time.sleep(2)

        if not batch_text:
            message = (
                f"OCR thất bại cho trang {start + 1}-"
                f"{min(start + PAGES_PER_BATCH, total)} sau 3 lần thử"
            )
            if last_error is not None:
                message += f". Lỗi cuối: {type(last_error).__name__}: {last_error}"
                raise RuntimeError(message) from last_error
            raise RuntimeError(message)
        parts.append(batch_text)

    text="\n\n".join(parts)
    cache.write_text(text,encoding="utf-8")
    return text


DUNG_CACHE = "dùng cache"


def ocr_pdf_page(path: str, page_number: int) -> str:
    return ocr_va_kiem_tra(path, page_number)[0]


SO_LAN_OCR_KE_HOACH = 3      # trang có bảng kế hoạch: OCR 3 lần rồi bỏ phiếu


def _khoa_ma(ma_hp: str) -> str:
    """Mã học phần chỉ giữ chữ số ('KD5505135' và '5505135' là cùng 1 môn)."""
    return re.sub(r"\D", "", ma_hp)


def _bo_phieu(cac_lan: list[TrangOcr]) -> tuple[TrangOcr, set[str]]:
    """Gộp nhiều lần OCR cùng 1 trang: mỗi môn lấy học kỳ được NHIỀU lần OCR chọn nhất.
    Trả về (kết quả đã gộp, tập mã môn mà các lần OCR KHÔNG thống nhất học kỳ)."""
    def danh_sach(t: TrangOcr):
        return [(_khoa_ma(m.ma_hp), nhom.hoc_ky, m) for nhom in t.ke_hoach for m in nhom.mon]

    cac_ds = [danh_sach(t) for t in cac_lan]
    # bản gốc = lần OCR có danh sách mã giống nhiều lần khác nhất (chép đủ, đúng thứ tự)
    dem = Counter(tuple(k for k, _, _ in ds) for ds in cac_ds)
    pho_bien = dem.most_common(1)[0][0]
    goc = next(i for i, ds in enumerate(cac_ds) if tuple(k for k, _, _ in ds) == pho_bien)

    phieu: dict[str, list] = defaultdict(list)
    for ds in cac_ds:
        for k, hk, _ in ds:
            phieu[k].append(hk)

    tranh_chap: set[str] = set()
    nhom_moi: list[NhomHocKy] = []
    for k, hk_goc, mon in cac_ds[goc]:
        dem_hk = Counter(phieu[k])
        hk, so_phieu = dem_hk.most_common(1)[0]
        if len(dem_hk) > 1:
            tranh_chap.add(k)
        if so_phieu * 2 <= len(phieu[k]):      # không có đa số -> giữ bản gốc
            hk = hk_goc
        if nhom_moi and nhom_moi[-1].hoc_ky == hk:
            nhom_moi[-1].mon.append(mon)
        else:
            nhom_moi.append(NhomHocKy(hoc_ky=hk, mon=[mon]))

    t = cac_lan[goc]
    return TrangOcr(truoc_bang=t.truoc_bang, ke_hoach=nhom_moi, sau_bang=t.sau_bang), tranh_chap


def _goi_gemini(path: str, page_number: int) -> TrangOcr:
    """1 lần OCR trang bằng Gemini, trả JSON theo TrangOcr. Tự thử lại khi lỗi mạng/API."""
    client = _get_client()
    last_error = None
    for attempt in range(OCR_PAGE_ATTEMPTS):
        try:
            response = client.models.generate_content(
                model=settings.GEMINI_OCR_MODEL,
                contents=[
                    types.Part.from_bytes(data=_anh_trang(path, page_number), mime_type="image/png"),
                    PROMPT_JSON,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=TrangOcr,
                    temperature=0,
                ),
            )
            return response.parsed if isinstance(response.parsed, TrangOcr) \
                else TrangOcr.model_validate_json(response.text)
        except Exception as error:
            last_error = error
            logger.exception(
                "OCR request failed: page=%s attempt=%s/%s model=%s",
                page_number,
                attempt + 1,
                OCR_PAGE_ATTEMPTS,
                settings.GEMINI_OCR_MODEL,
            )
            if attempt + 1 < OCR_PAGE_ATTEMPTS:
                time.sleep(2)

    message = f"OCR thất bại cho trang {page_number} sau {OCR_PAGE_ATTEMPTS} lần thử"
    if last_error is not None:
        message += f". Lỗi cuối: {type(last_error).__name__}: {last_error}"
        raise RuntimeError(message) from last_error
    raise RuntimeError(message)


def ocr_va_kiem_tra(path: str, page_number: int) -> tuple[str, str]:
    """OCR 1 trang. Trang có bảng kế hoạch đào tạo thì:
      1) đối chiếu với phép đo đường kẻ trên ảnh (do_bang.doi_chieu), tự sửa nếu chắc chắn,
      2) chưa khớp thì OCR thêm 2 lần và bỏ phiếu học kỳ cho từng môn, rồi đo lại,
      3) vẫn không chắc thì đánh dấu các dòng sát ranh giới là 'chưa chắc chắn'.
    Trả về (văn bản, trạng thái). Đã có cache thì đọc cache, trạng thái = 'dùng cache'."""
    cache = Path(f"{path}.ocr-page-{page_number}.txt")
    if cache.is_file():
        return cache.read_text(encoding="utf-8").strip(), DUNG_CACHE

    with pymupdf.open(path) as pdf:
        if not 1 <= page_number <= pdf.page_count:
            raise ValueError(f"Không có trang {page_number} trong tài liệu")

    lan_dau = _goi_gemini(path, page_number)
    text, trang_thai = doi_chieu(path, page_number, _sang_van_ban(lan_dau))
    tranh_chap: set[str] = set()

    # chỉ quét thêm khi lần đầu chưa khớp với phép đo ảnh (tiết kiệm tiền Gemini)
    if trang_thai.startswith(CAN_SOAT) and lan_dau.ke_hoach and SO_LAN_OCR_KE_HOACH > 1:
        cac_lan = [lan_dau] + [_goi_gemini(path, page_number) for _ in range(SO_LAN_OCR_KE_HOACH - 1)]
        trang, tranh_chap = _bo_phieu(cac_lan)
        text, trang_thai = doi_chieu(path, page_number, _sang_van_ban(trang))
        trang_thai = f"bỏ phiếu {SO_LAN_OCR_KE_HOACH} lần -> {trang_thai}"

    if CAN_SOAT in trang_thai:
        text = danh_dau_chua_chac(text, tranh_chap)
        trang_thai += " -> đã đánh dấu các dòng chưa chắc chắn"
        logger.warning("Trang %s của %s: %s", page_number, Path(path).name, trang_thai)
    cache.write_text(text, encoding="utf-8")
    return text, trang_thai