import re
from dataclasses import dataclass, field

from app.core.config import settings

# Tiêu đề mục: "2.4. Kế hoạch đào tạo", "1.2. Các học phần...", "Điều 9. Đăng ký học phần"
# (không nhận "2. ..." một cấp vì trong quy chế đó là khoản của một Điều)
_TIEU_DE_MUC = re.compile(r"^(?:\d+\.\d+\.?(?:\d+\.?)*|Điều\s+\d+[\.:])\s*[^\d\s|]")
# Dòng tiêu đề bảng: có cột "Mã HP" hoặc "Mã học phần"
_TIEU_DE_BANG = re.compile(r"Mã\s+(?:HP|học\s+phần)", re.IGNORECASE)
# Dòng của bảng kế hoạch: "2 | 5505181 | Mạng Máy tính | 2 | ..." (có thể có rác '---' ở đầu)
_DONG_CO_HOC_KY = re.compile(r"^[\s\-|]*(\d{1,2})\s*\|\s*(?:KD)?\d{7}\s*\|")
# Dòng không ghi học kỳ (ô gộp): "| 5505172 | Lập trình trên ĐTDĐ | ..."
_DONG_KHONG_HOC_KY = re.compile(r"^[\s\-|]*(?:KD)?\d{7}\s*\|")

KHONG_CO_HOC_KY = 0     # ChromaDB không lưu được None trong metadata


@dataclass
class TrangThai:
    """Nhớ mục, tiêu đề bảng và học kỳ đang đọc, chuyển tiếp từ trang này sang trang sau."""
    muc: str = ""
    tieu_de_bang: str = ""
    hoc_ky: int = KHONG_CO_HOC_KY
    dong_ke_hoach: list[str] = field(default_factory=list)   # các dòng của học kỳ đang gom

    @property
    def la_bang_ke_hoach(self) -> bool:
        return "Học kỳ" in self.tieu_de_bang


def _la_tieu_de_muc(dong: str) -> bool:
    return len(dong) <= 150 and "|" not in dong and bool(_TIEU_DE_MUC.match(dong))


def _dau_chunk(tt: TrangThai, co_bang: bool, hoc_ky: int = KHONG_CO_HOC_KY) -> str:
    """Dòng gắn đầu chunk: tên mục (+ học kỳ) và tiêu đề bảng."""
    dau = []
    if tt.muc:
        dau.append(tt.muc + (f" – Học kỳ {hoc_ky}" if hoc_ky else ""))
    if co_bang and tt.tieu_de_bang:
        dau.append(tt.tieu_de_bang)
    return "\n".join(dau)


def _gan_dau(dau: str, noi_dung: str) -> str:
    return f"{dau}\n{noi_dung}" if dau and not noi_dung.startswith(dau) else noi_dung


def _cat_theo_do_dai(text: str, size: int, overlap: int) -> list[str]:
    """Cắt theo số ký tự (chỉ dùng cho dòng quá dài)."""
    if len(text) <= size:
        return [text]
    out, start = [], 0
    while start < len(text):
        out.append(text[start:start + size])
        start += size - overlap
    return out


def _cat_theo_dong(cac_dong: list[str], size: int, overlap: int) -> list[str]:
    """Gom các dòng thành đoạn <= size ký tự, không cắt ngang dòng.
    Đoạn sau lặp lại vài dòng cuối của đoạn trước (overlap)."""
    doan, hien_tai, do_dai = [], [], 0
    for dong in cac_dong:
        for phan in _cat_theo_do_dai(dong, size, overlap):
            if hien_tai and do_dai + len(phan) > size:
                doan.append("\n".join(hien_tai))
                giu, n = [], 0
                for d in reversed(hien_tai):        # giữ lại dòng cuối làm overlap
                    if n + len(d) > overlap:
                        break
                    giu.insert(0, d)
                    n += len(d)
                hien_tai, do_dai = giu, n
            hien_tai.append(phan)
            do_dai += len(phan) + 1
    if hien_tai:
        doan.append("\n".join(hien_tai))
    return doan


def chunk_text(text: str, tt: TrangThai | None = None) -> list[tuple[str, int]]:
    """Cắt văn bản 1 trang thành các đoạn. Trả về danh sách (nội dung, học kỳ).
    - Bảng kế hoạch đào tạo: mỗi học kỳ 1 đoạn, đầu đoạn ghi 'Mục – Học kỳ N' + tiêu đề bảng.
    - Phần còn lại: cắt theo dòng, đầu mỗi đoạn ghi tên mục và tiêu đề bảng đang đọc.
    tt: trạng thái chuyển từ trang trước (None = trang độc lập)."""
    if tt is None:
        tt = TrangThai()
    ket_qua: list[tuple[str, int]] = []
    thuong: list[str] = []          # dòng văn bản thường đang gom
    dau_thuong = _dau_chunk(tt, co_bang=True)   # đầu chunk cho nhóm dòng thường đang gom

    def xa_thuong():
        nonlocal thuong
        if thuong:
            co_bang = any("|" in d for d in thuong)
            for doan in _cat_theo_dong(thuong, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP):
                ket_qua.append((_gan_dau(dau_thuong if co_bang else tt.muc, doan), KHONG_CO_HOC_KY))
            thuong = []

    def xa_ke_hoach():
        if tt.dong_ke_hoach:
            dau = _dau_chunk(tt, co_bang=True, hoc_ky=tt.hoc_ky)
            for doan in _cat_theo_dong(tt.dong_ke_hoach, settings.CHUNK_SIZE * 2, 0):
                ket_qua.append((_gan_dau(dau, doan), tt.hoc_ky))
            tt.dong_ke_hoach = []

    for dong in text.split("\n"):
        dong = dong.strip()
        if not dong:
            continue
        dong_tieu_de = dong.strip("*# ")             # OCR hay ghi tiêu đề dạng **Điều 9. ...**

        if _la_tieu_de_muc(dong_tieu_de):               # sang mục mới
            xa_ke_hoach(); xa_thuong()
            tt.muc, tt.tieu_de_bang, tt.hoc_ky = dong_tieu_de, "", KHONG_CO_HOC_KY
            dau_thuong = tt.muc
            continue

        if _TIEU_DE_BANG.search(dong):                  # tiêu đề bảng (có thể lặp lại ở trang sau)
            if not tt.la_bang_ke_hoach or "Học kỳ" not in dong:
                xa_ke_hoach(); xa_thuong()
            tt.tieu_de_bang = dong
            dau_thuong = _dau_chunk(tt, co_bang=True)
            continue

        if tt.la_bang_ke_hoach:
            m = _DONG_CO_HOC_KY.match(dong)
            if m:
                hk = int(m.group(1))
                if hk != tt.hoc_ky:                     # sang học kỳ mới
                    xa_ke_hoach()
                    tt.hoc_ky = hk
                tt.dong_ke_hoach.append(dong.lstrip("-| "))
                continue
            if _DONG_KHONG_HOC_KY.match(dong) and tt.hoc_ky:   # ô học kỳ bị gộp: dùng học kỳ trước
                tt.dong_ke_hoach.append(f"{tt.hoc_ky} | " + dong.lstrip("-| "))
                continue
            if tt.dong_ke_hoach and len(dong) <= 60:   # phần chữ bị xuống dòng, số trang...
                tt.dong_ke_hoach[-1] += " " + dong
                continue

        thuong.append(dong)

    xa_ke_hoach()
    xa_thuong()
    return ket_qua