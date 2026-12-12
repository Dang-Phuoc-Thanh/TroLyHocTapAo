import {Link, useLocation, useNavigate} from "react-router-dom";
import {useAuth} from "../context/AuthContext";
import {VAI_TRO} from "../constants";
import "./UserMenu.css";

export default function UserMenu({onClose}){
    const {dangXuat, role}=useAuth();
    const navigate=useNavigate();
    const location=useLocation();
    const isProfilePage=location.pathname.replace(/\/+$/,"")==="/profile";
    function handleLogout(){
        onClose?.();
        dangXuat();
        navigate("/");
    }
    return (
    <div className="user-menu-dropdown">
        <ul>
            {role === VAI_TRO.SINH_VIEN && !isProfilePage && (
                <li>
                    <Link to="/profile" onClick={onClose}>
                        <i className="fa-solid fa-user"></i>
                        <span>Hồ sơ</span>
                    </Link>
                </li>
            )}
            <li>
                <button type="button" className="dang-xuat" onClick={handleLogout}>
                    <i className="fa-solid fa-right-from-bracket"></i>
                    <span>Đăng xuất</span>
                </button>
            </li>
        </ul>
    </div>
)
}
