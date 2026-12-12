from sqlalchemy import Column, DateTime, ForeignKey, String, Table, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

# Bảng trung gian NguoiDung_VaiTro
NguoiDung_VaiTro = Table(
    "NguoiDung_VaiTro",
    Base.metadata,
    Column("MaVaiTro", String(10), ForeignKey("VaiTro.MaVaiTro"), primary_key=True),
    Column("MaNguoiDung", String(14), ForeignKey("NguoiDung.MaNguoiDung"), primary_key=True),
)

class VaiTro(Base):
    __tablename__ = "VaiTro"

    MaVaiTro = Column(String(10), primary_key=True, index=True)
    TenVaiTro = Column(String(50), nullable=False)
    GhiChu = Column(String(255), nullable=True)

    nguoi_dung_list = relationship("NguoiDung", secondary=NguoiDung_VaiTro, back_populates="vai_tro_list")

class NguoiDung(Base):
    __tablename__ = "NguoiDung"

    MaNguoiDung = Column(String(14), primary_key=True, index=True)
    MatKhau = Column(String(255), nullable=False)
    TinhTrang = Column(String(255), nullable=True)
    GhiChu = Column(String(255), nullable=True)
    NgayTao = Column(DateTime, server_default=func.now())

    vai_tro_list = relationship("VaiTro", secondary=NguoiDung_VaiTro, back_populates="nguoi_dung_list")
    sinh_vien = relationship("SinhVien", back_populates="nguoi_dung", uselist=False)
    giang_vien = relationship("GiangVien", back_populates="nguoi_dung", uselist=False)