import {createServer} from 'node:http';
const port=Number(process.argv[2]||8411);
const source=process.argv[3]||'A';
const values=new Map([['1',2],['2',0]]);
createServer((req,res)=>{
  const {pathname}=new URL(req.url,'http://local');
  const m=/^\/(stock|slow)\/(\d+)$/.exec(pathname);
  const id=m?.[2];
  const ok=req.method==='GET'&&values.has(id);
  function send(){
    res.writeHead(ok?200:404,{'Content-Type':'application/json','X-Replica':source});
    res.end(JSON.stringify(ok?{id,left:values.get(id),source}:{error:'missing'}));
  }
  if(m?.[1]==='slow')setTimeout(send,550);
  else send();
}).listen(port,'127.0.0.1',()=>console.log(source+' ready '+port));
