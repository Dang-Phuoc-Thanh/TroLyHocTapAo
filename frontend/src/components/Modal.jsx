import {useEffect} from "react";
import "./Modal.css";

export default function Modal({tieuDe,onDong,children}){

    useEffect(()=>{
        function nhanPhim(event){
            if(event.key==="Escape"){
                onDong();
            
            }
        }
        document.addEventListener("keydown",nhanPhim);
        return ()=>document.removeEventListener("keydown",nhanPhim);
    },[onDong]);
    return (
        <div className="md-overlay" onMouseDown={onDong}>
            <div className="md-hop" role="dialog" aria-modal="true"
            aria-label={tieuDe} onMouseDown={(e)=>e.stopPropagation()}>
                <div className="md-dau">
                    <h3>{tieuDe}</h3>
                    <button className="md-dong" type="button" onClick={onDong} aria-label="Đóng">
                        ×
                    </button>
                </div>
                <div className="md-than">
                    {children}
                </div>
            </div>
        </div>
    )
}