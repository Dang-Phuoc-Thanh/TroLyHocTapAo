from datetime import datetime, timedelta,timezone
import bcrypt
import sqlalchemy
from app.models.user import NguoiDung, VaiTro
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from app.core.config import settings
from app.core.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def hash_password(password:str) ->str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain:str,hashed:str)->bool:
    try:
        return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))
    except ValueError:
                        return False
def create_access_token(user_id:str,role:str)->str:
        exp=datetime.now(timezone.utc)+timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
        payload={"sub":str(user_id),"role":role,"exp":exp}
        return jwt.encode(payload, settings.JWT_SECRET,algorithm=settings.JWT_ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    from app.models.user import NguoiDung  # import trong hàm để tránh import vòng
    from app.models import SinhVien,GiangVien
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        user_id = str(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token không hợp lệ hoặc đã hết hạn")
    nguoidung = db.get(NguoiDung, user_id)
    if not nguoidung:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Người dùng không tồn tại")
    if nguoidung.TinhTrang == "Khóa":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Tài khoản đã bị khóa")
    
    return nguoidung

def require_role(role: str):
    def checkeruser(user=Depends(get_current_user)):
        if role not in [r.TenVaiTro for r in user.vai_tro_list]:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Bạn không có quyền truy cập")
        return user
    return checkeruser

REQUIRE_ADMIN=require_role("Quản trị viên")
REQUIRE_STUDENT=require_role("Sinh viên")