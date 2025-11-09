import { useParams, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { api, auth } from "../lib/auth";
import { useState } from "react";
export default function EquipmentDetail(){
  const {id}=useParams(); const nav = useNavigate();
  const {data:item}=useQuery({queryKey:['eq',id], queryFn:()=>api(`/equipment/${id}`)});
  const [qty,setQty]=useState(1);
  const [start,setStart]=useState(new Date().toISOString().slice(0,10));
  const [due,setDue]=useState(new Date(Date.now()+86400000).toISOString().slice(0,10));
  const [err,setErr]=useState("");
  async function requestLoan(){
    setErr("");
    try{
      await api("/loans",{method:"POST", body:JSON.stringify({equipment_id:+id, qty:+qty, start_date:start, due_date:due})});
      nav("/my/loans");
    }catch(e){ setErr(e.message); }
  }
  if(!item) return null;
  return (<div style={{padding:'1rem'}}>
    <h2>{item.name}</h2>
    <p>{item.category} • {item.condition}</p>
    {auth.role!=='admin' && (<div>
      <h4>Request</h4>
      {err && <p style={{color:'crimson'}}>{err}</p>}
      <label>Qty <input type="number" min={1} value={qty} onChange={e=>setQty(e.target.value)} /></label>
      <label>Start <input type="date" value={start} onChange={e=>setStart(e.target.value)} /></label>
      <label>Due <input type="date" value={due} onChange={e=>setDue(e.target.value)} /></label>
      <button onClick={requestLoan}>Request</button>
    </div>)}
  </div>);
}