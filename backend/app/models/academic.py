from sqlalchemy import Column, Integer, String, Table, Integer, ForeignKey,Float
from sqlalchemy.orm import relationship
from app.core.database import Base
from sqlalchemy.sql import func

class Khoa(Base):
    __tablename__="Khoa"
    MaKhoa=Column("MaKhoa",String(20),primary_key=True, index=True)
    TenKhoa=Column("TenKhoa",String(100),nullable=False)
    nganh_list=relationship("Nganh", back_populates="khoa")

class Nganh(Base):
    __tablename__="Nganh"
    MaNganh=Column("MaNganh",String(20),primary_key=True, index=True)
    TenNganh=Column("TenNganh",String(255),nullable=False)
    MaKhoa=Column("MaKhoa",String(20),ForeignKey("Khoa.MaKhoa"),nullable=False)
    khoa=relationship("Khoa", back_populates="nganh_list")
    lop_sinh_hoat_list=relationship("LopSinhHoat", back_populates="nganh")
    bacdaotao_list=relationship("BacDaoTao", back_populates="nganh")
class BacDaoTao(Base):
    __tablename__="BacDaoTao"
    MaBacDaoTao=Column("MaBacDaoTao",String(10),primary_key=True, index=True)
    TenBacDaoTao=Column("TenBacDaoTao",String(100),nullable=False)
    MaNganh=Column("MaNganh",String(20),ForeignKey("Nganh.MaNganh"),nullable=False)
    ThoiGianDaoTaoDuKien=Column("ThoiGianDaoTaoDuKien",Float,nullable=False)

    chuongtrinhdaotao_list=relationship("ChuongTrinhDaoTao", back_populates="bacdaotao")
    nganh=relationship("Nganh", back_populates="bacdaotao_list")

class ChuongTrinhDaoTao(Base):
    __tablename__="ChuongTrinhDaoTao"
    MaChuongTrinhDaoTao=Column("MaChuongTrinhDaoTao",String(20),primary_key=True, index=True)
    TenChuongTrinhDaoTao=Column("TenChuongTrinhDaoTao",String(255),nullable=False)
    MaBacDaoTao=Column("MaBacDaoTao",String(10),ForeignKey("BacDaoTao.MaBacDaoTao"),nullable=False)
    NamHieuLuc=Column("NamHieuLuc",Integer,nullable=False)
    # NULL = chưa có số liệu chắc chắn -> trợ lý lấy số tín chỉ trong tài liệu (RAG)
    TongTinChiBatBuoc=Column("TongTinChiBatBuoc",Integer,nullable=True)
    TongTinChiTuChonBatBuoc=Column("TongTinChiTuChonBatBuoc",Integer,nullable=True)
    
    bacdaotao=relationship("BacDaoTao", back_populates="chuongtrinhdaotao_list")
    sinh_vien_list=relationship("SinhVien", back_populates="chuong_trinh_dao_tao")
    chuongtrinhdaotao_monhoc_list=relationship("ChuongTrinhDaoTao_MonHoc", back_populates="chuongtrinhdaotao")

class HocVi(Base):
    __tablename__="HocVi"
    MaHocVi=Column("MaHocVi",String(10),primary_key=True, index=True)
    TenHocVi=Column("TenHocVi",String(100),nullable=False)

    giangvien_list=relationship("GiangVien", back_populates="hocvi")

class GiangVien(Base):
    __tablename__="GiangVien"
    MaGiangVien=Column("MaGiangVien",String(14),ForeignKey("NguoiDung.MaNguoiDung"),primary_key=True, index=True)
    TenGiangVien=Column("TenGiangVien",String(255),nullable=False)
    MaHocVi=Column("MaHocVi",String(10),ForeignKey("HocVi.MaHocVi"),nullable=False)
    NgaySinh=Column("NgaySinh",String(10),nullable=False)
    GioiTinh=Column("GioiTinh",String(4),nullable=False)
    SoDienThoai=Column("SoDienThoai",String(10),nullable=False,unique=True)
    Email=Column("Email",String(255),nullable=False,unique=True)
    DiaChiLienHe=Column("DiaChiLienHe",String(255),nullable=True)
    MaNganh=Column("MaNganh",String(20),ForeignKey("Nganh.MaNganh"),nullable=False)
    
    hocvi=relationship("HocVi", back_populates="giangvien_list")
    lop_sinh_hoat_list=relationship("LopSinhHoat", back_populates="giangvien")
    lophocphan_list=relationship("LopHocPhan", back_populates="giangvien")
    nguoi_dung=relationship("NguoiDung", back_populates="giang_vien")