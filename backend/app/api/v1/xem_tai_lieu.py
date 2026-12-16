import fitz  # PyMuPDF
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import TaiLieu
from app.services.tai_lieu_service import duong_dan_that

router = APIRouter(prefix="/tai-lieu", tags=["Xem tài liệu"])


@router.get("/{ma_tai_lieu}/trang/{so_trang}.png")
def anh_trang(ma_tai_lieu: int, so_trang: int, tu_khoa: str | None = None, db: Session = Depends(get_db)):
    tl = db.get(TaiLieu, ma_tai_lieu)
    if tl is None:
        raise HTTPException(404, "Không tìm thấy tài liệu")
    if not tl.DuongDan.lower().endswith(".pdf"):
        raise HTTPException(400, "Chỉ xem được ảnh trang với tài liệu PDF")
    with fitz.open(duong_dan_that(tl.DuongDan)) as pdf:
        if not 1 <= so_trang <= len(pdf):
            raise HTTPException(404, "Không có trang này")
        trang = pdf[so_trang - 1]
        if tu_khoa:  # tô sáng đoạn được trích (nếu tìm thấy đúng chữ)
            for vung in trang.search_for(tu_khoa[:60]):
                trang.add_highlight_annot(vung)
        png = trang.get_pixmap(dpi=110).tobytes("png")
    return Response(content=png, media_type="image/png")