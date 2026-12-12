from fastapi import HTTPException

from app.models import NguoiDung, SinhVien, LopSinhHoat, Nganh, LopSinhHoat, ChuongTrinhDaoTao
from app.core.security import hash_password,verify_password


TRUONG_LIEN_HE={
    "so_dien_thoai":"SoDienThoai",
    "email":"Email",
    "dia_chi_lien_he":"DiaChiLienHe"
}
def _lay_sinh_vien(db,user):
    sv=db.get(SinhVien,user.MaNguoiDung)
    if not sv:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    return sv

def lay_ho_so(db,user):
    sv=_lay_sinh_vien(db,user)
    
    lop=db.get(LopSinhHoat,sv.MaLopSinhHoat) if sv.MaLopSinhHoat else None
    nganh=db.get(Nganh,lop.MaNganh) if lop and lop.MaNganh else None
    ctdt=db.get(ChuongTrinhDaoTao,sv.MaChuongTrinhDaoTao) if sv.MaChuongTrinhDaoTao else None
    return {
        "ma_sinh_vien": sv.MaSinhVien,
        "ten_sinh_vien":sv.TenSinhVien,
        "ngay_sinh":sv.NgaySinh,
        "email":sv.Email,
        "gioi_tinh":sv.GioiTinh,
        "dia_chi_lien_he":sv.DiaChiLienHe,
        "so_dien_thoai":sv.SoDienThoai,
        "trang_thai_hoc_tap":sv.TrangThaiHocTap,
        "khoa_hoc":sv.KhoaHoc,
        "ten_lop_sinh_hoat":lop.TenLopSinhHoat if lop else None,
        "chuong_trinh_dao_tao":ctdt.TenChuongTrinhDaoTao if ctdt else None,
        "ten_nganh":nganh.TenNganh if nganh else None
    }

def cap_nhat_thong_tin(db,user,du_lieu:dict):
    sv=_lay_sinh_vien(db,user)
    for khoa, gia_tri in du_lieu.items():
        setattr(sv,TRUONG_LIEN_HE[khoa],gia_tri)
    db.commit()
    return lay_ho_so(db,user)

def doi_mat_khau(db,user,mat_khau_cu:str,mat_khau_moi:str):
    nguoi_dung=db.get(NguoiDung,user.MaNguoiDung)
    if not verify_password(mat_khau_cu,nguoi_dung.MatKhau):
        raise HTTPException(status_code=400,detail="Mật khẩu cũ không đúng")
    if mat_khau_cu==mat_khau_moi:
        raise HTTPException(status_code=400,detail="Mật khẩu mới không trùng với mật khẩu cũ")
    nguoi_dung.MatKhau=hash_password(mat_khau_moi)
    db.commit()
    
