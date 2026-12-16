from datetime import datetime

from sqlalchemy.orm import Session

from app.models.academic import ChuongTrinhDaoTao, GiangVien
from app.models.course import ChuongTrinhDaoTao_MonHoc, HocKy, LopHocPhan, MonHoc
from app.models.student import SinhVien, SinhVien_LopHocPhan

# Thang điểm 4. Điểm chữ nào không có trong bảng này thì không tính vào GPA.
DIEM_HE_4 = {"A": 4.0, "B+": 3.5, "B": 3.0, "C+": 2.5, "C": 2.0, "D+": 1.5, "D": 1.0, "F": 0.0}


def _qua_mon(diem_chu: str | None) -> bool:
    """Đã qua môn: có điểm chữ và không phải F."""
    return diem_chu is not None and diem_chu != "F"


def _ket_qua_hoc_tap(db: Session, ma_sinh_vien: str):
    """Mỗi phần tử là bộ 4: (SinhVien_LopHocPhan, LopHocPhan, MonHoc, HocKy) - đúng thứ tự trong query."""
    return (
        db.query(SinhVien_LopHocPhan, LopHocPhan, MonHoc, HocKy)
        .join(LopHocPhan, SinhVien_LopHocPhan.MaLopHocPhan == LopHocPhan.MaLopHocPhan)
        .join(MonHoc, LopHocPhan.MaMonHoc == MonHoc.MaMonHoc)
        .join(HocKy, LopHocPhan.MaHocKy == HocKy.MaHocKy)
        .filter(SinhVien_LopHocPhan.MaSinhVien == ma_sinh_vien)
        .order_by(HocKy.NgayBatDau, MonHoc.MaMonHoc)
        .all()
    )


def _thong_tin_ca_nhan(sv: SinhVien) -> str:
    ctdt = sv.chuong_trinh_dao_tao
    lop = sv.lop_sinh_hoat
    ngay_sinh = sv.NgaySinh.strftime("%d/%m/%Y") if sv.NgaySinh else "chưa có"
    return (
        "THÔNG TIN SINH VIÊN:\n"
        f"Mã sinh viên: {sv.MaSinhVien}\n"
        f"Họ và tên: {sv.TenSinhVien}\n"
        f"Ngày sinh: {ngay_sinh}\n"
        f"Giới tính: {sv.GioiTinh}\n"
        f"Email: {sv.Email}\n"
        f"Khóa học: {sv.KhoaHoc}\n"
        f"Tình trạng học tập: {sv.TrangThaiHocTap}\n"
        f"Lớp sinh hoạt: {lop.TenLopSinhHoat if lop else 'chưa có'}\n"
        f"Chương trình đào tạo: {ctdt.TenChuongTrinhDaoTao if ctdt else 'chưa có'}"
    )


def _bang_diem(ket_qua) -> str:
    if not ket_qua:
        return "BẢNG ĐIỂM: không có kết quả học tập"
    dong = []
    for sv_lhp, lhp, mh, hk in ket_qua:
        if sv_lhp.DiemSo is None:
            diem = "chưa có điểm"
        else:
            diem = f"{sv_lhp.DiemSo} ({sv_lhp.DiemChu})"
        dong.append(
            f"- {hk.TenHocKy} | {mh.MaMonHoc} {mh.TenMonHoc} ({mh.SoTinChi} TC) | "
            f"điểm: {diem} | {sv_lhp.TinhTrangQuaMon or sv_lhp.GhiChu or ''}"
        )
    return "BẢNG ĐIỂM:\n" + "\n".join(dong)


