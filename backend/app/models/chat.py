from sqlalchemy import Column, Integer, String,Table, ForeignKey, DateTime, Float,Text
from sqlalchemy.orm import relationship
from app.core.database import Base
from sqlalchemy.sql import func

class PhienHoiThoai(Base):
    __tablename__="PhienHoiThoai"
    MaPhienHoiThoai=Column("MaPhienHoiThoai",Integer,primary_key=True, index=True,autoincrement=True)
    MaSinhVien=Column("MaSinhVien",String(14),ForeignKey("SinhVien.MaSinhVien"),nullable=False)
    ChuDeHoiThoai=Column("ChuDeHoiThoai",String(255),nullable=True)
    ThoiGianTao=Column("ThoiGianTao",DateTime(timezone=True),server_default=func.now())
    sinh_vien=relationship("SinhVien", back_populates="phien_hoi_thoai_list")
    tin_nhan_list=relationship("TinNhan", back_populates="phien_hoi_thoai", cascade="all, delete-orphan") 

class TinNhan(Base):
    __tablename__="TinNhan"
    MaTinNhan=Column("MaTinNhan",Integer,primary_key=True, index=True,autoincrement=True)
    MaPhienHoiThoai=Column("MaPhienHoiThoai",Integer,ForeignKey("PhienHoiThoai.MaPhienHoiThoai"),nullable=False)
    NguoiGui=Column("NguoiGui",String(100),nullable=False)
    NoiDung=Column("NoiDung",Text,nullable=False)
    ThoiGianGui=Column("ThoiGianGui",DateTime(timezone=True),server_default=func.now())
    NguonNoiDung=Column("NguonNoiDung",Text,nullable=True)

    phien_hoi_thoai=relationship("PhienHoiThoai", back_populates="tin_nhan_list")

class DanhGiaHeThong(Base):
    __tablename__="DanhGiaHeThong"
    MaDanhGia=Column("MaDanhGia",Integer,primary_key=True, index=True,autoincrement=True)
    MaSinhVien=Column("MaSinhVien",String(14),ForeignKey("SinhVien.MaSinhVien"),nullable=False)
    DiemTraiNghiem=Column("DiemTraiNghiem",Float,nullable=True)
    DiemTocDoPhanHoi=Column("DiemTocDoPhanHoi",Float,nullable=True)
    NoiDungGopY=Column("NoiDungGopY",Text,nullable=True)
    ThoiGianDanhGia=Column("ThoiGianDanhGia",DateTime(timezone=True),server_default=func.now())

    sinh_vien=relationship("SinhVien", back_populates="danh_gia_list")