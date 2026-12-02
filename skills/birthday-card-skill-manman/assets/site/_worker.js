export default {async fetch(req,env){
 const url=new URL(req.url),p=url.pathname;
 const privateHeaders={'Cache-Control':'private, no-store','X-Robots-Tag':'noindex'};
 const serve=async(path,headers={})=>{const r=await env.ASSETS.fetch(new URL(path,url));return new Response(r.body,{status:r.status,headers:{'Content-Type':r.headers.get('Content-Type')||'application/octet-stream',...privateHeaders,...headers}})};
 if(req.method==='GET'&&p==='/')return serve('/index.html');
 if(req.method==='POST'&&p==='/unlock'){
 if(await req.text()!=='__PASSWORD__')return new Response('',{status:403,headers:privateHeaders});
 return serve('/surprise',{'Set-Cookie':'gift=__SESSION__; Secure; HttpOnly; SameSite=Strict; Path=/; Max-Age=3600'});
 }
 if(req.method==='GET'&&['/f2eb90e1b8517b2f.webp','/656e413977312475.mp3'].includes(p))return serve(p,{'Cache-Control':'public, max-age=86400'});
 if(req.method==='GET'&&/^\/[a-f0-9]{16}\.(png|jpeg|woff)$/.test(p)&& (req.headers.get('Cookie')||'').split(';').some(c=>c.trim()==='gift=__SESSION__'))return serve(p);
 return new Response('',{status:404,headers:privateHeaders});
}};