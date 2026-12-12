from app.services import danhgia_service
from fastapi import APIRouter, Depends
from app.core.security import REQUIRE_ADMIN
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.danh_gia import DanhGiaOutput
router=APIRouter()
@router.get("/danh-sach-danh-gia",response_model=list[DanhGiaOutput])
def danh_sach_danh_gia(db:Session=Depends(get_db),current_user=Depends(REQUIRE_ADMIN)):
    return danhgia_service.danh_sach_danh_gia(db)

@router.get("/tong-hop-danh-gia")
def tong_hop_danh_gia(db:Session=Depends(get_db),current_user=Depends(REQUIRE_ADMIN)):
    return danhgia_service.tong_hop_danh_gia(db)





#  gồm tổng hợp đánh giá , và danh sách đánh giá , 