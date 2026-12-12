from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import REQUIRE_ADMIN
from app.core.database import get_db
from app.services import thong_ke_service

router = APIRouter()

@router.get("/thong-ke")
def thong_ke(db: Session = Depends(get_db), current_user=Depends(REQUIRE_ADMIN)):
    return thong_ke_service.tong_hop_thong_ke(db)

