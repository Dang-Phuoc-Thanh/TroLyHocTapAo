import {useState} from "react";
import {doiMatKhau} from "../../api/profile"
import {layThongTinLoi} from "../../utils/loi"

export default function KhoiMatKhau(){
    const [cu,setCu]=useState("");
    const [moi,setMoi]=useState("");
    const [nhapLai,setNhapLai]=useState("");
    const [dangGui,setDangGui]=useState(false);
    const [loi,setLoi]=useState("");
    const [thongBao,setThongBao]=useState("");

    async function onGui(e){
        e.preventDefault();
        setLoi("");
        setThongBao("");
        if(moi.length<8 ) return setLoi("Mật khẩu mới có ít nhất 8 ký tự");
        if(moi!==nhapLai) return setLoi("Mật khẩu nhập lại không khớp");

        setDangGui(true);
        try{
            await doiMatKhau(cu,moi);
            setThongBao("Đổi mật khẩu thành công");
            setCu("");
            setNhapLai("");
        }catch(err){
            setLoi(layThongTinLoi(err,"Đổi mật khẩu không thành công"));
        }finally{
            setDangGui(false);
        }

    }
    return (
        <section className="pf-khoi">
            <h2>Đổi mật khẩu</h2>
            <form onSubmit={onGui} className="pf-form">
                <label>Mật khẩu hiện tại
                    <input type="password"value={cu} onChange={(e)=>setCu(e.target.value)}/>
                    
                </label>
                <label>
                    Mật khẩu mới
                    <input type="password"value={moi} onChange={(e)=>setMoi(e.target.value)}/>
                </label>
                <label>
                    Nhập lại mật khẩu
                    <input type="password"value={nhapLai} onChange={(e)=>setNhapLai(e.target.value)}/>
                </label>
                {loi && <div className="pf-loi">{loi}</div>}
                {thongBao && <div className="pf-ok">{thongBao}</div>}
                <div className="pf-nut">
                    <button disabled={dangGui || !cu || !moi || !nhapLai}>{dangGui ? "Đang đổi..." : "Đổi mật khẩu"}</button>
                </div>

            </form>
        </section>

    );
}