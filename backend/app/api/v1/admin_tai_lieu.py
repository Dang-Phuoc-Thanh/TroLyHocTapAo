from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import REQUIRE_ADMIN, get_current_user
from app.models import TaiLieu
from app.schemas.tai_lieu import TaiLieuOutput
from app.services import tai_lieu_service

router=APIRouter()
@router.post("/tai-lieu",response_model=TaiLieuOutput)
def upload_tai_lieu(
    background_tasks:BackgroundTasks,
    danh_muc:str=Form(...),
    ma_chuong_trinh_dao_tao:str|None=Form(None),
    file:UploadFile=File(...),
    db:Session=Depends(get_db),
    current_user=Depends(REQUIRE_ADMIN)
    ):
    tl=tai_lieu_service.luu_tai_lieu(db,file,danh_muc,current_user,ma_chuong_trinh_dao_tao)
    background_tasks.add_task(tai_lieu_service.run_index,tl.MaTaiLieu)
    return tl

@router.get("/tai-lieu",response_model=list[TaiLieuOutput])
def danh_sach_tai_lieu(danh_muc:str|None=None,trang_thai:str|None=None,db:Session=Depends(get_db),current_user=Depends(REQUIRE_ADMIN)):
    return tai_lieu_service.danh_sach_tai_lieu(db,danh_muc,trang_thai)

@router.get("/tai-lieu/{ma_tai_lieu}",response_model=TaiLieuOutput)
def tai_lieu_chi_tiet(ma_tai_lieu:int,db:Session=Depends(get_db),current_user=Depends(REQUIRE_ADMIN)):
    return tai_lieu_service.lay_tai_lieu(db,ma_tai_lieu)

@router.delete("/tai-lieu/{ma_tai_lieu}")
def xoa_tai_lieu(ma_tai_lieu:int,db:Session=Depends(get_db),current_user=Depends(REQUIRE_ADMIN)):
    return tai_lieu_service.xoa_tai_lieu(db,ma_tai_lieu)

                    