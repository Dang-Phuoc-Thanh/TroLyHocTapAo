import {Navigate} from "react-router-dom";
import {useAuth} from "../context/AuthContext";

export default function ProtectedRoute({vaiTro,children}){
    const {token,role}= useAuth();
    if (!token) return <Navigate to="/login" replace/>;
    if (vaiTro && role !==vaiTro) return <Navigate to ="/" replace/>;
    return children;

}