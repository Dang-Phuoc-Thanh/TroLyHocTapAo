"""Kiểm tra chéo bảng KẾ HOẠCH ĐÀO TẠO với bảng DANH MỤC HỌC PHẦN trong cùng 1 tài liệu.

Một CTĐT liệt kê mỗi môn ít nhất 2 lần: ở danh mục (mục 2.1-2.3, ma trận chuẩn đầu ra)
và ở kế hoạch đào tạo (mục 2.4). OCR hiếm khi đọc sai CẢ HAI chỗ giống nhau, nên:
  - Mã ở kế hoạch không có trong danh mục, nhưng TÊN môn trùng đúng 1 môn trong danh mục
    -> OCR đọc sai mã, tự thay bằng mã trong danh mục.
  - Mã có trong danh mục nhưng tên khác hẳn, và tên trùng đúng 1 môn khác -> cũng tự thay.
  - Còn lại (không tìm được môn tương ứng, mã bị lặp) -> chỉ cảnh báo, không đoán.
"""
import re
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher

from app.rag.do_bang import CHUA_CHAC, _DONG_KE_HOACH

_O_MA = re.compile(r"^(?:KD)?\d{7}$")
NGUONG_TEN = 0.9          # 2 tên giống nhau >= 90% coi như cùng 1 môn


def _khoa(ma: str) -> str:
    return re.sub(r"\D", "", ma)


def _chuan_ten(ten: str) -> str:
    """'Thực hành  Lập trình mạng.' -> 'thực hành lập trình mạng'"""
    ten = unicodedata.normalize("NFC", ten).lower()
    ten = re.sub(r"[^\w\s]", " ", ten)
    return re.sub(r"\s+", " ", ten).strip()


def _co_chu(o: str) -> bool:
    return bool(re.search(r"[^\W\d_]", o)) and len(o.strip()) > 2


def _giong(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


_DAU_BANG_KE_HOACH = re.compile(r"^\s*Học\s*kỳ\s*\|.*Mã", re.IGNORECASE)
_DAU_BANG_KHAC = re.compile(r"Mã\s*(?:HP|học\s*phần)", re.IGNORECASE)
_TIEU_DE_MUC = re.compile(r"^\s*[#*]*\s*(?:\d+\.)+\d*\.?\s+[^\d\s|]")


def _vung_ke_hoach(pages: list[tuple[int, str]]) -> set[tuple[int, int]]:
    """Các (chỉ số trang, chỉ số dòng) là dòng của BẢNG KẾ HOẠCH ĐÀO TẠO.
    Vùng bắt đầu ở dòng tiêu đề 'Học kỳ | Mã HP ...', kéo sang các trang sau,
    và kết thúc khi gặp tiêu đề mục mới hoặc tiêu đề của 1 bảng khác."""
    vung: set[tuple[int, int]] = set()
    trong_bang = False
    for p, (_, van_ban) in enumerate(pages):
        for i, dong in enumerate(van_ban.split("\n")):
            if _DAU_BANG_KE_HOACH.match(dong):
                trong_bang = True
            elif "|" not in dong and _TIEU_DE_MUC.match(dong):
                trong_bang = False
            elif _DAU_BANG_KHAC.search(dong) and not _DONG_KE_HOACH.match(dong):
                trong_bang = False
            elif trong_bang and _DONG_KE_HOACH.match(dong):
                vung.add((p, i))
    return vung


def _danh_muc(pages: list[tuple[int, str]], vung: set[tuple[int, int]]) -> dict[str, set[str]]:
    """Mã (chỉ chữ số) -> các tên môn đi cùng nó ở những bảng KHÔNG phải kế hoạch."""
    ket_qua: dict[str, set[str]] = defaultdict(set)
    for p, (_, van_ban) in enumerate(pages):
        for i, dong in enumerate(van_ban.split("\n")):
            if "|" not in dong or (p, i) in vung:
                continue
            o = [x.strip() for x in dong.split("|")]
            for j, x in enumerate(o):
                if not _O_MA.match(x):
                    continue
                # danh mục: STT | mã | tên ...   ma trận CĐR: STT | tên | mã ...
                ben = [o[k] for k in (j + 1, j - 1) if 0 <= k < len(o) and _co_chu(o[k])]
                if ben:
                    ket_qua[_khoa(x)].add(_chuan_ten(ben[0]))
    return ket_qua


def _tim_theo_ten(ten: str, danh_muc: dict[str, set[str]]) -> str | None:
    """Mã duy nhất trong danh mục có tên giống ten; nhiều mã hoặc không có -> None."""
    khop = {ma for ma, cac_ten in danh_muc.items() if ten in cac_ten}     # trùng tuyệt đối
    if len(khop) == 1:
        return khop.pop()
    khop = {ma for ma, cac_ten in danh_muc.items()
            if any(_giong(ten, t) >= NGUONG_TEN for t in cac_ten)}
    return khop.pop() if len(khop) == 1 else None


def kiem_tra_cheo(pages: list[tuple[int, str]]) -> tuple[list[tuple[int, str]], list[str]]:
    """Trả về (các trang đã tự sửa mã, danh sách cảnh báo).
    Tài liệu không có bảng kế hoạch hoặc không có danh mục thì trả nguyên."""
    vung = _vung_ke_hoach(pages)
    danh_muc = _danh_muc(pages, vung)
    if not vung or not danh_muc:
        return pages, []

    canh_bao: list[str] = []
    trang_moi: list[tuple[int, str]] = []
    dem_ma: Counter = Counter()
    noi_xuat_hien: dict[str, list[int]] = defaultdict(list)

    for p, (so_trang, van_ban) in enumerate(pages):
        dong = van_ban.split("\n")
        for i, d in enumerate(dong):
            if (p, i) not in vung:
                continue
            o = d.split("|")
            if len(o) < 3:
                continue
            ma_ocr = o[1].strip()
            ten = _chuan_ten(o[2])
            k = _khoa(ma_ocr)
            dung_ten = any(_giong(ten, t) >= NGUONG_TEN for t in danh_muc.get(k, ()))

            if k not in danh_muc or not dung_ten:
                ma_dung = _tim_theo_ten(ten, danh_muc)
                if ma_dung and ma_dung != k:
                    tien_to = "KD" if ma_ocr.startswith("KD") else ""
                    o[1] = f" {tien_to}{ma_dung} "
                    dong[i] = "|".join(o)
                    canh_bao.append(
                        f"Trang {so_trang}: tự sửa mã {ma_ocr} -> {tien_to}{ma_dung} ({o[2].strip()})")
                    k = ma_dung
                elif k not in danh_muc:
                    canh_bao.append(
                        f"Trang {so_trang}: mã {ma_ocr} ({o[2].strip()}) không có trong danh mục học phần")

            if CHUA_CHAC not in d:          # bản chép của dòng chưa chắc chắn không tính là lặp
                dem_ma[k] += 1
                noi_xuat_hien[k].append(so_trang)
        trang_moi.append((so_trang, "\n".join(dong)))

    for k, so_lan in dem_ma.items():
        if so_lan > 1:
            canh_bao.append(f"Mã {k} xuất hiện {so_lan} lần trong kế hoạch (trang {noi_xuat_hien[k]})")
    return trang_moi, canh_bao
