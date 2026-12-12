from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user,REQUIRE_STUDENT
from app.schemas.auth import TokenOut
from app.services import auth_service, profile_service
from app.schemas.sinh_vien import DoiMatKhauInput

router=APIRouter(prefix="/auth", tags=["Authentication"])
@router.post("/login",response_model=TokenOut)
def login(form:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)):
    return auth_service.login(db,form.username,form.password)

@router.get("/logout")
def logout(user=Depends((get_current_user))):
    return {"message":"Đăng xuất thành công"}

@router.get("/me")
def me(user=Depends(get_current_user)):
    ho_ten =None
    if user.sinh_vien is not None:
        ho_ten=user.sinh_vien.TenSinhVien
    elif user.giang_vien is not None:
        ho_ten=user.giang_vien.TenGiangVien
    return {
        "MaNguoiDung":user.MaNguoiDung,
        "TenNguoiDung":ho_ten,
        "VaiTro":[r.TenVaiTro for r in user.vai_tro_list],
    }

@router.post("/doi-mat-khau")
def doi_mat_khau(du_lieu:DoiMatKhauInput,db:Session=Depends(get_db),user=Depends(REQUIRE_STUDENT)):
    profile_service.doi_mat_khau(db,user,du_lieu.mat_khau_cu,du_lieu.mat_khau_moi)
    return {"message":"đổi mật khẩu thành công"}


