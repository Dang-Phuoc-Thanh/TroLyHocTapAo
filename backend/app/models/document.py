from sqlalchemy import Integer,Table,Column,String,ForeignKey,DateTime,Text, func
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class TaiLieu(Base):
    __tablename__="TaiLieu"
    MaTaiLieu=Column("MaTaiLieu",Integer,primary_key=True,index=True,autoincrement=True)
    TenFile=Column("TenFile",String(255),nullable=False)
    DanhMuc=Column("DanhMuc",String(255),nullable=False)
    MaChuongTrinhDaoTao=Column("MaChuongTrinhDaoTao",String(20),ForeignKey("ChuongTrinhDaoTao.MaChuongTrinhDaoTao"),nullable=True)   # NULL = tài liệu áp dụng chung (khóa ngoại bỏ qua NULL)

    DuongDan=Column("DuongDan",String(500),nullable=False)
    SoChunk=Column("SoChunk",Integer,nullable=False,default=0)
    TrangThai=Column("TrangThai",String(50),nullable=False,default="Chờ xử lý")
    GhiChuLoi=Column("GhiChuLoi",Text,nullable=True)
    MaNguoiTaiLen=Column("MaNguoiTaiLen",String(14),ForeignKey("NguoiDung.MaNguoiDung"),nullable=False)
    NgayTao=Column("NgayTao",DateTime,server_default=func.now())

