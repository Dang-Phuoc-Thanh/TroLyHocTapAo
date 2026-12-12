from sqlalchemy import Column, Integer, String,Table, Date, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.core.database import Base
from sqlalchemy.sql import func

class LoaiMonHoc(Base):
    __tablename__="LoaiMonHoc"
    MaLoaiMonHoc=Column("MaLoaiMonHoc",String(20),primary_key=True, index=True)
    TenLoaiMonHoc=Column("TenLoaiMonHoc",String(100),nullable=False)

    monhoc_list=relationship("MonHoc", back_populates="loaimonhoc")
class MonHoc(Base):
    __tablename__ = "MonHoc"
    MaMonHoc = Column("MaMonHoc", String(20), primary_key=True, index=True)
    TenMonHoc = Column("TenMonHoc", String(255), nullable=False)
    MaLoaiMonHoc = Column("MaLoaiMonHoc", String(20), ForeignKey("LoaiMonHoc.MaLoaiMonHoc"), nullable=False)
    SoTinChi = Column("SoTinChi", Integer, nullable=False)
 
    loaimonhoc = relationship("LoaiMonHoc", back_populates="monhoc_list")
    chuongtrinhdaotao_monhoc_list = relationship("ChuongTrinhDaoTao_MonHoc", back_populates="monhoc")
    lophocphan_list = relationship("LopHocPhan", back_populates="monhoc")
    
    dieu_kien_list = relationship("DieuKienMonHoc", foreign_keys="[DieuKienMonHoc.MaMonHoc]", back_populates="monhoc")
    monhocdieukien_list = relationship("DieuKienMonHoc", foreign_keys="[DieuKienMonHoc.MaMonHocDieuKien]", back_populates="monhocdieukien")


class DieuKienMonHoc(Base):
    __tablename__ = "DieuKienMonHoc"
    MaMonHoc = Column("MaMonHoc", String(20), ForeignKey("MonHoc.MaMonHoc"), primary_key=True, index=True)
    MaMonHocDieuKien = Column("MaMonHocDieuKien", String(20), ForeignKey("MonHoc.MaMonHoc"), primary_key=True, index=True) # Đã sửa thành MonHoc.MaMonHoc
    LoaiDieuKien = Column("LoaiDieuKien", String(100), nullable=False)
    
    monhoc = relationship("MonHoc", foreign_keys=[MaMonHoc], back_populates="dieu_kien_list")
    monhocdieukien = relationship("MonHoc", foreign_keys=[MaMonHocDieuKien], back_populates="monhocdieukien_list")

class ChuongTrinhDaoTao_MonHoc(Base):
    __tablename__ = "ChuongTrinhDaoTao_MonHoc"
    MaChuongTrinhDaoTao = Column("MaChuongTrinhDaoTao", String(20), ForeignKey("ChuongTrinhDaoTao.MaChuongTrinhDaoTao"), primary_key=True, index=True)
    MaMonHoc = Column("MaMonHoc", String(20), ForeignKey("MonHoc.MaMonHoc"), primary_key=True, index=True)
    HocKyDeXuat = Column("HocKyDeXuat", Integer, nullable=False)
    MaLoaiHocPhan = Column("MaLoaiHocPhan", String(10), ForeignKey("LoaiNhomHocPhan.MaLoaiHocPhan"), nullable=False)
    
    chuongtrinhdaotao = relationship("ChuongTrinhDaoTao", back_populates="chuongtrinhdaotao_monhoc_list")
    monhoc = relationship("MonHoc", back_populates="chuongtrinhdaotao_monhoc_list")
    loainhomhocphan = relationship("LoaiNhomHocPhan", back_populates="chuongtrinhdaotao_monhoc_list")


class LoaiNhomHocPhan(Base):
    __tablename__ = "LoaiNhomHocPhan"
    MaLoaiHocPhan = Column("MaLoaiHocPhan", String(10), primary_key=True, index=True)
    TenLoaiHocPhan = Column("TenLoaiHocPhan", String(100), nullable=False)
    
    chuongtrinhdaotao_monhoc_list = relationship("ChuongTrinhDaoTao_MonHoc", back_populates="loainhomhocphan")


class HocKy(Base):
    __tablename__="HocKy"
    MaHocKy=Column("MaHocKy",String(20),primary_key=True, index=True)
    TenHocKy=Column("TenHocKy",String(100),nullable=False)
    NgayBatDau=Column("NgayBatDau",Date,nullable=False)
    NgayKetThuc=Column("NgayKetThuc",Date,nullable=False)
    NamHoc=Column("NamHoc",String(20),nullable=False)
    lophocphan_list=relationship("LopHocPhan", back_populates="hocky")
    sinhvien_chuc_vu_list=relationship("SinhVien_ChucVu", back_populates="hocky")

class LopHocPhan(Base):
    __tablename__="LopHocPhan"
    MaLopHocPhan=Column("MaLopHocPhan",String(20),primary_key=True, index=True)
    MaMonHoc=Column("MaMonHoc",String(20),ForeignKey("MonHoc.MaMonHoc"),nullable=False)
    MaGiangVien=Column("MaGiangVien",String(14),ForeignKey("GiangVien.MaGiangVien"),nullable=False)
    MaHocKy=Column("MaHocKy",String(20),ForeignKey("HocKy.MaHocKy"),nullable=False)
    TietBatDau=Column("TietBatDau",Integer,nullable=False)
    TietKetThuc=Column("TietKetThuc",Integer,nullable=False)
    Thu=Column("Thu",String(50),nullable=False)
    PhongHoc=Column("PhongHoc",String(20),nullable=False)
    TongSoSinhVien=Column("TongSoSinhVien",Integer,nullable=True)
    TenLopHocPhan=Column("TenLopHocPhan",String(100),nullable=False)
    SoLuongToiDaDangKy=Column("SoLuongToiDaDangKy",Integer,nullable=False)
    
    monhoc=relationship("MonHoc", back_populates="lophocphan_list")
    giangvien=relationship("GiangVien", back_populates="lophocphan_list")
    hocky=relationship("HocKy", back_populates="lophocphan_list")
    sinh_vien_lhp_list=relationship("SinhVien_LopHocPhan", back_populates="lop_hoc_phan")