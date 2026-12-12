import { useState } from "react";
import DanhGiaPanel from "./admin/DanhGiaPanel";
import TaiLieuPanel from "./admin/TaiLieuPanel";
import ThongKePanel from "./admin/ThongKePanel";
import TaiKhoanPanel from "./admin/TaiKhoanPanel";
import "./AdminPage.css";

const TABS=[
        {ma:"tai-lieu",ten:"Tài Liệu",icon:"fa-folder-open"},
        {ma:"danh-gia",ten:"Đánh giá",icon:"fa-chart-column"},
        {ma:"tai-khoan",ten:"Tài khoản",icon:"fa-user"},
        {ma:"thong-ke",ten:"Thống kê",icon:"fa-star"}];
export default function AdminPage(){
    const [tab,setTab]=useState("tai-lieu");

    return (
        <div className="ad-trang">
            <aside className="ad-sb">
                <div className="ad-sb-tieude">
                    <span className="ad-sb-logo"><i className="fa-solid fa-graduation-cap"></i></span>
                    <span>DASHBOARD</span>
                </div>
                {TABS.map((t)=>(
                    <button key={t.ma} className={t.ma ===tab ? "ad-muc ad-muc-bat": "ad-muc"}
                    onClick={()=> setTab(t.ma)}>
                    <i className={`fa-solid ${t.icon}`}></i> {t.ten}

                    </button>
                ))}
            </aside>
            <div className="ad-chinh">
                
                <main className="ad-noidung">
                    
                    {tab==="tai-lieu" && <TaiLieuPanel/>}
                    {tab=="danh-gia" && <DanhGiaPanel/>}
                    {tab=="thong-ke" && <ThongKePanel/>}
                    {tab === "tai-khoan" && <TaiKhoanPanel />}
                </main>
            </div>
        </div>
    )
    
}
