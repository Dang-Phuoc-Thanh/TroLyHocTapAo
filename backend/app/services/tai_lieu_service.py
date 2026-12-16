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
from app.rag.vector_store import dem_doan, delete_document

logger = logging.getLogger(__name__)

# Đường dẫn tuyệt đối tới thư mục backend: chạy uvicorn ở thư mục nào cũng tìm đúng file
THU_MUC_BACKEND=Path(__file__).resolve().parents[2]
THU_MUC=THU_MUC_BACKEND/"storage"/"documents"


def duong_dan_that(duong_dan_luu:str)->Path:
    """CSDL lưu đường dẫn tương đối (storage/documents/...) -> đổi ra đường dẫn tuyệt đối."""
    p=Path(duong_dan_luu)
    return p if p.is_absolute() else THU_MUC_BACKEND/p


def _xoa_file_tren_o_dia(duong_dan_luu:str|None)->int:
    """Xóa file gốc + mọi file OCR cache đi kèm (tên bắt đầu bằng tên file gốc:
    'x.pdf .ocr.txt', 'x.pdf.ocr-page-3.txt'...). Trả về số file đã xóa."""
    if not duong_dan_luu:
        return 0
    goc=duong_dan_that(duong_dan_luu)
    if not goc.parent.is_dir():
        logger.warning("Không thấy thư mục chứa tài liệu: %s",goc.parent)
        return 0
    da_xoa=0
    for f in goc.parent.glob(glob.escape(goc.name)+"*"):
        try:
            f.unlink()
            da_xoa+=1
        except OSError:
            logger.warning("Không xóa được file %s",f)
    return da_xoa


def _con_ton_tai(db:Session,ma_tai_lieu:int)->bool:
    """Hỏi lại CSDL (không dùng bản nhớ tạm) xem tài liệu còn hay đã bị admin xóa."""
    return db.query(TaiLieu.MaTaiLieu).filter(TaiLieu.MaTaiLieu==ma_tai_lieu).first() is not None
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
    # time_ns: 2 lần tải cùng tên file trong cùng 1 giây không ghi đè lên nhau
    duong_dan=THU_MUC / f"{time.time_ns()}_{ten_goc}"
    with open(duong_dan,"wb") as f:
        shutil.copyfileobj(file.file,f)

    tai_lieu=TaiLieu(
        TenFile=ten_goc,
        DanhMuc=danh_muc,
        MaChuongTrinhDaoTao=ma_ctdt,
        # Lưu đường dẫn tương đối với thư mục backend (storage/documents/...)
        DuongDan=duong_dan.relative_to(THU_MUC_BACKEND).as_posix(),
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
        if tl is None:      # admin đã xóa trước khi kịp xử lý
            return
        duong_dan_luu=tl.DuongDan
        tl.TrangThai="Đang xử lý"
        db.commit()
        try:
            ten_ctdt=None
            if tl.MaChuongTrinhDaoTao:
                ctdt=db.get(ChuongTrinhDaoTao,tl.MaChuongTrinhDaoTao)
                ten_ctdt=ctdt.TenChuongTrinhDaoTao if ctdt else None
            ket_qua=index_document(
                tl.MaTaiLieu,tl.TenFile,tl.DanhMuc,str(duong_dan_that(tl.DuongDan)),
                tl.MaChuongTrinhDaoTao,ten_ctdt,
            )
            # Trong lúc embedding mà admin bấm xóa -> dọn các đoạn vừa ghi vào ChromaDB
            if not _con_ton_tai(db,ma_tai_lieu):
                delete_document(ma_tai_lieu)
                _xoa_file_tren_o_dia(duong_dan_luu)
                return
            tl.SoChunk=ket_qua if isinstance(ket_qua,int) else 0
            tl.TrangThai="Sẵn sàng"
            tl.GhiChuLoi=None
        except Exception as e:
            if not _con_ton_tai(db,ma_tai_lieu):   # lỗi vì file đã bị xóa giữa chừng
                delete_document(ma_tai_lieu)
                return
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
    """Xóa tài liệu ở cả 3 nơi: ChromaDB (các đoạn đã embedding), bảng TaiLieu, file trên ổ đĩa (gốc + OCR).
    Xóa được cả khi đang "Đang xử lý" (ví dụ bị kẹt do --reload):
    nếu tác vụ nền còn chạy, run_index tự dọn các đoạn nó ghi sau khi thấy tài liệu đã bị xóa."""
    tl=lay_tai_lieu(db,ma_tai_lieu)

    # 1. Xóa các đoạn trong ChromaDB trước: nếu bước này lỗi thì CSDL vẫn còn để xóa lại
    delete_document(tl.MaTaiLieu)
    con_lai=dem_doan(tl.MaTaiLieu)
    if con_lai:
        raise HTTPException(500,f"Chưa xóa hết dữ liệu embedding (còn {con_lai} đoạn), hãy thử xóa lại")

    # 2. Xóa bản ghi trong CSDL
    duong_dan_luu=tl.DuongDan
    ten_file=tl.TenFile
    db.delete(tl)
    db.commit()

    # 3. Xóa file gốc + các file OCR cache. Lỗi ở bước này chỉ ghi log.
    so_file=_xoa_file_tren_o_dia(duong_dan_luu)

    return {
        "ma_tai_lieu":ma_tai_lieu,
        "ten_file":ten_file,
        "so_file_da_xoa":so_file,
        "thong_bao":f"Đã xóa tài liệu, dữ liệu embedding và {so_file} file trên ổ đĩa",
    }

        
    

