import {useState} from "react";
import {useAuth} from "../context/AuthContext";
import {useNavigate} from "react-router-dom";
import {VAI_TRO} from "../constants";
import "./LoginPage.css";
import logo from "../images/logo.jpg";
export default function LoginPage(){
    const [username,setUsername]=useState("");
    const [password,setPassword]=useState("");
    const [loi,setLoi]=useState("");
    const [dangGui,setDangGui]=useState(false);
    const {dangNhap}=useAuth();
    const navigate=useNavigate();
    const [hienMatKhau,setHienMatKhau]=useState(false);
    const [tab,setTab]=useState("sinhvien");
    async function onSubmit(e) {
        e.preventDefault();
        setLoi("");
        setDangGui(true);
        try {
            const role=await dangNhap(username,password);
            navigate(role===VAI_TRO.ADMIN ?"/admin":"/",{replace: true});

        }
        catch(err){
            const detail =err.response?.data?.detail;
            setLoi(typeof detail=="string"?detail:"Đăng nhập không thành công");

        }
        finally{
            setDangGui(false);
        }
    }
     return (
        <div className="login-page">
            {/* ===== NỬA TRÁI ===== */}
            <div className="left">
                <div className="brand">
                    <img className="logo" src={logo} alt="Logo UTE" />
                    <div className="brand-text">
                        <h2 className="brand-top">ĐẠI HỌC ĐÀ NẴNG</h2>
                        <h2 className="brand-school">TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT</h2>
                        <h2 className="brand-system">HỆ THỐNG QUẢN LÝ ĐÀO TẠO</h2>
                    </div>
                </div>

                <div className="middle">
                    <h1>Đăng nhập</h1>

                    <div className="tabs">
                        <button
                            type="button"
                            className={`tab ${tab === "sinhvien" ? "active" : ""}`}
                            onClick={() => setTab("sinhvien")}
                        >
                            <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor">
                                <path d="M12 3 1 9l4 2.18v6L12 21l7-3.82v-6l2-1.09V17h2V9L12 3zm6.82 6L12 12.72 5.18 9 12 5.28 18.82 9zM17 15.99l-5 2.73-5-2.73v-3.72L12 15l5-2.73v3.72z" />
                            </svg>
                            Sinh viên
                        </button>
                        <button
                            type="button"
                            className={`tab ${tab === "giangvien" ? "active" : ""}`}
                            onClick={() => setTab("giangvien")}
                        >
                            Giảng viên
                        </button>
                    </div>

                    <p className="hint">
                        {tab === "sinhvien"
                            ? "Sử dụng tài khoản sinh viên do Nhà trường cấp."
                            : "Sử dụng tài khoản giảng viên do Nhà trường cấp."}
                    </p>

                    <form className="login-form" onSubmit={onSubmit}>
                        <div className="field">
                            <span className="field-icon">
                                <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                                    <path d="M12 12a5 5 0 1 0 0-10 5 5 0 0 0 0 10zm0 2c-3.33 0-10 1.67-10 5v3h20v-3c0-3.33-6.67-5-10-5z" />
                                </svg>
                            </span>
                            <input
                                placeholder="Mã đăng nhập"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                                autoComplete="username"
                                required
                            />
                        </div>

                        <div className="field">
                            <span className="field-icon">
                                <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                                    <path d="M18 8h-1V6a5 5 0 0 0-10 0v2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10a2 2 0 0 0-2-2zM9 6a3 3 0 0 1 6 0v2H9V6z" />
                                </svg>
                            </span>
                            <input
                                type={hienMatKhau ? "text" : "password"}
                                placeholder="Mật khẩu"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                autoComplete="current-password"
                                required
                            />
                            <button
                                type="button"
                                className="eye"
                                onClick={() => setHienMatKhau((v) => !v)}
                                aria-label={hienMatKhau ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
                            >
                                <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor">
                                    {hienMatKhau ? (
                                        <path d="M12 7c2.76 0 5 2.24 5 5 0 .65-.13 1.26-.36 1.83l2.92 2.92c1.51-1.26 2.7-2.89 3.43-4.75-1.73-4.39-6-7.5-11-7.5-1.4 0-2.74.25-3.98.7l2.16 2.16C10.74 7.13 11.35 7 12 7zM2 4.27l2.28 2.28.46.46A11.8 11.8 0 0 0 1 12c1.73 4.39 6 7.5 11 7.5 1.55 0 3.03-.3 4.38-.84l.42.42L19.73 22 21 20.73 3.27 3 2 4.27zM7.53 9.8l1.55 1.55c-.05.21-.08.43-.08.65 0 1.66 1.34 3 3 3 .22 0 .44-.03.65-.08l1.55 1.55c-.67.33-1.41.53-2.2.53-2.76 0-5-2.24-5-5 0-.79.2-1.53.53-2.2z" />
                                    ) : (
                                        <path d="M12 4.5C7 4.5 2.73 7.61 1 12c1.73 4.39 6 7.5 11 7.5s9.27-3.11 11-7.5c-1.73-4.39-6-7.5-11-7.5zM12 17a5 5 0 1 1 0-10 5 5 0 0 1 0 10zm0-8a3 3 0 1 0 0 6 3 3 0 0 0 0-6z" />
                                    )}
                                </svg>
                            </button>
                        </div>

                        {loi && <div className="loi">{loi}</div>}

                        <div className="form-row">
                            <label className="remember" htmlFor="remember-me">
                                <input type="checkbox" id="remember-me" name="remember-me" />
                                Ghi nhớ tài khoản
                            </label>
                            <a className="quen-mat-khau" href="#quen-mat-khau">
                                Quên mật khẩu?
                            </a>
                        </div>

                        <button className="btn-submit" type="submit" disabled={dangGui}>
                            <span>{dangGui ? "ĐANG ĐĂNG NHẬP..." : "ĐĂNG NHẬP"}</span>
                            <svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor">
                                <path d="m12 4-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z" />
                            </svg>
                        </button>
                    </form>
                </div>

                <footer className="copyright">
                    © 2024 Trường Đại học Sư phạm Kỹ thuật - Đại học Đà Nẵng
                </footer>
            </div>

            {/* ===== NỬA PHẢI ===== */}
            <div className="stripe" />
            <div className="right">
                <div className="circle circle-top" />
                <div className="circle circle-bottom" />
                <div className="dots" />

                <div className="right-top">
                    <h4>Kiến thức</h4>
                    <h4>Sáng tạo</h4>
                    <h4>Hội nhập</h4>
                    <h4>Phát triển</h4>
                    <span className="line" />
                </div>

                <div className="middle-right">
                    <h3>UTE · HỆ THỐNG QUẢN LÝ ĐÀO TẠO</h3>
                    <h1>Chào mừng</h1>
                    <h2>trở lại.</h2>
                    <p className="text">
                        Hệ thống Quản lý Đào tạo giúp sinh viên và giảng viên truy cập tập trung
                        các dịch vụ học tập, giảng dạy và quản lý đào tạo.
                    </p>
                </div>

                <div className="slogan">
                    <span>Kiến tạo</span>
                    <span>tương lai</span>
                    <i />
                </div>

                <div className="slide-dots">
                    <b className="on" />
                    <b />
                    <b />
                </div>
            </div>
        </div>
    );
     
    
}