from app.models import DanhGiaHeThong
from app.schemas.danh_gia import DanhGiaInput,DanhGiaOutput
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api import router
from app.services import danhgia_service
from fastapi import APIRouter, Depends
from app.core.security import REQUIRE_STUDENT

router=APIRouter(prefix="/danh-gia",tags=["danh-gia"])

@router.post("",response_model=DanhGiaOutput)
def gui_danh_gia(input:DanhGiaInput,db:Session=Depends(get_db),current_user=Depends(REQUIRE_STUDENT)):
    return danhgia_service.tao_danh_gia(db,current_user,input)

@router.get("/cua/toi",response_model=list[DanhGiaOutput])
def danh_gia_cua_toi(db:Session=Depends(get_db),current_user=Depends(REQUIRE_STUDENT)):
    return danhgia_service.danh_gia_cua_toi(db,current_user)

@router.get("/tong-hop")
def tong_hop_danh_gia(db:Session=Depends(get_db)):
    return danhgia_service.tong_hop_danh_gia(db)