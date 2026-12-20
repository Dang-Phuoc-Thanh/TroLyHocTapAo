import re


def _la_o_chu(o: str) -> bool:
    """Ô chứa chữ và dài hơn 3 ký tự (ví dụ tên môn, tiêu đề mục).
    Ô số như '2', '0' không tính, vì cột tín chỉ trùng nhau là bình thường (2 | 0 | 0 | 2)."""
    return len(o) > 3 and any(c.isalpha() for c in o)


def _bo_o_lap(dong: str) -> str:
    """Một dòng bảng 'a | a | a | b' thành 'a | b'.
    Ô gộp bị OCR chép lại cho mỗi cột nên lặp nhiều lần."""
    if " | " not in dong:
        return dong
    o_moi: list[str] = []
    da_gap: set[str] = set()
    for o in dong.split("|"):
        o = o.strip()
        if not o:
            continue
        if _la_o_chu(o):
            if o in da_gap:
                continue
            da_gap.add(o)
        o_moi.append(o)
    return " | ".join(o_moi)


def clean_text(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\x0c", "\n")
    text = re.sub(r"-\n(?=\w)", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = "\n".join(_bo_o_lap(dong) for dong in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()