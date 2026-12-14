import json
from datetime import date, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import TaiLieu, SinhVien, TinNhan, PhienHoiThoai, DanhGiaHeThong

SO_NGAY_BIEU_DO = 14     # số ngày gần nhất hiện trên biểu đồ đường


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
        "tong": sum(theo_trang_thai.values()),
        "san_sang": theo_trang_thai.get("Sẵn sàng", 0),
        "loi": theo_trang_thai.get("Lỗi", 0),
        "tong_chunk": int(tong_chunk),
    }


def thong_ke_sinh_vien(db: Session) -> dict:
    theo_trang_thai = _dem_theo(db, SinhVien.TrangThaiHocTap)
    return {
        "tong": sum(theo_trang_thai.values()),
        "dang_hoc": theo_trang_thai.get("Đang học", 0),
        "nghi_hoc": theo_trang_thai.get("Nghỉ học", 0),
        "bao_luu": theo_trang_thai.get("Bảo lưu", 0),
    }


def thong_ke_tong_cau_hoi(db: Session) -> int:
    return (
        db.query(func.count(TinNhan.MaTinNhan))
        .filter(TinNhan.NguoiGui == "SINHVIEN")
        .scalar()
    )


def thong_ke_chu_de_cau_hoi(db: Session) -> list:
    ds = (
        db.query(PhienHoiThoai.ChuDeHoiThoai, func.count(PhienHoiThoai.MaPhienHoiThoai))
        .group_by(PhienHoiThoai.ChuDeHoiThoai)
        .all()
    )
    return [{"chu_de": chu_de or "Khác", "so_luong": so_luong} for chu_de, so_luong in ds]


def thong_ke_cau_hoi_theo_ngay(db: Session) -> list:
    """Số câu hỏi của sinh viên trong SO_NGAY_BIEU_DO ngày gần nhất (ngày không có câu hỏi = 0)."""
    hom_nay = date.today()
    ngay_dau = hom_nay - timedelta(days=SO_NGAY_BIEU_DO - 1)
    ngay = func.date(TinNhan.ThoiGianGui)
    ket_qua = (
        db.query(ngay, func.count(TinNhan.MaTinNhan))
        .filter(TinNhan.NguoiGui == "SINHVIEN", ngay >= ngay_dau)
        .group_by(ngay)
        .all()
    )
    dem = {str(n): so for n, so in ket_qua}
    ds = []
    for i in range(SO_NGAY_BIEU_DO):
        d = ngay_dau + timedelta(days=i)
        ds.append({"ngay": d.isoformat(), "so_luong": dem.get(d.isoformat(), 0)})
    return ds


def thong_ke_nhom_xu_ly(db: Session) -> list:
    """Đếm câu hỏi theo nhóm xử lý (RAG_LLM, CSDL, CSDL_RAG_LLM) lưu trong NguonNoiDung."""
    ds = (
        db.query(TinNhan.NguonNoiDung)
        .filter(TinNhan.NguoiGui == "SINHVIEN")
        .all()
    )
    dem = {}
    for (nguon,) in ds:
        try:
            nhom = json.loads(nguon).get("nhom") if nguon else None
        except (ValueError, AttributeError):
            nhom = None
        nhom = nhom or "Không rõ"
        dem[nhom] = dem.get(nhom, 0) + 1
    return [{"nhom": nhom, "so_luong": so} for nhom, so in dem.items()]


def thong_ke_danh_gia(db: Session) -> dict:
    """Điểm trung bình và số lượt đánh giá theo từng mức 1-5 sao."""
    tb_trai_nghiem, tb_toc_do, so_luot = db.query(
        func.avg(DanhGiaHeThong.DiemTraiNghiem),
        func.avg(DanhGiaHeThong.DiemTocDoPhanHoi),
        func.count(DanhGiaHeThong.MaDanhGia),
    ).one()

    phan_bo = {sao: {"sao": sao, "trai_nghiem": 0, "toc_do": 0} for sao in range(1, 6)}
    ds = db.query(DanhGiaHeThong.DiemTraiNghiem, DanhGiaHeThong.DiemTocDoPhanHoi).all()
    for trai_nghiem, toc_do in ds:
        if trai_nghiem is not None:
            sao = min(max(round(trai_nghiem), 1), 5)
            phan_bo[sao]["trai_nghiem"] += 1
        if toc_do is not None:
            sao = min(max(round(toc_do), 1), 5)
            phan_bo[sao]["toc_do"] += 1

    return {
        "so_luot": so_luot,
        "diem_trai_nghiem": round(float(tb_trai_nghiem), 2) if tb_trai_nghiem is not None else None,
        "diem_toc_do": round(float(tb_toc_do), 2) if tb_toc_do is not None else None,
        "phan_bo": list(phan_bo.values()),
    }


def tong_hop_thong_ke(db: Session) -> dict:
    return {
        "tai_lieu": thong_ke_tai_lieu(db),
        "sinh_vien": thong_ke_sinh_vien(db),
        "tong_cau_hoi": thong_ke_tong_cau_hoi(db),
        "chu_de_cau_hoi": thong_ke_chu_de_cau_hoi(db),
        "cau_hoi_theo_ngay": thong_ke_cau_hoi_theo_ngay(db),
        "nhom_xu_ly": thong_ke_nhom_xu_ly(db),
        "danh_gia": thong_ke_danh_gia(db),
    }
