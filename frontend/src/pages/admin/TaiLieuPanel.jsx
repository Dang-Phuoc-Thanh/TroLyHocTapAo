import {useCallback, useEffect, useState,useMemo} from "react";
import { layDanhSachTaiLieu,taiLenTaiLieu } from "../../api/admin";
import AdminPanelHeader from "./AdminPanelHeader";

const DANH_MUC =["Quy chế","Quy định","Chương trình đào tạo","Khác"];
const DANG_XU_LY=["Chờ xử lý","Đang xử lý"];
function lopTrangThai(tt){
    if (tt==="Sẵn sàng") return "ad-tt ad-tt-ok";
    if(tt==="Lỗi") return "ad-tt ad-tt-loi";
    if(tt === "Đang xử lý") return "ad-tt ad-tt-dang";
    return "ad-tt ad-tt-cho";
}

function dinhDangNgay(v){
    const d=new Date(v);
    return v && !Number.isNaN(d.getTime()) ? d.toLocaleString("vi-VN"):v||"";
}

export default function TaiLieuPanel(){
    const [ds,setDs]=useState([]);
    const [file,setFile]=useState(null);
    const [danhMuc,setDanhMuc]=useState(DANH_MUC[0]);
    const [locMuc,setLocMuc]=useState("");
    const [tuKhoa,setTuKhoa]=useState("");
    const [dangTai,setDangTai]=useState(false);
    const [daTaiLanDau,setDaTaiLanDau]=useState(false);
    const [loi,setLoi]=useState("");
    const [khoaInput,setKhoaInput]=useState(0);
    
    const taiLai= useCallback(async()=>{
        try{
            setDs(await layDanhSachTaiLieu());
            setLoi("");

        }catch{
            setLoi("Không tải được danh sách tài liệu");
        }finally{
            setDaTaiLanDau(true);
        }
    },[]);
    const coDangXuLy=ds.some((t)=>DANG_XU_LY.includes(t.trangThai));
    useEffect(()=>{
        let dangGan=true;
        layDanhSachTaiLieu()
            .then((danhSach)=>{
                if(!dangGan)return;
                setDs(danhSach);
                setLoi("");
            })
            .catch(()=>{
                if(dangGan)setLoi("Không tải được danh sách tài liệu");
            })
            .finally(()=>{
                if(dangGan)setDaTaiLanDau(true);
            });
        return ()=>{dangGan=false;};
    },[]);
    useEffect(()=>{
        if(!coDangXuLy)return ;
        const id =setInterval(taiLai,10000);
        return()=>clearInterval(id);
    },[coDangXuLy,taiLai]);
    async function onTaiLen(e){
        e.preventDefault();
        if(!file || dangTai)return;
        if(!file.name.toLowerCase().endsWith(".pdf")){
            setLoi("Chỉ chấp nhận file PDF");
            return;
        }
        setDangTai(true);
        setLoi("");
        try{
            await taiLenTaiLieu(file,danhMuc);
            setFile(null);
            setKhoaInput((k)=>k+1);
            await taiLai();
        }catch(err){
            const detail =err.response?.data?.detail;
            setLoi(typeof detail ==="string"? detail:"Tải lên không thành công");
        }finally{
            setDangTai(false);
        }
    }

    const hienThi=useMemo(()=>
    ds.filter((t)=>
        (!locMuc || t.danhMuc===locMuc) &&
        t.ten.toLowerCase().includes(tuKhoa.trim().toLowerCase())
        ),[ds,locMuc,tuKhoa]);
    return (
        <section className="ad-panel">
            <AdminPanelHeader title="Quản lý tài liệu" />
            <form className="ad-khung ad-tai-len" onSubmit={onTaiLen}>
                <select value={danhMuc} onChange={(e) => setDanhMuc(e.target.value)}>
                    {DANH_MUC.map((m) => <option key={m}>{m}</option>)}
                </select>
                <input
                    key={khoaInput}
                    type="file"
                    accept="application/pdf,.pdf"
                    onChange={(e) => setFile(e.target.files[0] ?? null)}
                />
                <button disabled={!file || dangTai}>{dangTai ? "Đang tải lên..." : "Tải lên"}</button>
            </form>
            {loi && <div className="ad-loi">{loi}</div>}
            <div className="ad-thanh-loc">
                <input placeholder="Tìm kiếm tên file" value={tuKhoa} onChange={(e)=>setTuKhoa(e.target.value)}/>
                <select value={locMuc} onChange={(e)=>setLocMuc(e.target.value)}>
                    <option value="">Tất cả danh mục</option>
                    {DANH_MUC.map((m)=> <option key={m}>{m}</option>)}
                </select>
                <button onClick={taiLai}>
                    <i className="fa-solid fa-arrows-rotate"></i>Tải lại
                </button>            
                {coDangXuLy && <span className="ad-ghi-chu">Đang xử lý</span> }
            </div>
            <div className="ad-cuon">
                <table className="ad-bang">
                    <thead>
                        <tr>
                            <th>Tên file</th>
                            <th>Danh mục</th>
                            <th>Trạng thái</th>
                            <th>Số đoạn</th>
                            <th>Ngày tải</th>
                        </tr>
                    </thead>
                    <tbody>
                        {hienThi.length ===0 &&(
                            <tr>
                                <td colSpan={5} className="ad-rong">
                                    {daTaiLanDau ? "Không có dữ liệu" : "Đang tải danh sách tài liệu..."}
                                </td>
                            </tr>
                        )}
                        {hienThi.map((t)=>(
                            <tr key={t.ma ?? t.ten}>
                                <td>{t.ten}</td>
                                <td>{t.danhMuc}</td>
                                
                                <td>
                                    <span className={lopTrangThai(t.trangThai)} title={t.loi || ""}>{t.trangThai}</span>
                                </td>
                                <td>{t.soChunk}</td>
                                <td>{dinhDangNgay(t.ngayTao)}</td>
                            </tr>
                        )                            
                            
                        )}
                    </tbody>
                </table>
            </div>

        </section>
    );
}