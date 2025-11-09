export const auth = {
  get token(){ return localStorage.getItem("token"); },
  set token(t){ localStorage.setItem("token", t); },
  get role(){ return localStorage.getItem("role"); },
  set role(r){ localStorage.setItem("role", r); },
  logout(){ localStorage.clear(); window.location = "/login"; }
};
export async function api(path, opts={}){
  const headers = { "Content-Type":"application/json", ...(opts.headers||{}) };
  if(auth.token) headers.Authorization = `Bearer ${auth.token}`;
  const res = await fetch(`http://localhost:8000${path}`, { ...opts, headers });
  if(!res.ok) throw new Error(await res.text());
  const ct = res.headers.get("content-type")||"";
  return ct.includes("application/json") ? res.json() : res.text();
}
