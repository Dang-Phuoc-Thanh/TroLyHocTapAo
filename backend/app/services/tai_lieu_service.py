import logging
import shutil
import time
from pathlib import Path
from fastapi import UploadFile,HTTPException
from sqlalchemy.orm import Session
from app.models import TaiLieu, ChuongTrinhDaoTao
from app.core.database import SessionLocal
from app.schemas.tai_lieu import TaiLieuOutput
from app.rag.indexer import index_document


logger = logging.getLogger(__name__)

THU_MUC=Path("storage/documents/")
def luu_tai_lieu(db:Session,file:UploadFile,danh_muc:str,user,ma_chuong_trinh_dao_tao:str|None=None)->TaiLieu:
    # Lưu file vào thư mục lưu trữ và tạo bản ghi trong csdl mà chưa tạo index 
    ten_goc=Path(file.filename or "").name
    if not ten_goc.lower().endswith(".pdf"):
        raise HTTPException(400,"Chỉ nhận file pdf")
    THU_MUC.mkdir(parents=True,exist_ok=True)
    duong_dan=THU_MUC / f"{int(time.time())}_{ten_goc}"
    with open(duong_dan,"wb") as f:
        shutil.copyfileobj(file.file,f)

    tai_lieu=TaiLieu(
        TenFile=ten_goc,
        DanhMuc=danh_muc,
        MaChuongTrinhDaoTao=(ma_chuong_trinh_dao_tao or "").strip() or None,
        DuongDan=str(duong_dan).replace("\\","/"),
        MaNguoiTaiLen=user.MaNguoiDung
    )
    db.add(tai_lieu)
    db.commit()
    db.refresh(tai_lieu)
    return tai_lieu

def run_index(ma_tai_lieu:int):
    db=SessionLocal()
    try:
        tl=db.get(TaiLieu,ma_tai_lieu)
        tl.TrangThai="Đang xử lý"
        db.commit()
        try:
            ten_ctdt=None
            if tl.MaChuongTrinhDaoTao:
                ctdt=db.get(ChuongTrinhDaoTao,tl.MaChuongTrinhDaoTao)
                ten_ctdt=ctdt.TenChuongTrinhDaoTao if ctdt else None
            ket_qua=index_document(
                tl.MaTaiLieu,tl.TenFile,tl.DanhMuc,tl.DuongDan,
                tl.MaChuongTrinhDaoTao,ten_ctdt,
            )
            tl.SoChunk=ket_qua if isinstance(ket_qua,int) else 0
            tl.TrangThai="Sẵn sàng"
            tl.GhiChuLoi=None
        except Exception as e:
            logger.exception(
                "Failed to index document id=%s filename=%s",
                tl.MaTaiLieu,
                tl.TenFile,
            )
            db.rollback()
            tl.TrangThai="Lỗi"
            tl.GhiChuLoi=str(e)[:2000]
        db.commit()
    finally:
        db.close()
        
def danh_sach_tai_lieu(db:Session,danh_muc:str|None=None,trang_thai:str|None=None):
    danh_sach=db.query(TaiLieu)
    if danh_muc:
        danh_sach=danh_sach.filter(TaiLieu.DanhMuc==danh_muc)
    if trang_thai:
        danh_sach=danh_sach.filter(TaiLieu.TrangThai==trang_thai)
    ds=danh_sach.order_by(TaiLieu.MaTaiLieu.desc()).all()
    return ds
def lay_tai_lieu(db:Session,ma_tai_lieu:int)->TaiLieu:
    tl=db.get(TaiLieu,ma_tai_lieu)
    if not tl:
        raise HTTPException(404,"Không tìm thấy tài liệu")
    return tl

        
    

