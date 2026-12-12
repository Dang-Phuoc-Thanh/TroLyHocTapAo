import {useEffect,useState} from "react";
import {layTongHopDanhGia} from "../../api/admin";
import HienThiDuLieu from "../../components/HienThiDuLieu";
import AdminPanelHeader from "./AdminPanelHeader";

export default function DanhGiaPanel(){
    const [loi,setLoi]=useState("")
    const [tongHopDanhGia,setTongHopDanhGia]=useState(null)

    useEffect(()=>{
        layTongHopDanhGia()
            .then(setTongHopDanhGia)
            .catch(()=>setLoi("Không tải được tổng hợp đánh giá."));
    },[])

    return (
        <section className="ad-panel">
            <AdminPanelHeader title="Đánh giá" />
            {loi && <div className="ad-loi">{loi}</div>}
            {tongHopDanhGia
                ? <HienThiDuLieu du={tongHopDanhGia} />
                : !loi && <p className="ad-rong">Đang tải...</p>}
        </section>
    )
}
