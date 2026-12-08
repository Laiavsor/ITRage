import {newWeaponState, startAttack, advanceAttack, facingForVector, frameForState, DIRECTIONS} from './weapon-lab-core.js';
import {loadImage} from './image-loader.js';
import {CELL, swordBasis, applyBodyOcclusion, runCell, validateSwordCatalog} from './modular-sword-core.js';

const canvas=document.querySelector('#scene');
const ctx=canvas.getContext('2d');
const status=document.querySelector('#status');
const error=document.querySelector('#error');
const pauseButton=document.querySelector('#pause');
const base='/assets/sprite-study/andrew-modular/';
const state=newWeaponState('sword');
const player={x:400,y:350,stride:0,moving:false};
const mouse={x:620,y:310};
const keys=new Set();
let assets,selected=null,holding=false,paused=false,last=null,time=0;
const cache=new Map();
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));

// Cache final composited frames only. Shared body, depth and socket data are
// independent of which item is selected; item images contain no character.
function createFrame(mode,direction,frame,item) {
  const key=`${mode}:${direction}:${frame}:${item}`;
  if(cache.has(key)) return cache.get(key);
  const col=mode==='base'?frame:frame%16;
  const row=mode==='base'?direction:direction*2+Math.floor(frame/16);
  const socket=assets.sockets[mode][direction][frame];
  const basis=swordBasis(socket);
  const body=document.createElement('canvas');body.width=body.height=CELL;
  const bctx=body.getContext('2d',{willReadFrequently:true});
  bctx.drawImage(assets[mode+'Body'],col*CELL,row*CELL,CELL,CELL,0,0,CELL,CELL);
  if(basis) {
    const layer=document.createElement('canvas');layer.width=layer.height=CELL;
    const wctx=layer.getContext('2d',{willReadFrequently:true});
    const {x,y,width,length}=assets.items[item].anchor;
    wctx.setTransform(basis.wx/width,basis.wy/width,-basis.dx/length,-basis.dy/length,
      basis.x-basis.wx*x/width+basis.dx*y/length,
      basis.y-basis.wy*x/width+basis.dy*y/length);
    wctx.drawImage(assets.items[item].image,0,0);
    wctx.setTransform(1,0,0,1,0,0);
    const weapon=wctx.getImageData(0,0,CELL,CELL);
    const pixels=bctx.getImageData(0,0,CELL,CELL);
    const depthCanvas=document.createElement('canvas');depthCanvas.width=depthCanvas.height=CELL;
    const dctx=depthCanvas.getContext('2d',{willReadFrequently:true});
    dctx.drawImage(assets[mode+'Depth'],col*CELL,row*CELL,CELL,CELL,0,0,CELL,CELL);
    const depth=dctx.getImageData(0,0,CELL,CELL);
    applyBodyOcclusion(weapon.data,pixels.data,depth.data,basis,CELL,CELL);
    wctx.putImageData(weapon,0,0);bctx.drawImage(layer,0,0);
  }
  cache.set(key,body);
  if(cache.size>128) cache.delete(cache.keys().next().value);
  return body;
}
function choose(item) {
  if(!assets?.items[item]) return;
  selected=item;
  document.querySelectorAll('[data-item]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.item===item)));
}
function setPause(value) {
  paused=value;last=null;
  if(value){keys.clear();holding=false;}
  pauseButton.textContent=value?'Продолжить':'Пауза';pauseButton.setAttribute('aria-pressed',String(value));
}
pauseButton.addEventListener('click',()=>setPause(!paused));
function aim(e) {
  const r=canvas.getBoundingClientRect();
  mouse.x=clamp((e.clientX-r.left)*canvas.width/r.width,0,canvas.width);
  mouse.y=clamp((e.clientY-r.top)*canvas.height/r.height,0,canvas.height);
}
canvas.addEventListener('mousemove',aim);
canvas.addEventListener('mousedown',e=>{
  if(e.button!==0)return;
  aim(e);canvas.focus();
  if(assets&&!paused){holding=true;startAttack(state,mouse.x-player.x,mouse.y-player.y);}
  e.preventDefault();
});
window.addEventListener('mouseup',e=>{if(e.button===0)holding=false;});
window.addEventListener('keydown',e=>{
  const k=e.key.toLowerCase();
  if(['w','a','s','d','q','1','2','escape'].includes(k))e.preventDefault();
  if(k==='escape'&&!e.repeat){setPause(!paused);return;}
  if(paused)return;
  if(!e.repeat && /^[1-9]$/.test(k) && assets) {
    const id=assets.itemOrder[Number(k)-1];
    if(id) choose(id);
  }
  if(k==='q'&&!e.repeat&&assets)startAttack(state,mouse.x-player.x,mouse.y-player.y,'skill');
  keys.add(k);
});
window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));
window.addEventListener('blur',()=>setPause(true));
document.addEventListener('visibilitychange',()=>{if(document.hidden)setPause(true);});
function update(dt) {
  time+=dt;
  const dx=(keys.has('d')?1:0)-(keys.has('a')?1:0),dy=(keys.has('s')?1:0)-(keys.has('w')?1:0);
  const len=Math.hypot(dx,dy);player.moving=len>0;
  if(len){player.stride+=dt;player.x=clamp(player.x+dx/len*150*dt,35,765);player.y=clamp(player.y+dy/len*150*dt,90,560);}
  advanceAttack(state,dt); // Only an animation probe: no damage or ability effect.
  if(holding&&!state.attack)startAttack(state,mouse.x-player.x,mouse.y-player.y);
}
function draw() {
  ctx.drawImage(assets.background,0,0);
  ctx.fillStyle='rgba(0,0,0,.6)';ctx.beginPath();ctx.ellipse(player.x,player.y,21,7,0,0,Math.PI*2);ctx.fill();
  const direction=state.attack?.row ?? facingForVector(mouse.x-player.x,mouse.y-player.y,2);
  const mode=player.moving&&state.attack?'run':'base';
  const frame=mode==='run'?runCell(state.attack.elapsed,player.stride):frameForState(state,player.moving,player.moving?player.stride:time);
  const image=createFrame(mode,direction,frame,selected);
  ctx.drawImage(image,player.x-96,player.y-159);
  ctx.strokeStyle='#ead8b8';ctx.beginPath();ctx.arc(mouse.x,mouse.y,8,0,2*Math.PI);ctx.stroke();
  // Keep the pose visible while paused so equipment and overlap can be checked.
  if(paused){ctx.fillStyle='rgba(10,12,11,.8)';ctx.fillRect(12,12,88,27);ctx.fillStyle='#f2dfc1';ctx.font='bold 13px system-ui';ctx.fillText('ПАУЗА',22,30);}
  status.textContent=`${assets.items[selected].name} · ${DIRECTIONS[direction]} · ${state.attack?(state.attack.action==='skill'?'жест навыка':'удар'):player.moving?'бег':'стойка'} · кадр ${frame}`;
}
function tick(ts){
  if(last===null)last=ts;
  const dt=Math.min(.05,Math.max(0,(ts-last)/1000));last=ts;
  if(!paused)update(dt);
  draw();requestAnimationFrame(tick);
}
async function getSockets() {
  const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),15000);
  try {
    const response=await fetch(base+'sockets.json',{signal:controller.signal});
    if(!response.ok)throw new Error(`координаты хвата: HTTP ${response.status}`);
    const data=await response.json();
    if(data.cell!==CELL||data.depthScale!==4096||data.base?.length!==8||data.run?.length!==8)throw new Error('некорректные координаты хвата');
    return data;
  } finally {clearTimeout(timer);}
}
async function getItems() {
  const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),15000);
  try {
    const response=await fetch(base+'items.json',{signal:controller.signal});
    if(!response.ok)throw new Error(`каталог мечей: HTTP ${response.status}`);
    const data=await response.json();
    const items=validateSwordCatalog(data);
    const entries=await Promise.all(items.map(async item=>[item.id,{name:item.name,image:await loadImage(base+item.sprite),anchor:{x:item.grip[0],y:item.grip[1],width:item.referenceWidth,length:item.referenceLength}}]));
    return {items:Object.fromEntries(entries),order:items.map(item=>item.id)};
  } finally {clearTimeout(timer);}
}
try {
  const [baseBody,baseDepth,runBody,runDepth,background,sockets,catalog]=await Promise.all([
    loadImage(base+'andrew-base-body.png'),loadImage(base+'andrew-base-depth.png'),
    loadImage(base+'andrew-run-body.png'),loadImage(base+'andrew-run-depth.png'),
    loadImage('/assets/sprite-study/flare-redraw-v2/scene-background.png'),getSockets(),getItems(),
  ]);
  assets={baseBody,baseDepth,runBody,runDepth,background,sockets,items:catalog.items,itemOrder:catalog.order};
  const container=document.querySelector('#items');
  catalog.order.forEach((id,index)=>{
    const button=document.createElement('button');button.type='button';button.dataset.item=id;
    button.textContent=`${index+1}  ${assets.items[id].name}`;
    button.addEventListener('click',()=>choose(id));container.appendChild(button);
  });
  choose(catalog.order[0]);requestAnimationFrame(tick);
} catch(e){status.textContent='Не удалось загрузить модульную пробу.';error.textContent=`${e.message}. Обновите страницу и проверьте блокировку ресурсов.`;}
