"""Đo bảng KẾ HOẠCH ĐÀO TẠO trên ảnh trang scan để biết mỗi nhóm học kỳ có bao nhiêu dòng,
rồi đối chiếu (và tự sửa) cách chia học kỳ của OCR.

Ý tưởng: cột "Học kỳ" là ô gộp, nên trong cột này đường kẻ ngang CHỈ có ở ranh giới nhóm.
Đếm số mã học phần (cột "Mã HP") nằm giữa 2 đường kẻ đó = số môn của nhóm.
Chỉ dùng PyMuPDF + numpy (không cần OpenCV).
"""
import re
from dataclasses import dataclass

import numpy as np
import pymupdf

DPI_DO = 200
NGUONG_DEN = 150            # điểm ảnh tối hơn mức này coi là mực


@dataclass
class NhomDo:
    so_dong: int            # số mã học phần trong nhóm
    co_so: bool             # ô học kỳ có chữ số (False = ô gộp nối từ trang trước)


def _cac_doan(mask, toi_thieu: int = 1) -> list[tuple[int, int]]:
    """Các đoạn liên tiếp True -> [(đầu, cuối)]."""
    m = np.concatenate(([False], np.asarray(mask, dtype=bool), [False]))
    d = np.flatnonzero(np.diff(m.astype(np.int8)))
    return [(a, b - 1) for a, b in zip(d[::2], d[1::2]) if b - a >= toi_thieu]


def _gian(den: np.ndarray, truc: int, k: int) -> np.ndarray:
    """Nới nét mực k điểm ảnh theo 1 trục (bù ảnh scan hơi nghiêng)."""
    ra = den.copy()
    for i in range(1, k + 1):
        if truc == 0:
            ra[i:] |= den[:-i]
            ra[:-i] |= den[i:]
        else:
            ra[:, i:] |= den[:, :-i]
            ra[:, :-i] |= den[:, i:]
    return ra


def _anh_den(path: str, so_trang: int) -> np.ndarray:
    with pymupdf.open(path) as pdf:
        pix = pdf[so_trang - 1].get_pixmap(dpi=DPI_DO, colorspace=pymupdf.csGRAY)
    anh = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    return anh < NGUONG_DEN


def _so_duong_ke_doc(den: np.ndarray) -> int:
    """Đếm số đường kẻ dọc dài (>= 40% chiều cao ảnh)."""
    doc = _gian(den, 1, 3).mean(axis=0) > 0.4
    doc[:30] = False
    doc[-30:] = False
    return len(_cac_doan(doc))


def do_ke_hoach(path: str, so_trang: int) -> list[list[NhomDo]]:
    """Đo bảng kế hoạch trên trang. Trả về kết quả của các hướng ảnh cần thử.
    Trang bình thường: chỉ hướng gốc. Trang scan bị xoay ngang (bảng có ÍT cột nhưng NHIỀU dòng,
    nên ở hướng gốc thấy rất nhiều 'đường kẻ dọc'): thử xoay 90° và 270°."""
    den = _anh_den(path, so_trang)
    nam_ngang = _so_duong_ke_doc(den) > 2 * max(_so_duong_ke_doc(np.ascontiguousarray(den.T)), 1)
    ket_qua = []
    for k in ((1, 3) if nam_ngang else (0,)):
        nhom = _do_anh(np.ascontiguousarray(np.rot90(den, k)))
        if nhom:
            ket_qua.append(nhom)
    return ket_qua


