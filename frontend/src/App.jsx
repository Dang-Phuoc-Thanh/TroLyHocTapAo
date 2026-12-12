import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import { VAI_TRO } from "./constants";
import ProtectedRoute from "./components/ProtectedRoute";
import LoginPage from "./pages/LoginPage";
import HomePage from "./pages/HomePage";
import ChatPage from "./pages/ChatPage";
import AdminPage from "./pages/AdminPage";
import ProfilePage from "./pages/ProfilePage";
import "@fortawesome/fontawesome-free/css/all.min.css";
function Home(){
    const {token,role}=useAuth();
    if(!token) return <Navigate to="/login" replace/>
    return <Navigate to={role===VAI_TRO.ADMIN?"/admin":"/"}replace/>

}

export default function App(){
    return(
        <Routes>
            <Route path="/login" element={<LoginPage/>}/>
            <Route path="/chat" element={<ProtectedRoute vaiTro={VAI_TRO.SINH_VIEN}>{<ChatPage/>}</ProtectedRoute>}/>
            <Route path="/admin" element={<ProtectedRoute vaiTro={VAI_TRO.ADMIN}><AdminPage></AdminPage></ProtectedRoute>}/>
            <Route path="/" element={<HomePage/>}/>
            <Route path="/profile" element={<ProtectedRoute vaiTro={VAI_TRO.SINH_VIEN}><ProfilePage/></ProtectedRoute>}/>
        </Routes>
    )
}