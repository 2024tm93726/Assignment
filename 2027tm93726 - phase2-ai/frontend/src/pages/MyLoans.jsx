import { useQuery } from "@tanstack/react-query";
import { api } from "../lib/auth";
export default function MyLoans(){
  const {data:loans=[]}=useQuery({queryKey:['myloans'], queryFn:()=>api('/loans/my')});
  return (<div style={{padding:'1rem'}}>
    <h2>My Loans</h2>
    <table><thead><tr><th>ID</th><th>EqID</th><th>Qty</th><th>From</th><th>To</th><th>Status</th></tr></thead>
    <tbody>{loans.map(l=>(<tr key={l.id}><td>{l.id}</td><td>{l.equipment_id}</td><td>{l.qty}</td><td>{l.start_date}</td><td>{l.due_date}</td><td>{l.status}</td></tr>))}</tbody></table>
  </div>);
}