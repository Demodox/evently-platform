import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { register } from "../services/api";

export default function Register() {
  const [form, setForm] = useState({name:"", email:"", password:""}); const [error,setError] = useState(""); const navigate = useNavigate();
  function change(e) { setForm({...form, [e.target.name]: e.target.value}); }
  async function submit(e) { e.preventDefault(); setError(""); try { await register(form); navigate("/login"); } catch(err) { setError(err.response?.data?.detail || "Registration failed"); } }
  return <main className="max-w-md mx-auto px-5 py-16"><div className="bg-white border rounded-2xl p-8 shadow-sm"><h1 className="text-2xl font-black">Create your account</h1><p className="text-slate-500 mt-2">Join and discover events around you.</p><form onSubmit={submit} className="space-y-4 mt-7"><input required name="name" value={form.name} onChange={change} placeholder="Full name" className="w-full border rounded-lg p-3"/><input required type="email" name="email" value={form.email} onChange={change} placeholder="Email address" className="w-full border rounded-lg p-3"/><input required minLength="8" type="password" name="password" value={form.password} onChange={change} placeholder="Password (8+ characters)" className="w-full border rounded-lg p-3"/>{error && <p className="text-red-600 text-sm">{error}</p>}<button className="w-full bg-violet-600 text-white rounded-lg p-3 font-bold">Create account</button></form><p className="text-sm text-center mt-5 text-slate-500">Already registered? <Link className="text-violet-700 font-bold" to="/login">Sign in</Link></p></div></main>;
}
