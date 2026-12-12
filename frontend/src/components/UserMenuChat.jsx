
import {useAuth} from "../context/AuthContext";
import {Link} from "react-router-dom";
export default function UserMenuChat({onDong,onMoDanhGia}){
    const {dangXuat}= useAuth();

    return ( 
        <div className="umc" role="menu">
            <Link className="umc-muc" to="/" role="menuitem" onClick={onDong}>
                <i className="fa-solid fa-house"></i>
                Trang chủ</Link>
            <Link className="umc-muc" to="/profile" onClick={onDong} role="menuitem">
                <i className="fa-solid fa-id-card"></i> Hồ sơ cá nhân
            </Link>
            <button className="umc-muc"onClick={onMoDanhGia} role="menuitem">
                <i className="fa-regular fa-star"></i>
                Đánh giá
            </button>
            <div className="umc-ngan"></div>
            <button className="umc-muc"onClick={dangXuat} role="menuitem">
                <i className="fa-solid fa-right-from-bracket"></i>
                Đăng xuất
            </button>
        </div>
    );
}
       
    
