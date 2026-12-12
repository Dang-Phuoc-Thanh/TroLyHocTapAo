from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password
from app.models import (
    ChuongTrinhDaoTao,
    GiangVien,
    HocVi,
    LopSinhHoat,
    Nganh,
    NguoiDung,
    SinhVien,
    VaiTro,
)
from app.models import NguoiDung_VaiTro as NguoiDungVaiTro

TT_HOAT_DONG ="Hoạt động"
TT_KHOA ="Khóa"
TEN_VAI_TRO_ADMIN="Quản trị viên"

def _lay_tai_khoan(db,ma):
    nd=db.get(NguoiDung,ma)
    if nd is None:
        raise HTTPException(status_code=404,detail="Không tìm thấy tài khoản")
    return nd

def _vai_tro_cua(db, ma_nguoi_dung):
    return (
        db.query(VaiTro)
        .join(NguoiDungVaiTro, NguoiDungVaiTro.c.MaVaiTro == VaiTro.MaVaiTro)
        .filter(NguoiDungVaiTro.c.MaNguoiDung == ma_nguoi_dung)
        .all()
    )

def _ho_ten(db, ma_nguoi_dung):
    sv = db.query(SinhVien).filter(SinhVien.MaSinhVien == ma_nguoi_dung).first()
    if sv:
        return sv.TenSinhVien
    gv = db.query(GiangVien).filter(GiangVien.MaGiangVien == ma_nguoi_dung).first()
    if gv:
        return gv.TenGiangVien
    return None

def _sang_output(db,nd):
    vai_tro = _vai_tro_cua(db, nd.MaNguoiDung)
    ho_ten = _ho_ten(db, nd.MaNguoiDung)
    if ho_ten is None and any(vt.TenVaiTro == TEN_VAI_TRO_ADMIN for vt in vai_tro):
        ho_ten = "admin"

    return{
        "ma_nguoi_dung":nd.MaNguoiDung,
        "ho_ten":ho_ten,
        "tinh_trang":nd.TinhTrang,
        "vai_tro": [{"ma_vai_tro": vt.MaVaiTro, "ten_vai_tro": vt.TenVaiTro}
        for vt in vai_tro
        ],
    }


def _kiem_tra_vai_tro(db,ds_ma):
    ds_ma=set(ds_ma)
    co={v.MaVaiTro for v in db.query(VaiTro).filter(VaiTro.MaVaiTro.in_(ds_ma)).all()}
    thieu =ds_ma - co
    if thieu:
        raise HTTPException(400,f"Vai trò không tồn tại: {', '.join(thieu)}")
    return ds_ma

def _ma_vai_tro_admin(db):
    return db.query(VaiTro).filter(VaiTro.TenVaiTro == TEN_VAI_TRO_ADMIN).scalar()

def _gan_vai_tro(db, ma, ds_ma):
  
    db.execute(
        NguoiDungVaiTro.delete().where(NguoiDungVaiTro.c.MaNguoiDung == ma)
    )
    
    for ma_vt in ds_ma:
        db.execute(
            NguoiDungVaiTro.insert().values(MaNguoiDung=ma, MaVaiTro=ma_vt)
        )

def danh_sach_vai_tro(db):
    return [
        {"ma_vai_tro":v.MaVaiTro,"ten_vai_tro":v.TenVaiTro}
        for v in db.query(VaiTro).all()
    ]

def du_lieu_form_tai_khoan(db):
    return {
        "lop_sinh_hoat": [
            {
                "ma_lop_sinh_hoat": lop.MaLopSinhHoat,
                "ten_lop_sinh_hoat": lop.TenLopSinhHoat,
            }
            for lop in db.query(LopSinhHoat).order_by(LopSinhHoat.TenLopSinhHoat).all()
        ],
        "chuong_trinh_dao_tao": [
            {
                "ma_chuong_trinh_dao_tao": chuong_trinh.MaChuongTrinhDaoTao,
                "ten_chuong_trinh_dao_tao": chuong_trinh.TenChuongTrinhDaoTao,
            }
            for chuong_trinh in db.query(ChuongTrinhDaoTao)
            .order_by(ChuongTrinhDaoTao.TenChuongTrinhDaoTao)
            .all()
        ],
        "hoc_vi": [
            {"ma_hoc_vi": hoc_vi.MaHocVi, "ten_hoc_vi": hoc_vi.TenHocVi}
            for hoc_vi in db.query(HocVi).order_by(HocVi.TenHocVi).all()
        ],
        "nganh": [
            {"ma_nganh": nganh.MaNganh, "ten_nganh": nganh.TenNganh}
            for nganh in db.query(Nganh).order_by(Nganh.TenNganh).all()
        ],
    }

