import {useCallback, useEffect, useState,useMemo} from "react";
import { layDanhSachTaiLieu,taiLenTaiLieu,layDanhSachChuongTrinh,xoaTaiLieu } from "../../api/admin";
import AdminPanelHeader from "./AdminPanelHeader";

const DANH_MUC =["Quy chế","Quy định","Chương trình đào tạo","Khác"];
const DANH_MUC_CTDT="Chương trình đào tạo";   // chỉ danh mục này mới gắn mã chương trình
const NAM_DAO_TAO=[2022,2023,2024,2025,2026];   // năm (khóa) cho ô chọn năm
const DANG_XU_LY=["Chờ xử lý","Đang xử lý"];

// Mã chương trình bắt đầu bằng 2 số cuối của năm: 2024 -> "24CNTTDH"
function thuocNam(maCtdt,nam){
    return String(maCtdt).startsWith(String(nam).slice(-2));
}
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

// Ô chọn chương trình đào tạo cho form tải lên
function ChonChuongTrinh({dsCtdt,value,onChange,disabled}){
    return (
        <select value={value} onChange={(e)=>onChange(e.target.value)} disabled={disabled}>
            <option value="">
                {disabled ? "-- Chọn năm trước --" : `-- Chọn chương trình (${dsCtdt.length}) --`}
            </option>
            {dsCtdt.map((c)=>(
                <option key={c.ma_chuong_trinh_dao_tao} value={c.ma_chuong_trinh_dao_tao}>
                    {c.ma_chuong_trinh_dao_tao} - {c.ten_chuong_trinh_dao_tao}
                </option>
            ))}
        </select>
    );
}