def _do_anh(den: np.ndarray) -> list[NhomDo] | None:
    """Các nhóm học kỳ (từ trên xuống) của bảng kế hoạch trong ảnh, None nếu không đo được."""
    cao, rong = den.shape

    # 1) đường kẻ dọc của bảng = nét mực LIỀN và DÀI theo chiều dọc (chữ, sơ đồ thì ngắn)
    #    với mỗi cột x: tìm đoạn liền dài nhất, nhớ cả điểm đầu/cuối của đoạn đó
    BUOC = 6
    h = cao // BUOC * BUOC
    o = _gian(den, 1, 3)[:h].reshape(-1, BUOC, rong).any(axis=1)     # mỗi ô = 6 điểm ảnh dọc
    dai, chay = np.zeros(rong, int), np.zeros(rong, int)
    cuoi = np.zeros(rong, int)
    for i, hang in enumerate(o):
        chay = np.where(hang, chay + 1, 0)
        moi = chay > dai
        dai = np.where(moi, chay, dai)
        cuoi = np.where(moi, i, cuoi)
    dai[:30] = 0
    dai[-30:] = 0                                     # bỏ viền đen mép ảnh scan
    if dai.max() * BUOC < cao * 0.15:
        return None
    cot = []
    for a, b in _cac_doan(dai > 0.5 * dai.max()):
        x = a + int(np.argmax(dai[a:b + 1]))
        cot.append((x, (cuoi[x] - dai[x] + 1) * BUOC, (cuoi[x] + 1) * BUOC))
    # giữ các đường kẻ có cùng vùng chiều cao với đường kẻ dài nhất (cùng 1 bảng)
    _, tren, duoi = max(cot, key=lambda c: c[2] - c[1])
    sai_so = cao * 0.08
    cot = [c for c in cot if abs(c[1] - tren) < sai_so and abs(c[2] - duoi) < sai_so]
    if len(cot) < 3:
        return None
    x0, x1, x2 = cot[0][0], cot[1][0], cot[2][0]    # trái cột Học kỳ | Học kỳ-Mã HP | Mã HP-Tên
    if x1 - x0 < 25 or x2 - x1 < 60:
        return None

    # 3) ranh giới nhóm: đường kẻ ngang trong cột Học kỳ
    cot_hk = den[tren - 3:duoi + 4, x0 + 8:x1 - 8]
    ranh_gioi = [tren - 3 + (a + b) // 2 for a, b in _cac_doan(cot_hk.mean(axis=1) > 0.7)]
    if len(ranh_gioi) < 3:
        return None

    # 4) mỗi mã học phần = 1 khối chữ trong cột Mã HP
    cot_ma = np.zeros(cao)
    cot_ma[tren:duoi] = den[tren:duoi, x1 + 8:x2 - 8].mean(axis=1)
    khoi = [(a + b) // 2 for a, b in _cac_doan((cot_ma > 0.02) & (cot_ma < 0.55), toi_thieu=10)]

    nhom: list[NhomDo] = []
    for a, b in zip(ranh_gioi, ranh_gioi[1:]):
        so_dong = sum(a + 4 < y < b - 4 for y in khoi)
        o_hk = den[a + 6:b - 5, x0 + 8:x1 - 8]
        co_so = o_hk.size > 0 and int(o_hk.sum()) > 40
        nhom.append(NhomDo(so_dong, co_so))
    return nhom[1:]          # bỏ nhóm đầu = dòng tiêu đề bảng


# ===================== Đối chiếu với kết quả OCR =====================

_DONG_KE_HOACH = re.compile(r"^\s*(\d{0,2})\s*\|\s*(?:KD)?\d{6,8}\s*\|")

KHOP = "khớp"
DA_SUA = "đã tự sửa"
CAN_SOAT = "CẦN SOÁT TAY"
KHONG_CO_BANG = "không có bảng kế hoạch"


def _hop_le(do: list[NhomDo], tong: int) -> list[NhomDo] | None:
    """Kiểm tra chặt phép đo trước khi tin: TOÀN BẢNG phải có đúng `tong` mã học phần,
    mọi nhóm có ít nhất 1 dòng, và chỉ nhóm đầu trang được phép không có số học kỳ."""
    while do and do[-1].so_dong == 0:              # bỏ khoảng trống cuối bảng
        do = do[:-1]
    if not do or sum(d.so_dong for d in do) != tong:
        return None
    if any(d.so_dong == 0 for d in do) or any(not d.co_so for d in do[1:]):
        return None
    return do


def doi_chieu(path: str, so_trang: int, van_ban: str) -> tuple[str, str]:
    """So cách chia học kỳ của OCR (van_ban) với phép đo ảnh.
    Trả về (văn bản đã sửa nếu cần, trạng thái)."""
    dong = van_ban.split("\n")
    vi_tri = [i for i, d in enumerate(dong) if _DONG_KE_HOACH.match(d)]
    if not vi_tri or not any(d.startswith("Học kỳ") for d in dong):
        return van_ban, KHONG_CO_BANG

    nhan = [_DONG_KE_HOACH.match(dong[i]).group(1) for i in vi_tri]
    # nhóm theo OCR: các dòng liên tiếp cùng nhãn học kỳ
    nhom_ocr: list[tuple[str, int]] = []
    for n in nhan:
        if nhom_ocr and nhom_ocr[-1][0] == n:
            nhom_ocr[-1] = (n, nhom_ocr[-1][1] + 1)
        else:
            nhom_ocr.append((n, 1))

    try:
        cac_huong = do_ke_hoach(path, so_trang)
    except Exception:
        cac_huong = []
    if not cac_huong:
        return van_ban, CAN_SOAT + " (không đo được bảng trên ảnh)"
    do = None
    for ket_qua in cac_huong:                        # hướng nào khớp tổng số dòng thì dùng
        do = _hop_le(ket_qua, len(vi_tri))
        if do is not None:
            break
    if do is None:
        return van_ban, CAN_SOAT + f" (số dòng OCR {len(vi_tri)} không khớp số mã đo được trên ảnh)"

    if [s for _, s in nhom_ocr] == [d.so_dong for d in do]:
        return van_ban, KHOP

    # nhãn học kỳ theo thứ tự xuất hiện trong OCR (bỏ nhãn trống)
    so_hk = []
    for n, _ in nhom_ocr:
        if n and n not in so_hk:
            so_hk.append(n)
    nhom_co_so = [d for d in do if d.co_so]
    if len(nhom_co_so) != len(so_hk):
        return van_ban, CAN_SOAT + " (số nhóm học kỳ của OCR khác số nhóm trên ảnh)"
    so = [int(x) for x in so_hk]
    if so != list(range(so[0], so[0] + len(so))):  # học kỳ trên 1 trang phải liên tiếp
        return van_ban, CAN_SOAT + " (số học kỳ OCR không liên tiếp)"

    # chia lại: mỗi nhóm đo được lấy đúng so_dong dòng OCR theo thứ tự
    nhan_moi: list[str] = []
    it = iter(so_hk)
    for d in do:
        hk = next(it) if d.co_so else ""
        nhan_moi += [hk] * d.so_dong
    for i, hk in zip(vi_tri, nhan_moi):
        phan_sau = dong[i].split("|", 1)[1]
        dong[i] = f"{hk} |{phan_sau}" if hk else f"|{phan_sau}"
    return "\n".join(dong), DA_SUA


CHUA_CHAC = "Chưa chắc chắn"


def _ten_hk(nhan: str) -> str:
    return f"học kỳ {nhan}" if nhan else "học kỳ liền trước (trang trước)"


def _ghi_chu(dong: str, noi_dung: str) -> str:
    return f"{dong.rstrip()} | [{CHUA_CHAC}: {noi_dung}]"


def _doi_nhan(dong: str, nhan: str) -> str:
    phan_sau = dong.split("|", 1)[1]
    return f"{nhan} |{phan_sau}" if nhan else f"|{phan_sau}"


def danh_dau_chua_chac(van_ban: str, tranh_chap: set[str] | None = None) -> str:
    """Lùi an toàn cho trang 'CẦN SOÁT TAY': không đoán bừa mà ghi chú cho chatbot.
    - Dòng cuối và dòng đầu ở mỗi ranh giới học kỳ là chỗ OCR hay sai nhất:
      ghi chú '[Chưa chắc chắn: có thể thuộc học kỳ X]' và CHÉP THÊM 1 bản sang
      nhóm bên kia, để hỏi học kỳ nào cũng tìm thấy môn đó (kèm lời cảnh báo).
    - Môn mà các lần OCR đọc học kỳ khác nhau (tranh_chap) cũng được ghi chú."""
    if CHUA_CHAC in van_ban:                      # đã đánh dấu rồi, không làm lần 2
        return van_ban
    tranh_chap = tranh_chap or set()
    dong = van_ban.split("\n")
    vi_tri = [i for i, d in enumerate(dong) if _DONG_KE_HOACH.match(d)]
    if not vi_tri:
        return van_ban
    nhan = {i: _DONG_KE_HOACH.match(dong[i]).group(1) for i in vi_tri}

    def ma(i: int) -> str:
        return re.sub(r"\D", "", dong[i].split("|")[1])

    ghi_chu: dict[int, str] = {}
    chen_sau: dict[int, list[str]] = {}           # dòng i -> các bản chép chèn ngay sau i
    for a, b in zip(vi_tri, vi_tri[1:]):
        if nhan[a] == nhan[b]:
            continue
        # a = dòng cuối nhóm trước, b = dòng đầu nhóm sau
        ghi_chu[a] = f"có thể thuộc {_ten_hk(nhan[b])}"
        ghi_chu[b] = f"có thể thuộc {_ten_hk(nhan[a])}"
        chen_sau[a] = [
            _ghi_chu(_doi_nhan(dong[b], nhan[a]), f"có thể thuộc {_ten_hk(nhan[b])}"),
            _ghi_chu(_doi_nhan(dong[a], nhan[b]), f"có thể thuộc {_ten_hk(nhan[a])}"),
        ]
    for i in vi_tri:
        if i not in ghi_chu and ma(i) in tranh_chap:
            ghi_chu[i] = "các lần đọc ảnh cho học kỳ khác nhau"

    ket_qua = []
    for i, d in enumerate(dong):
        ket_qua.append(_ghi_chu(d, ghi_chu[i]) if i in ghi_chu else d)
        ket_qua += chen_sau.get(i, [])
    return "\n".join(ket_qua)