def _tong_ket_mon(db: Session, sv: SinhVien, ket_qua) -> str:
    # Gom theo môn: nếu học lại thì lấy lần điểm cao nhất
    da_qua_mon: dict[str, int] = {}      # mã môn -> số tín chỉ (môn đã qua)
    tot_nhat: dict[str, tuple[float, int]] = {}   # mã môn -> (điểm hệ 4 cao nhất, tín chỉ)
    dang_hoc: set[str] = set()           # môn chưa có điểm chữ

    for sv_lhp, lhp, mh, hk in ket_qua:
        if sv_lhp.DiemChu is None:
            dang_hoc.add(mh.MaMonHoc)
            continue
        if _qua_mon(sv_lhp.DiemChu):
            da_qua_mon[mh.MaMonHoc] = mh.SoTinChi
        if sv_lhp.DiemChu in DIEM_HE_4:
            diem4 = DIEM_HE_4[sv_lhp.DiemChu]
            cu = tot_nhat.get(mh.MaMonHoc)
            if cu is None or diem4 > cu[0]:
                tot_nhat[mh.MaMonHoc] = (diem4, mh.SoTinChi)

    tin_chi_tich_luy = sum(da_qua_mon.values())
    tong_diem = sum(d * tc for d, tc in tot_nhat.values())
    tong_tin_chi = sum(tc for _, tc in tot_nhat.values())
    gpa = round(tong_diem / tong_tin_chi, 2) if tong_tin_chi else None

    dong = [
        "TỔNG KẾT HỌC TẬP:",
        f"Số tín chỉ đã tích lũy: {tin_chi_tich_luy}",
        f"GPA (thang 4): {gpa if gpa is not None else 'chưa có'}",
    ]

    ctdt = db.get(ChuongTrinhDaoTao, sv.MaChuongTrinhDaoTao)
    # NULL = chương trình chưa có số liệu trong CSDL -> không tính "còn thiếu"
    if ctdt and ctdt.TongTinChiBatBuoc is not None and ctdt.TongTinChiTuChonBatBuoc is not None:
        yeu_cau = ctdt.TongTinChiBatBuoc + ctdt.TongTinChiTuChonBatBuoc
        dong += [
            f"Tín chỉ bắt buộc của chương trình: {ctdt.TongTinChiBatBuoc}",
            f"Tín chỉ tự chọn bắt buộc của chương trình: {ctdt.TongTinChiTuChonBatBuoc}",
            f"Tổng tín chỉ yêu cầu của chương trình: {yeu_cau}",
            f"Tín chỉ còn thiếu để tốt nghiệp: {max(0, yeu_cau - tin_chi_tich_luy)}",
        ]

    # Các môn trong chương trình đào tạo mà sinh viên chưa qua
    mon_ctdt = (
        db.query(ChuongTrinhDaoTao_MonHoc, MonHoc)
        .join(MonHoc, ChuongTrinhDaoTao_MonHoc.MaMonHoc == MonHoc.MaMonHoc)
        .filter(ChuongTrinhDaoTao_MonHoc.MaChuongTrinhDaoTao == sv.MaChuongTrinhDaoTao)
        .order_by(ChuongTrinhDaoTao_MonHoc.HocKyDeXuat)
        .all()
    )
    chua_qua = [(c, m) for c, m in mon_ctdt if m.MaMonHoc not in da_qua_mon]
    dang_hoc_ds = [(c, m) for c, m in chua_qua if m.MaMonHoc in dang_hoc]
    chua_hoc_ds = [(c, m) for c, m in chua_qua if m.MaMonHoc not in dang_hoc]

    if dang_hoc_ds:
        dong.append(f"Các môn đang học / chưa có điểm ({len(dang_hoc_ds)}):")
        for c, m in dang_hoc_ds:
            dong.append(f"- {m.MaMonHoc} {m.TenMonHoc} ({m.SoTinChi} TC)")
    if chua_hoc_ds:
        dong.append(f"Các môn chưa hoàn thành và chưa đăng ký ({len(chua_hoc_ds)}):")
        for c, m in chua_hoc_ds:
            dong.append(f"- {m.MaMonHoc} {m.TenMonHoc} ({m.SoTinChi} TC) | học kỳ đề xuất: {c.HocKyDeXuat}")
    if not chua_qua and mon_ctdt:
        dong.append("Đã hoàn thành tất cả các môn trong chương trình đào tạo.")

    return "\n".join(dong)


def _lich_hoc(db: Session, ma_sinh_vien: str) -> str:
    hom_nay = datetime.now().date()
    hk = (
        db.query(HocKy)
        .filter(HocKy.NgayBatDau <= hom_nay, HocKy.NgayKetThuc >= hom_nay)
        .first()
    )
    if hk is None:  # ngoài học kỳ nào thì lấy học kỳ mới nhất
        hk = db.query(HocKy).order_by(HocKy.NgayBatDau.desc()).first()
    if hk is None:
        return "LỊCH HỌC: không có dữ liệu học kỳ"

    rows = (
        db.query(LopHocPhan, MonHoc, GiangVien.TenGiangVien)
        .join(SinhVien_LopHocPhan, SinhVien_LopHocPhan.MaLopHocPhan == LopHocPhan.MaLopHocPhan)
        .join(MonHoc, LopHocPhan.MaMonHoc == MonHoc.MaMonHoc)
        .join(GiangVien, LopHocPhan.MaGiangVien == GiangVien.MaGiangVien)
        .filter(SinhVien_LopHocPhan.MaSinhVien == ma_sinh_vien, LopHocPhan.MaHocKy == hk.MaHocKy)
        .order_by(LopHocPhan.Thu, LopHocPhan.TietBatDau)
        .all()
    )
    if not rows:
        return f"LỊCH HỌC ({hk.TenHocKy}): sinh viên chưa đăng ký lớp học phần nào."

    dong = [
        f"- {l.Thu}, tiết {l.TietBatDau}-{l.TietKetThuc}, phòng {l.PhongHoc}: "
        f"{m.TenMonHoc} (lớp {l.MaLopHocPhan}), GV {gv}"
        for l, m, gv in rows
    ]
    return f"LỊCH HỌC ({hk.TenHocKy}):\n" + "\n".join(dong)


def get_thong_tin_sinh_vien(db: Session, user) -> str:
    sv = db.get(SinhVien, user.MaNguoiDung)
    if sv is None:
        return "Không tìm thấy sinh viên"
    ket_qua = _ket_qua_hoc_tap(db, sv.MaSinhVien)
    return "\n\n".join([
        _thong_tin_ca_nhan(sv),
        _tong_ket_mon(db, sv, ket_qua),
        _bang_diem(ket_qua),
        _lich_hoc(db, sv.MaSinhVien),
    ])