from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import NguoiDung

def login(db:Session,username:str,password:str)->dict:
    user=db.query(NguoiDung).filter(NguoiDung.MaNguoiDung==username).first()
    if not user or not verify_password(password,user.MatKhau):
        raise HTTPException(status_code=401,detail="Tên đăng nhập hoặc mật khẩu không đúng")
    if user.TinhTrang == "Khóa":
        raise HTTPException(status_code=403,detail="Tài khoản đã bị khóa")
    role=user.vai_tro_list[0].TenVaiTro if user.vai_tro_list else None
    ho_ten = (
        user.sinh_vien.TenSinhVien if user.sinh_vien
        else user.giang_vien.TenGiangVien if user.giang_vien
        else None
    )
    return {
        "access_token":create_access_token(user.MaNguoiDung,role),
        "role":role,
        "ho_ten":ho_ten,
        "token_type": "bearer",
    }

    