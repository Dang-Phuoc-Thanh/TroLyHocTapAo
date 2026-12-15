from sqlalchemy.orm import Session

from app.models import ChuongTrinhDaoTao


def danh_sach_chuong_trinh(db: Session) -> list[dict]:
    """Danh sách chương trình đào tạo (mới nhất trước).
    Dùng chung cho 2 nơi:
    - API GET /chuong-trinh-dao-tao (ô chọn chương trình ở trang admin tài liệu)
    - chat_service: gửi cho bộ phân loại câu hỏi chọn mã chương trình, và lấy số tín chỉ chính thức."""
    rows = (
        db.query(ChuongTrinhDaoTao)
        .order_by(ChuongTrinhDaoTao.NamHieuLuc.desc(), ChuongTrinhDaoTao.MaChuongTrinhDaoTao)
        .all()
    )
    return [
        {
            "ma_chuong_trinh_dao_tao": r.MaChuongTrinhDaoTao,
            "ten_chuong_trinh_dao_tao": r.TenChuongTrinhDaoTao,
            "ma_bac_dao_tao": r.MaBacDaoTao,
            "nam_hieu_luc": r.NamHieuLuc,
            "tong_tin_chi_bat_buoc": r.TongTinChiBatBuoc,
            "tong_tin_chi_tu_chon_bat_buoc": r.TongTinChiTuChonBatBuoc,
        }
        for r in rows
    ]
