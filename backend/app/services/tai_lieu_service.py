import glob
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
from app.rag.loader import DUOI_HO_TRO
from app.rag.vector_store import delete_document

logger = logging.getLogger(__name__)

THU_MUC=Path("storage/documents/")
DANH_MUC_HOP_LE = ("Quy chế", "Quy định", "Chương trình đào tạo", "Khác")
DANH_MUC_CTDT = "Chương trình đào tạo"


def _kiem_tra_nhan(db: Session, danh_muc: str, ma_ctdt: str | None) -> str | None:
    """Trả về mã chương trình đào tạo sẽ lưu cho tài liệu.
    - Chương trình đào tạo: bắt buộc có mã, và mã phải tồn tại trong CSDL.
    - Quy chế / Quy định / Khác: luôn dùng chung (None). Không đoán gì từ tên file,
      vì tên file quy chế, quy định không theo quy tắc đặt tên của chương trình đào tạo."""
    if danh_muc not in DANH_MUC_HOP_LE:
        raise HTTPException(400, "Danh mục không hợp lệ")
    if danh_muc != DANH_MUC_CTDT:
        return None
    ma_ctdt = (ma_ctdt or "").strip()
    if not ma_ctdt:
        raise HTTPException(400, "Tài liệu chương trình đào tạo phải chọn mã chương trình")
    if db.get(ChuongTrinhDaoTao, ma_ctdt) is None:
        raise HTTPException(400, f"Không có chương trình đào tạo {ma_ctdt}")
    return ma_ctdt


def luu_tai_lieu(db:Session,file:UploadFile,danh_muc:str,user,ma_chuong_trinh_dao_tao:str|None=None)->TaiLieu:
    # Lưu file vào thư mục lưu trữ và tạo bản ghi trong csdl mà chưa tạo index
    ten_goc=Path(file.filename or "").name
    if not ten_goc.lower().endswith(DUOI_HO_TRO):
        raise HTTPException(400, "Chỉ nhận file PDF hoặc Word (.docx)")
    # Kiểm tra nhãn TRƯỚC khi ghi file, để nhãn sai thì không để lại file rác
    ma_ctdt = _kiem_tra_nhan(db, danh_muc, ma_chuong_trinh_dao_tao)
    THU_MUC.mkdir(parents=True,exist_ok=True)
    duong_dan=THU_MUC / f"{int(time.time())}_{ten_goc}"
    with open(duong_dan,"wb") as f:
        shutil.copyfileobj(file.file,f)

    tai_lieu=TaiLieu(
        TenFile=ten_goc,
        DanhMuc=danh_muc,
        MaChuongTrinhDaoTao=ma_ctdt,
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


def xoa_tai_lieu(db:Session,ma_tai_lieu:int)->dict:
    """Xóa tài liệu ở cả 3 nơi: ChromaDB (các đoạn đã embedding), bảng TaiLieu, file trên ổ đĩa."""
    tl=lay_tai_lieu(db,ma_tai_lieu)
    if tl.TrangThai=="Đang xử lý":
        # Đang index mà xóa thì tác vụ nền sẽ ghi các đoạn vào ChromaDB lại sau khi xóa
        raise HTTPException(409,"Tài liệu đang được xử lý, vui lòng đợi xử lý xong rồi xóa")

    # 1. Xóa các đoạn trong ChromaDB trước: nếu bước này lỗi thì CSDL vẫn còn để xóa lại
    delete_document(tl.MaTaiLieu)

    # 2. Xóa bản ghi trong CSDL
    duong_dan=Path(tl.DuongDan) if tl.DuongDan else None
    ten_file=tl.TenFile
    db.delete(tl)
    db.commit()

    # 3. Xóa file gốc + các file OCR cache (tên bắt đầu bằng tên file gốc).
    #    Lỗi ở bước này không làm hỏng việc xóa, chỉ ghi log.
    if duong_dan is not None and duong_dan.parent.is_dir():
        for f in duong_dan.parent.glob(glob.escape(duong_dan.name)+"*"):
            try:
                f.unlink()
            except OSError:
                logger.warning("Không xóa được file %s",f)

    return {"ma_tai_lieu":ma_tai_lieu,"ten_file":ten_file,"thong_bao":"Đã xóa tài liệu"}

        
    

