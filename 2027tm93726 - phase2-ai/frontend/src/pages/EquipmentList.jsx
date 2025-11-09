import { useQuery } from "@tanstack/react-query";
import { api, auth } from "../lib/auth";
import { Link } from "react-router-dom";
import { useState } from "react";
export default function EquipmentList(){
  const [q,setQ]=useState(""); const [category,setCategory]=useState(""); const [onlyAvail,setOnlyAvail]=useState(false);
  const {data:items=[] , refetch} = useQuery({queryKey:['eq',q,category,onlyAvail], queryFn:()=>api(`/equipment?q=${encodeURIComponent(q)}&category=${encodeURIComponent(category)}&onlyAvailable=${onlyAvail}`)});
  return (<div style={{padding:'1rem'}}>
    <h2>Equipment</h2>
    <div>
      <input placeholder="search…" value={q} onChange={e=>setQ(e.target.value)} />
      <input placeholder="category" value={category} onChange={e=>setCategory(e.target.value)} />
      <label><input type="checkbox" checked={onlyAvail} onChange={e=>setOnlyAvail(e.target.checked)} /> only available</label>
      <button onClick={()=>refetch()}>Search</button>
      {auth.role==='admin' && <Link to="/admin/equipment" style={{marginLeft:10}}>Manage</Link>}
    </div>
    <ul>{items.map(it=>(<li key={it.id}><Link to={`/equipment/${it.id}`}>{it.name}</Link> — {it.category} — {it.condition}</li>))}</ul>
  </div>);
}