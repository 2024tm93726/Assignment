import { useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/auth";
export default function AdminLoans(){
  const qc = useQueryClient();
  const {data:loans=[]}=useQuery({queryKey:['loans'], queryFn:()=>api('/loans')});
  async function act(id,action){ await api(`/loans/${id}/${action}`,{method:'POST'}); await qc.invalidateQueries({queryKey:['loans']}); }
  return (<div style={{padding:'1rem'}}>
    <h2>Admin • Loans</h2>
    <table><thead><tr><th>ID</th><th>EqID</th><th>Qty</th><th>From</th><th>To</th><th>Status</th><th>Actions</th></tr></thead>
    <tbody>{loans.map(l=>(<tr key={l.id}>
      <td>{l.id}</td><td>{l.equipment_id}</td><td>{l.qty}</td><td>{l.start_date}</td><td>{l.due_date}</td><td>{l.status}</td>
      <td>
        <button onClick={()=>act(l.id,'approve')}>Approve</button>
        <button onClick={()=>act(l.id,'reject')}>Reject</button>
        <button onClick={()=>act(l.id,'issue')}>Issue</button>
        <button onClick={()=>act(l.id,'return')}>Return</button>
      </td>
    </tr>))}</tbody></table>
  </div>);
}