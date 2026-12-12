import {useState,useEffect} from "react";
import {layThongKe} from "../../api/admin";
import HienThiThongKe from "../../components/HienThiDuLieu";
import AdminPanelHeader from "./AdminPanelHeader";

export default function ThongKePanel(){
    const [du,setDu]=useState(null);
    const [loi,setLoi]=useState("");

    useEffect(()=>{
        layThongKe().then(setDu).catch(()=>setLoi("Không tải được thống kê."));
    },[]);
    return (
        <section className="ad-panel ad-thong-ke">
            <AdminPanelHeader title="Thống kê hệ thống" />
            <p className="ad-thong-ke-mo-ta">Tổng quan hoạt động và dữ liệu đào tạo</p>
            {loi && <div className="ad-loi">{loi}</div>}
            {du ? <HienThiThongKe du={du}/> : !loi && <p className="ad-rong">Đang tải ...</p>}
        </section>
    );
}