def danh_sach_tai_khoan(db,tu_khoa=None,ma_vai_tro=None,bo_qua=0,gioi_han=20):
    q =db.query(NguoiDung)
    if tu_khoa and tu_khoa.strip():
        q=q.filter(NguoiDung.MaNguoiDung.ilike(f"%{tu_khoa}%"))
    if ma_vai_tro:
        q=q.join(NguoiDungVaiTro,NguoiDungVaiTro.c.MaNguoiDung==NguoiDung.MaNguoiDung)
        q=q.filter(NguoiDungVaiTro.c.MaVaiTro==ma_vai_tro)
    tong=q.count()
    ds=q.order_by(NguoiDung.NgayTao.desc()).offset(bo_qua).limit(gioi_han).all()
    return {
        "tong":tong,
        "muc":[_sang_output(db,nd) for nd in ds]
    }

def tao_tai_khoan(db,du_lieu):
    if db.get(NguoiDung,du_lieu.ma_nguoi_dung):
        raise HTTPException(400,detail="Mã người dùng đã tồn tại")
    ds_ma=_kiem_tra_vai_tro(db,du_lieu.ma_vai_tro)
    ten_vai_tro = {
        vai_tro.TenVaiTro
        for vai_tro in db.query(VaiTro).filter(VaiTro.MaVaiTro.in_(ds_ma)).all()
    }
    if ("Sinh viên" in ten_vai_tro) != (du_lieu.sinh_vien is not None):
        raise HTTPException(422, detail="Vai trò Sinh viên cần thông tin hồ sơ sinh viên.")
    if ("Giảng viên" in ten_vai_tro) != (du_lieu.giang_vien is not None):
        raise HTTPException(422, detail="Vai trò Giảng viên cần thông tin hồ sơ giảng viên.")

    nd=NguoiDung(
        MaNguoiDung=du_lieu.ma_nguoi_dung,
        MatKhau=hash_password(du_lieu.mat_khau),
        TinhTrang=TT_HOAT_DONG
        )
    try:
        db.add(nd)
        db.flush()
        _gan_vai_tro(db,nd.MaNguoiDung,ds_ma)
        if du_lieu.sinh_vien:
            ho_so = du_lieu.sinh_vien
            db.add(
                SinhVien(
                    MaSinhVien=nd.MaNguoiDung,
                    TenSinhVien=ho_so.ten_sinh_vien,
                    NgaySinh=ho_so.ngay_sinh,
                    GioiTinh=ho_so.gioi_tinh,
                    DiaChiLienHe=ho_so.dia_chi_lien_he,
                    Email=str(ho_so.email),
                    SoDienThoai=ho_so.so_dien_thoai,
                    KhoaHoc=ho_so.khoa_hoc,
                    TrangThaiHocTap=ho_so.trang_thai_hoc_tap,
                    MaLopSinhHoat=ho_so.ma_lop_sinh_hoat,
                    MaChuongTrinhDaoTao=ho_so.ma_chuong_trinh_dao_tao,
                )
            )
        if du_lieu.giang_vien:
            ho_so = du_lieu.giang_vien
            db.add(
                GiangVien(
                    MaGiangVien=nd.MaNguoiDung,
                    TenGiangVien=ho_so.ten_giang_vien,
                    MaHocVi=ho_so.ma_hoc_vi,
                    NgaySinh=ho_so.ngay_sinh.isoformat(),
                    GioiTinh=ho_so.gioi_tinh,
                    SoDienThoai=ho_so.so_dien_thoai,
                    Email=str(ho_so.email),
                    DiaChiLienHe=ho_so.dia_chi_lien_he,
                    MaNganh=ho_so.ma_nganh,
                )
            )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            400,
            detail=(
                "Không thể tạo tài khoản: mã, email hoặc số điện thoại đã tồn tại, "
                "hoặc thông tin lớp/ngành/chương trình/học vị không hợp lệ."
            ),
        ) from exc
    return _sang_output(db,nd)

def sua_tai_khoan(db,ma,du_lieu,admin):
    nd=_lay_tai_khoan(db,ma)
    la_chinh_minh= ma==admin.MaNguoiDung

    if du_lieu.ma_vai_tro is not None:
        ds_ma= _kiem_tra_vai_tro(db,du_lieu.ma_vai_tro)
        if la_chinh_minh and _ma_vai_tro_admin(db) not in ds_ma:
            raise HTTPException(400,"Không thể xóa quyền admin của mình")
        _gan_vai_tro(db,ma,ds_ma)

    if du_lieu.tinh_trang is not None:
        if la_chinh_minh and du_lieu.tinh_trang == TT_KHOA:
            raise HTTPException(400,"Không thể khóa tài khoản đang đăng nhập")
        nd.TinhTrang=du_lieu.tinh_trang

    if du_lieu.mat_khau_moi:
        nd.MatKhau=hash_password(du_lieu.mat_khau_moi)
    db.commit()
    return _sang_output(db,nd)

def xoa_tai_khoan(db,ma,admin):
    if ma == admin.MaNguoiDung:
        raise HTTPException(400,"Không thể xóa tài khoản của mình")
    nd=_lay_tai_khoan(db,ma)
    try:
        db.query(NguoiDungVaiTro).filter(NguoiDungVaiTro.MaNguoiDung==ma).delete()
        db.delete(nd)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(400,"Không thể xóa tài khoản do có dữ liệu liên quan")

    