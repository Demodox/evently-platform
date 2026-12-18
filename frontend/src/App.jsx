import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import MyBookings from "./pages/MyBookings";
import AdminDashboard from "./pages/AdminDashboard";

export default function App() {
  return <AuthProvider><BrowserRouter><Navbar/><Routes>
    <Route path="/" element={<Home/>}/>
    <Route path="/login" element={<Login/>}/>
    <Route path="/register" element={<Register/>}/>
    <Route path="/bookings" element={<ProtectedRoute><MyBookings/></ProtectedRoute>}/>
    <Route path="/admin" element={<ProtectedRoute admin><AdminDashboard/></ProtectedRoute>}/>
  </Routes></BrowserRouter></AuthProvider>;
}
