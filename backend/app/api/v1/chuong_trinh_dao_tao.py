from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.chuong_trinh import ChuongTrinhDaoTaoOut
from app.services.chuong_trinh_service import danh_sach_chuong_trinh

router = APIRouter(prefix="/chuong-trinh-dao-tao", tags=["chuong-trinh-dao-tao"])


# Chỉ cần đăng nhập (không bắt buộc admin): danh sách mã + tên chương trình không phải dữ liệu nhạy cảm
@router.get("", response_model=list[ChuongTrinhDaoTaoOut])
def lay_danh_sach_chuong_trinh(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return danh_sach_chuong_trinh(db)
