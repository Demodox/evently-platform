import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const [email, setEmail] = useState(""); const [password, setPassword] = useState(""); const [error, setError] = useState("");
  const { signIn } = useAuth(); const navigate = useNavigate();
  async function submit(e) { e.preventDefault(); setError(""); try { await signIn(email, password); navigate("/"); } catch (err) { setError(err.response?.data?.detail || "Login failed"); } }
  return <main className="max-w-md mx-auto px-5 py-16"><div className="bg-white border rounded-2xl p-8 shadow-sm"><h1 className="text-2xl font-black">Welcome back</h1><p className="text-slate-500 mt-2">Sign in to book your next experience.</p><form onSubmit={submit} className="space-y-4 mt-7"><input required type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="Email address" className="w-full border rounded-lg p-3"/><input required type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="Password" className="w-full border rounded-lg p-3"/>{error && <p className="text-red-600 text-sm">{error}</p>}<button className="w-full bg-violet-600 text-white rounded-lg p-3 font-bold">Sign in</button></form><p className="text-sm text-center mt-5 text-slate-500">New here? <Link className="text-violet-700 font-bold" to="/register">Create an account</Link></p></div></main>;
}
