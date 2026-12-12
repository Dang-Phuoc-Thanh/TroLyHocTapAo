import { useEffect, useState }  from "react";
import {guiDanhGia} from "../api/danhgia";
import "./DanhGiaModal.css"

function  Sao({nhan,giaTri,onChange}){
    const [xem,setXem]=useState(false);
    const hienThi=xem || giaTri;
    return (
        <div className="dg-dong">
            <span className="dg-nhan">{nhan}</span>
            <div className="dg-sao" onMouseLeave={()=>setXem(0)}>
                {[1,2,3,4,5].map((n)=>(
                    <button type="button" key={n} className={n<=hienThi?"dg-sao-bat":""}
                        onMouseEnter={()=>setXem(n)}
                        onClick={()=>onChange(n)} aria-label ={`Đánh giá ${n} sao`}>
                            <i className={n<=hienThi?"fa-solid fa-star":"fa-regular fa-star"}></i>
                    </button>
                ))}
            </div>
        </div>

    )
}

export default function DanhGiaModal({onDong}){
    const [diemTraiNghiem,setdiemTraiNghiem]=useState(0);
    const [diemTocDoPhanHoi,setDiemTocDoPhanHoi]=useState(0);
    const [noiDungGopY,setNoiDungGopY]=useState("");
    const [dangGui,setDangGui]=useState(false);
    const [daGui,setDaGui]=useState(false);
    const [loi,setLoi]=useState(null);

    useEffect(()=>{
        function nhanPhim(e){
            if (e.key==="Escape") onDong();
        }
        document.addEventListener("keydown",nhanPhim);
        return ()=>document.removeEventListener("keydown",nhanPhim);
    },[onDong]);

    async function onGui(e){
        e.preventDefault();
        if(diemTraiNghiem===0 || diemTocDoPhanHoi===0){
            setLoi("Vui lòng chọn số sao ");
            return ;
        }
        setLoi(null);
        setDangGui(true);
        try{
            await guiDanhGia({diemTraiNghiem,diemTocDoPhanHoi,noiDungGopY:noiDungGopY.trim()});
            setDaGui(true);
        
        }catch(err){
            const detail =err.response?.data?.detail;
            setLoi(typeof detail === "string" ? detail : "Gửi đánh giá không thành công");
        }finally{
            setDangGui(false);
        }
    }
    return (
        <div className="dg-nen" onMouseDown={onDong}>
            <div className="dg-hop" role="dialog" aria-modal="true"
            aria-label ="Đánh giá hệ thống"  onMouseDown={(e)=>{
                e.stopPropagation()
            }}>
                {daGui ? ( 
                    <div className="dg-xong">
                        <i className ="fa-solid fa-circle-check"></i>
                        <h3>Cảm ơn bạn đã đánh giá</h3>
                        <p>Ý kiến của bạn sẽ giúp hệ thống cải thiện</p>
                        <button onClick={onDong}>Đóng</button>
                    </div>
                    ):(
                        <form onSubmit={onGui}>
                            <h3>Đánh giá hệ thống</h3>
                            <Sao nhan="Trải nghiệm sử dụng" giaTri={diemTraiNghiem} onChange={setdiemTraiNghiem}/>
                            <Sao nhan="Tốc độ phản hồi" giaTri={diemTocDoPhanHoi} onChange={setDiemTocDoPhanHoi}/>
                            <textarea placeholder="Góp ý của bạn" rows={4} value ={noiDungGopY} onChange={(e)=>setNoiDungGopY(e.target.value)}></textarea>
                            {loi && <p className="dg-loi">{loi}</p>}
                            <div className="dg-nut">
                                <button type="button" className="dg-huy"onClick={onDong} >Hủy</button>  
                                <button disabled={dangGui}>{dangGui ? "Đang gửi":"Gửi đánh giá"}</button>
                            </div>
                        </form>
                    )}
            </div>
        </div>
        
    );
}

