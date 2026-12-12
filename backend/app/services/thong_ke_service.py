from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import TaiLieu, SinhVien, TinNhan,PhienHoiThoai
# from app.services.danhgia_service import tong_hop_danh_gia


def _dem_theo(db: Session, cot) -> dict:
    """Đếm số dòng theo từng giá trị của một cột: {giá trị: số lượng}."""
    ket_qua = db.query(cot, func.count()).group_by(cot).all()
    return {gia_tri: so for gia_tri, so in ket_qua}


def thong_ke_tai_lieu(db: Session) -> dict:
    theo_trang_thai = _dem_theo(db, TaiLieu.TrangThai)
    tong_chunk = (
        db.query(func.coalesce(func.sum(TaiLieu.SoChunk), 0))
        .filter(TaiLieu.TrangThai == "Sẵn sàng")
        .scalar()
    )
    return {
        "Tổng": sum(theo_trang_thai.values()),
        "Sẵn sàng": theo_trang_thai.get("Sẵn sàng", 0),
        "Lỗi": theo_trang_thai.get("Lỗi", 0),
        "Tổng chunk": int(tong_chunk),
    }


def thong_ke_sinh_vien(db: Session) -> dict:
    theo_trang_thai = _dem_theo(db, SinhVien.TrangThaiHocTap)
    return {
        "Tổng": sum(theo_trang_thai.values()),
        "Đang học": theo_trang_thai.get("Đang học", 0),
        "Nghỉ học": theo_trang_thai.get("Nghỉ học", 0),
        "Bảo lưu": theo_trang_thai.get("Bảo lưu", 0),
    }


def thong_ke_tong_cau_hoi(db: Session) -> int:
    return (
        db.query(func.count(TinNhan.MaTinNhan))
        .filter(TinNhan.NguoiGui == "SINHVIEN")
        .scalar()
    )


def thong_ke_chu_de_cau_hoi(db: Session) -> list:
    ds=db.query(PhienHoiThoai.ChuDeHoiThoai,func.count(PhienHoiThoai.MaPhienHoiThoai)
                ).group_by(PhienHoiThoai.ChuDeHoiThoai).all()
    return [{"Chủ đề": chu_de, "Số lượng": so_luong} for chu_de, so_luong in ds]

def tong_hop_thong_ke(db: Session) -> dict:
    return {
        "Tài liệu": thong_ke_tai_lieu(db),
        "Sinh viên": thong_ke_sinh_vien(db),
        "Tổng câu hỏi": thong_ke_tong_cau_hoi(db),
        "Chủ đề câu hỏi": thong_ke_chu_de_cau_hoi(db),   
        # "danh_gia": tong_hop_danh_gia(db),
    }