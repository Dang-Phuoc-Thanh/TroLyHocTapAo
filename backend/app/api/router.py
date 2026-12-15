from fastapi import APIRouter
from app.api.v1 import auth, chat,danh_gia,admin_tai_lieu,admin_thong_ke,admin_danh_gia,sinh_vien,admin_tai_khoan, xem_tai_lieu, chuong_trinh_dao_tao
api_router=APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(chat.router)
api_router.include_router(danh_gia.router,tags=["danh-gia"])
api_router.include_router(sinh_vien.router,tags=["sinh-vien"])
api_router.include_router(xem_tai_lieu.router,tags=["xem-tai-lieu"])
api_router.include_router(chuong_trinh_dao_tao.router)
api_router.include_router(admin_danh_gia.router,prefix="/admin",tags=["admin_danh_gia"])
api_router.include_router(admin_tai_lieu.router,prefix="/admin",tags=["admin_tai_lieu"])
api_router.include_router(admin_thong_ke.router,prefix="/admin",tags=["admin_thong_ke"])
api_router.include_router(admin_tai_khoan.router,prefix="/admin",tags=["admin_tai_khoan"])
