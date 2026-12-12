from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class LopSinhHoat(Base):
    __tablename__ = "LopSinhHoat"

    MaLopSinhHoat = Column("MaLopSinhHoat", String(20), primary_key=True, index=True)
    MaNganh = Column("MaNganh", String(20), ForeignKey("Nganh.MaNganh"), nullable=False)
    MaGiangVien = Column(
        "MaGiangVien", String(14), ForeignKey("GiangVien.MaGiangVien"), nullable=False
    )
    TenLopSinhHoat = Column("TenLopSinhHoat", String(255), nullable=False)
    TongSoSinhVien = Column("TongSoSinhVien", Integer, nullable=True)

    nganh = relationship("Nganh", back_populates="lop_sinh_hoat_list")
    giangvien = relationship("GiangVien", back_populates="lop_sinh_hoat_list")
    sinh_vien_list = relationship("SinhVien", back_populates="lop_sinh_hoat")


class SinhVien(Base):
    __tablename__ = "SinhVien"

    MaSinhVien = Column(
        "MaSinhVien",
        String(14),
        ForeignKey("NguoiDung.MaNguoiDung"),
        primary_key=True,
        index=True,
    )
    TenSinhVien = Column("TenSinhVien", String(255), nullable=False)
    NgaySinh = Column("NgaySinh", Date, nullable=True)
    GioiTinh = Column("GioiTinh", String(4), nullable=False)
    DiaChiLienHe = Column("DiaChiLienHe", String(255), nullable=True)
    Email = Column("Email", String(255), nullable=False, unique=True)
    SoDienThoai = Column("SoDienThoai", String(10), nullable=False, unique=True)
    KhoaHoc = Column("KhoaHoc", String(255), nullable=False)
    TrangThaiHocTap = Column(
        "TrangThaiHocTap", String(255), nullable=False, default="Đang học"
    )
    MaLopSinhHoat = Column(
        "MaLopSinhHoat",
        String(20),
        ForeignKey("LopSinhHoat.MaLopSinhHoat"),
        nullable=False,
    )
    MaChuongTrinhDaoTao = Column(
        "MaChuongTrinhDaoTao",
        String(20),
        ForeignKey("ChuongTrinhDaoTao.MaChuongTrinhDaoTao"),
        nullable=False,
    )

    nguoi_dung = relationship("NguoiDung", back_populates="sinh_vien")
    lop_sinh_hoat = relationship("LopSinhHoat", back_populates="sinh_vien_list")
    chuong_trinh_dao_tao = relationship(
        "ChuongTrinhDaoTao", back_populates="sinh_vien_list"
    )

    sinh_vien_lhp_list = relationship("SinhVien_LopHocPhan", back_populates="sinh_vien")
    sinh_vien_chuc_vu_list = relationship("SinhVien_ChucVu", back_populates="sinh_vien")
    phien_hoi_thoai_list = relationship("PhienHoiThoai", back_populates="sinh_vien")
    danh_gia_list = relationship("DanhGiaHeThong", back_populates="sinh_vien")


class SinhVien_LopHocPhan(Base):
    __tablename__ = "SinhVien_LopHocPhan"

    MaSinhVien = Column(
        "MaSinhVien",
        String(14),
        ForeignKey("SinhVien.MaSinhVien"),
        primary_key=True,
        index=True,
    )
    MaLopHocPhan = Column(
        "MaLopHocPhan",
        String(20),
        ForeignKey("LopHocPhan.MaLopHocPhan"),
        primary_key=True,
        index=True,
    )
    DiemSo = Column("DiemSo", Float, nullable=True)
    DiemChu = Column("DiemChu", String(2), nullable=True)
    TinhTrangQuaMon = Column("TinhTrangQuaMon", String(100), nullable=True)
    GhiChu = Column("GhiChu", String(255), nullable=True)

    sinh_vien = relationship("SinhVien", back_populates="sinh_vien_lhp_list")
    lop_hoc_phan = relationship("LopHocPhan", back_populates="sinh_vien_lhp_list")


class ChucVu(Base):
    __tablename__ = "ChucVu"

    MaChucVu = Column("MaChucVu", String(10), primary_key=True, index=True)
    TenChucVu = Column("TenChucVu", String(50), nullable=False)

    sinh_vien_chuc_vu_list = relationship("SinhVien_ChucVu", back_populates="chuc_vu")


class SinhVien_ChucVu(Base):
    __tablename__ = "SinhVien_ChucVu"

    MaSinhVien = Column(
        "MaSinhVien",
        String(14),
        ForeignKey("SinhVien.MaSinhVien"),
        primary_key=True,
        index=True,
    )
    MaChucVu = Column(
        "MaChucVu",
        String(10),
        ForeignKey("ChucVu.MaChucVu"),
        primary_key=True,
        index=True,
    )
    MaHocKy = Column(
        "MaHocKy",
        String(20),
        ForeignKey("HocKy.MaHocKy"),
        primary_key=True,
        nullable=False,
    )

    chuc_vu = relationship("ChucVu", back_populates="sinh_vien_chuc_vu_list")
    sinh_vien = relationship("SinhVien", back_populates="sinh_vien_chuc_vu_list")
    hocky = relationship("HocKy", back_populates="sinhvien_chuc_vu_list")
