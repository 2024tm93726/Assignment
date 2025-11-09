import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/auth";
import { useState } from "react";
export default function AdminEquipment(){
  const qc = useQueryClient();
  const {data:items=[]}=useQuery({queryKey:['eq-admin'], queryFn:()=>api('/equipment')});
  const [form,setForm]=useState({name:'Football',category:'sports',condition:'good',quantity:5});
  const create = useMutation({mutationFn:(p)=>api('/equipment',{method:'POST',body:JSON.stringify(p)}),
    onSuccess:()=>qc.invalidateQueries({queryKey:['eq-admin']})});
  const del = useMutation({mutationFn:(id)=>api(`/equipment/${id}`,{method:'DELETE'}),
    onSuccess:()=>qc.invalidateQueries({queryKey:['eq-admin']})});
  return (<div style={{padding:'1rem'}}>
    <h2>Admin • Equipment</h2>
    <div>
      <input placeholder="name" value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/>
      <input placeholder="category" value={form.category} onChange={e=>setForm({...form,category:e.target.value})}/>
      <input placeholder="condition" value={form.condition} onChange={e=>setForm({...form,condition:e.target.value})}/>
      <input type="number" placeholder="quantity" value={form.quantity} onChange={e=>setForm({...form,quantity:+e.target.value})}/>
      <button onClick={()=>create.mutate(form)}>Add</button>
    </div>
    <ul>{items.map(it=>(<li key={it.id}>{it.name} — {it.category} — {it.condition} — qty {it.total_qty}
      <button onClick={()=>del.mutate(it.id)} style={{marginLeft:8}}>Delete</button></li>))}</ul>
  </div>);
}