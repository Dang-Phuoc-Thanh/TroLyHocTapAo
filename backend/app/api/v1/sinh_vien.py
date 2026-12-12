from fastapi import HTTPException,APIRouter,Depends
from sqlalchemy.orm import Session
from app.services import profile_service
from app.schemas.sinh_vien import DoiMatKhauInput, HoSoSinhVienOut,LienHeUpdate

from app.core.database import get_db
from app.core.security import  REQUIRE_STUDENT

router =APIRouter()
@router.get("/ho-so",response_model=HoSoSinhVienOut)
def xem_ho_so(db:Session=Depends(get_db),user=Depends(REQUIRE_STUDENT)):
    return profile_service.lay_ho_so(db,user)

@router.patch("/cap-nhat-ho-so",response_model=HoSoSinhVienOut)
def cap_nhat_ho_so(du_lieu:LienHeUpdate,db:Session=Depends(get_db),user=Depends(REQUIRE_STUDENT)):
    return profile_service.cap_nhat_thong_tin(db,user,du_lieu.model_dump(exclude_unset=True ))

@router.post("/doi-mat-khau")
def doi_mat_khau(du_lieu:DoiMatKhauInput,db:Session=Depends(get_db),user=Depends(REQUIRE_STUDENT)):
    profile_service.doi_mat_khau(db,user,du_lieu.mat_khau_cu,du_lieu.mat_khau_moi)
    return {"message":"đổi mật khẩu thành công"}