import {useEffect} from "react";


export default function useDongKhiBamNgoai(ref,dangMo,onDong){
    useEffect(()=>{
        if(!dangMo) return;
        function bamNgoai(e){
            if(ref.current  && !ref.current.contains(e.target)) onDong();
        }
        function nhanPhim(e){
            if(e.key===Escape) onDong();
        }
        document.addEventListener("mousedown",bamNgoai);
        document.addEventListener("keydown",nhanPhim);
        return ()=>{
            document.removeEventListener("mousedown",bamNgoai);
            document.removeEventListener("keydown",nhanPhim);   
        };
    },[ref,dangMo,onDong]);
}