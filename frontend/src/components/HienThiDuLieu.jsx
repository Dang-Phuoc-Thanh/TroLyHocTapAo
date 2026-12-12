import { useEffect, useState } from "react";

function nhan(khoa){
    const s=String(khoa).replace(/_/g," ");
    return s.charAt(0).toUpperCase()+s.slice(1);
}

function SoDem({giaTri}){
    const [giaTriHienThi,setGiaTriHienThi]=useState(0);
    const giamChuyenDong=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const dinhDangSo=new Intl.NumberFormat("vi-VN",{
        maximumFractionDigits:Number.isInteger(giaTri)?0:2,
    });

    useEffect(()=>{
        if(giamChuyenDong)return undefined;

        const batDau=performance.now();
        let frameId;
        function capNhat(thoiGian){
            const tienDo=Math.min((thoiGian-batDau)/900,1);
            const easing=1-Math.pow(1-tienDo,3);
            setGiaTriHienThi(giaTri*easing);
            if(tienDo<1) frameId=requestAnimationFrame(capNhat);
        }

        frameId=requestAnimationFrame(capNhat);
        return ()=>cancelAnimationFrame(frameId);
    },[giaTri,giamChuyenDong]);

    return (
        <b aria-label={dinhDangSo.format(giaTri)}>
            <span aria-hidden="true">{dinhDangSo.format(giamChuyenDong ? giaTri : giaTriHienThi)}</span>
        </b>
    );
}

function hienGiaTri(v){
    if(v===null || v===undefined) return "";
    if (typeof v==="object") return JSON.stringify(v);
    return String(v);
}

export function BangDuLieu({hang}){
    if(!hang || hang.length===0) return <p className="ad-rong">chưa có dữ liệu</p>;
    const cot =Object.keys(hang[0]);
    return (
        <div className="ad-cuon">
            <table className="ad-bang">
                <thead>
                    <tr>{cot.map((c)=><th key={c}>{nhan(c)}</th>)}</tr>

                </thead>
                <tbody>
                    {hang.map((h,i)=>(
                        <tr key={i}>{cot.map((c)=><td key={c}>{hienGiaTri(h[c])}</td>)}</tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}

function Nhom({tieuDe,du}){
    const dongSo=Object.entries(du).filter(([,v])=> typeof v==="number");
    const dongKhac=Object.entries(du).filter(([,v])=> v && typeof v ==="object");
    return (
        <section
            className={`ad-nhom ${tieuDe ? "ad-nhom-co-tieu-de" : "ad-nhom-tong-quan"}`}
            data-stat-group={tieuDe || "overview"}
        >
            {tieuDe && <h3>{nhan(tieuDe)}</h3>}
            {dongSo.length>0 && (
                <div className="ad-the-hang">
                    {dongSo.map(([k,v])=>(
                        <div className="ad-the" key={k}>
                            <SoDem giaTri={v}/>
                            <span>{nhan(k)}</span>
                        </div>
                    ))}
                </div>
            )}
            {dongKhac.map(([k,v])=>
                Array.isArray(v) ? (
                    <div key={k}>
                        <h4>{nhan(k)}</h4>
                        <BangDuLieu hang={v}></BangDuLieu>
                    </div>
                ) : (
                    <Nhom key={k} tieuDe={k} du={v}/>
                )
            )}
        </section>
    )
}

export default function HienThiDuLieu({du}){
    if (Array.isArray(du)) return <BangDuLieu hang={du}/>;
    if (du && typeof du==="object")return <div className="ad-dashboard-data"><Nhom du={du}/></div>
    return <p className="ad-rong">Chưa có dữ liệu </p>
}
