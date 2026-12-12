import {useState} from 'react';
import {Link} from 'react-router-dom';

import { DotLottieReact } from '@lottiefiles/dotlottie-react';

import './ChatFab.css';
import animation from '../assets/lottie/assistant.json';
export default function ChatFab(){
    const [loiChao,setLoiChao]=useState(false);
    return (
        <div className="chat-fab">
            {loiChao && (
                <div className="fab-loi" role="status">
                    <span>Xin chào,Bạn cần hỗ trợ gì?</span>
                    <button className="tab-dong" onClick={()=>setLoiChao(false)} aria-label="Đóng lời chào">
                        X
                    </button>
                </div>
            )}
            <Link to="/chat" className="fab-nhan-vat" aria-label='Mở trợ lý học tập ảo' 
                title="Mở trợ lý học tập ảo">
                <DotLottieReact data={animation} loop autoplay />    
            </Link>
        </div>
    )
}