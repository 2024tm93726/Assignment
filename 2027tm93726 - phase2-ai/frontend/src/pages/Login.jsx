import { useState } from "react";
import { auth, api } from "../lib/auth";
export default function Login(){
  const [email,setEmail]=useState("alice@example.com");
  const [password,setPassword]=useState("alice123");
  const [err,setErr]=useState("");
  async function submit(e){ e.preventDefault(); setErr("");
    try{
      const r = await api("/auth/login",{method:"POST",body:JSON.stringify({email,password})});
      auth.token=r.access_token; auth.role=r.role; window.location="/";
    }catch(e){ setErr(e.message); }
  }
  return (<div style={{maxWidth:380,margin:"4rem auto"}}>
    <h1>Login</h1>
    {err && <p style={{color:'crimson'}}>{err}</p>}
    <form onSubmit={submit}>
      <input value={email} onChange={e=>setEmail(e.target.value)} placeholder="email" />
      <input type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="password" />
      <button>Sign in</button>
    </form>
  </div>);
}