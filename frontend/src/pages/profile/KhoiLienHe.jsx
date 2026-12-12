import {useState} from "react";
import {capNhatHoSo} from "../../api/profile"
import {layThongTinLoi} from "../../utils/loi"

export default function KhoiLienHe({hoSo,onLuu}){
    const [dangSua,setDangSua]=useState(false);
    const [form, setForm]=useState({})
    const [dangLuu,setDangLuu]=useState(false);
    const [loi,setLoi]=useState("");
    const [thongBao,setThongBao]=useState("");
    function batDauSua(){
        setDangSua(true);
        setForm({
            so_dien_thoai:hoSo.so_dien_thoai ?? "",
            email:hoSo.email ?? "",
            dia_chi_lien_he:hoSo.dia_chi_lien_he ?? "",
        });
        setLoi("");
        setThongBao("");

    }
    function doi(truong){
        return(e) => setForm((cu)=>({...cu,[truong]:e.target.value}));
    }
    async function onLuu_(e){
        e.preventDefault();
        setDangLuu(true);
        setLoi("");
        try{
            const gui= {
                so_dien_thoai:form.so_dien_thoai.trim() || null,
                email:form.email.trim()|| null,
                dia_chi_lien_he:form.dia_chi_lien_he.trim() || null,
            };
            onLuu(await capNhatHoSo(gui));
            setDangSua(false);
            setThongBao("Đã lưu thay đổi");
        }catch(err){
            setLoi(layThongTinLoi(err,"Không lưu được thay đổi"));


        }finally{
            setDangLuu(false);
        }
    }
    return (
        <section className="pf-khoi">
            <div className="pf-khoi-dau">
                <h2>Thông tin liên hệ</h2>
                {!dangSua && <button onClick={batDauSua}>Chỉnh sửa</button>}
            </div>
            {thongBao && <div className="pf-ok">{thongBao}</div>}
            {dangSua ?(
                <form onSubmit={onLuu_}className="pf-form">
                    <label>Số điện thoại
                        <input value={form.so_dien_thoai} onChange={doi("so_dien_thoai")} maxLength="10" />
                    </label>
                    <label>Email
                        <input value={form.email} onChange={doi("email")} />
                    </label>
                    <label>Địa chỉ liên hệ
                        <input value={form.dia_chi_lien_he} onChange={doi("dia_chi_lien_he")} />
                    </label>
                    {loi && <div className="pf-loi">{loi}</div>}
                    <div className="pf-nut">
                        <button type="button" className="pf-huy" onClick={()=>setDangSua(false)}>Hủy</button>
                        <button disabled={dangLuu} >{dangLuu ? "Đang lưu..." : "Lưu"}</button>
                    </div>
                </form>
            ):(
                <dl className="pf-luoi">
                    <div><dt>Số điện thoại</dt><dd>{hoSo.so_dien_thoai|| "-"}</dd></div>
                    <div><dt>Email</dt><dd>{hoSo.email|| "-"}</dd></div>
                    <div><dt>Địa chỉ</dt><dd>{hoSo.dia_chi_lien_he|| "-"}</dd></div>
                </dl>
            )}
        </section>



    );

}