export default function TaiLieuPanel(){
    const [ds,setDs]=useState([]);
    const [file,setFile]=useState(null);
    const [danhMuc,setDanhMuc]=useState(DANH_MUC[0]);
    const [namCtdt,setNamCtdt]=useState("");
    const [maCtdt,setMaCtdt]=useState("");
    const [dsCtdt,setDsCtdt]=useState([]);
    const [locMuc,setLocMuc]=useState("");
    const [tuKhoa,setTuKhoa]=useState("");
    const [dangTai,setDangTai]=useState(false);
    const [daTaiLanDau,setDaTaiLanDau]=useState(false);
    const [loi,setLoi]=useState("");
    const [khoaInput,setKhoaInput]=useState(0);
    const [dangXoa,setDangXoa]=useState(null);   // mã tài liệu đang xóa (khóa nút)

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
    // Danh sách chương trình đào tạo cho ô chọn
    useEffect(()=>{
        let dangGan=true;
        layDanhSachChuongTrinh()
            .then((danhSach)=>{ if(dangGan) setDsCtdt(danhSach); })
            .catch(()=>{ if(dangGan) setLoi("Không tải được danh sách chương trình đào tạo"); });
        return ()=>{dangGan=false;};
    },[]);
    const tenCtdt=useMemo(
        ()=>new Map(dsCtdt.map((c)=>[c.ma_chuong_trinh_dao_tao,c.ten_chuong_trinh_dao_tao])),
        [dsCtdt],
    );
    // Chỉ các chương trình thuộc năm đang chọn
    const dsCtdtTheoNam=useMemo(
        ()=>(namCtdt ? dsCtdt.filter((c)=>thuocNam(c.ma_chuong_trinh_dao_tao,namCtdt)) : []),
        [dsCtdt,namCtdt],
    );
    const laCtdt=danhMuc===DANH_MUC_CTDT;
    const choTaiLen=!laCtdt || Boolean(maCtdt);   // CTDT: phải chọn xong năm + chương trình
    useEffect(()=>{
        if(!coDangXuLy)return ;
        const id =setInterval(taiLai,10000);
        return()=>clearInterval(id);
    },[coDangXuLy,taiLai]);
    function doiDanhMuc(v){
        setDanhMuc(v);
        if(v!==DANH_MUC_CTDT){   // quy chế, quy định... luôn dùng chung
            setNamCtdt("");
            setMaCtdt("");
        }
    }
    function doiNam(v){
        setNamCtdt(v);
        setMaCtdt("");   // đổi năm thì chọn lại chương trình
    }
    async function onTaiLen(e){
        e.preventDefault();
        if(!file || dangTai)return;
            const ten = file.name.toLowerCase();
        if (!ten.endsWith(".pdf") && !ten.endsWith(".docx")) {
            setLoi("Chỉ chấp nhận file PDF hoặc Word (.docx)");
            return;
        }
        if(danhMuc===DANH_MUC_CTDT && !maCtdt){
            setLoi("Tài liệu chương trình đào tạo phải chọn mã chương trình");
            return;
        }
        setDangTai(true);
        setLoi("");
        try{
            await taiLenTaiLieu(file,danhMuc,danhMuc===DANH_MUC_CTDT?maCtdt:"");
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

    async function onXoa(t){
        if(dangXoa!==null)return;
        if(!window.confirm(`Xóa tài liệu "${t.ten}"?\nCác đoạn đã embedding và file gốc cũng bị xóa. Thao tác không thể hoàn tác.`))return;
        setDangXoa(t.ma);
        setLoi("");
        try{
            await xoaTaiLieu(t.ma);
            await taiLai();
        }catch(err){
            const detail=err.response?.data?.detail;
            setLoi(typeof detail==="string"?detail:"Xóa tài liệu không thành công");
        }finally{
            setDangXoa(null);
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
                <select value={danhMuc} onChange={(e) => doiDanhMuc(e.target.value)}>
                    {DANH_MUC.map((m) => <option key={m}>{m}</option>)}
                </select>
                {laCtdt && (
                    <select value={namCtdt} onChange={(e)=>doiNam(e.target.value)}>
                        <option value="">-- Chọn năm --</option>
                        {NAM_DAO_TAO.map((n)=><option key={n} value={n}>{n}</option>)}
                    </select>
                )}
                {laCtdt && (
                    <ChonChuongTrinh
                        dsCtdt={dsCtdtTheoNam}
                        value={maCtdt}
                        onChange={setMaCtdt}
                        disabled={!namCtdt}
                    />
                )}
                <input
                    key={khoaInput}
                    disabled={!choTaiLen}
                    type="file"
                    accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    onChange={(e) => setFile(e.target.files[0] ?? null)}
                />
                <button disabled={!file || !choTaiLen || dangTai}>{dangTai ? "Đang tải lên..." : "Tải lên"}</button>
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
                            <th>Chương trình</th>
                            <th>Trạng thái</th>
                            <th>Số đoạn</th>
                            <th>Ngày tải</th>
                            <th>Thao tác</th>
                        </tr>
                    </thead>
                    <tbody>
                        {hienThi.length ===0 &&(
                            <tr>
                                <td colSpan={7} className="ad-rong">
                                    {daTaiLanDau ? "Không có dữ liệu" : "Đang tải danh sách tài liệu..."}
                                </td>
                            </tr>
                        )}
                        {hienThi.map((t)=>(
                            <tr key={t.ma ?? t.ten}>
                                <td>{t.ten}</td>
                                <td>{t.danhMuc}</td>
                                <td>
                                    {t.maCtdt
                                        ? <span title={tenCtdt.get(t.maCtdt) || ""}>{t.maCtdt}</span>
                                        : <span className="ad-tl-chung">Dùng chung</span>}
                                </td>
                                <td>
                                    <span className={lopTrangThai(t.trangThai)} title={t.loi || ""}>{t.trangThai}</span>
                                </td>
                                <td>{t.soChunk}</td>
                                <td>{dinhDangNgay(t.ngayTao)}</td>
                                <td>
                                    <button
                                        type="button"
                                        className="ad-tl-xoa"
                                        onClick={()=>onXoa(t)}
                                        disabled={dangXoa!==null}
                                        title="Xóa tài liệu, dữ liệu embedding và file trên ổ đĩa"
                                    >
                                        <i className="fa-solid fa-trash-can"></i>
                                        {dangXoa===t.ma ? " Đang xóa..." : " Xóa"}
                                    </button>
                                </td>
                            </tr>
                        )                            
                            
                        )}
                    </tbody>
                </table>
            </div>

        </section>
    );
}