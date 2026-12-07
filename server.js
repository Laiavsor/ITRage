import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {resolve,extname} from 'node:path';
const root=process.cwd(),port=Number(process.env.PORT)||3000;
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.png':'image/png','.glb':'model/gltf-binary'};
createServer(async(req,res)=>{try{const pathname=decodeURIComponent(new URL(req.url,'http://localhost').pathname);const file=pathname==='/'?'/index.html':pathname;if(!/^\/(?:index\.html|model-preview\.html|kaykit-preview\.html|style\.css|src\/[a-z-]+\.js|assets\/[a-z-]+\.(?:png|glb))$/.test(file)){res.writeHead(404);res.end('Not found');return}const data=await readFile(resolve(root,'.'+file));res.writeHead(200,{'Content-Type':types[extname(file)]||'application/octet-stream','Cache-Control':'no-cache'});res.end(data)}catch{res.writeHead(404);res.end('Not found')}}).listen(port,'0.0.0.0',()=>console.log(`IT RAGE: http://0.0.0.0:${port}`));
