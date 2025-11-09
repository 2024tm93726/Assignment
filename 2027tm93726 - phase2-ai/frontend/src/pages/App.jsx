import { Outlet, Link } from "react-router-dom";
import { auth } from "../lib/auth";
export default function App(){
  return (<div>
    <nav style={{display:'flex',gap:12,padding:'8px',borderBottom:'1px solid #ddd'}}>
      <Link to="/">Equipment</Link>
      <Link to="/my/loans">My Loans</Link>
      {auth.role==='admin' && (<>
        <Link to="/admin/equipment">Admin Equipment</Link>
        <Link to="/admin/loans">Admin Loans</Link>
      </>)}
      <span style={{marginLeft:'auto'}}>{auth.role||'guest'}</span>
      <button onClick={()=>auth.logout()}>Logout</button>
    </nav>
    <Outlet/>
  </div>);
}