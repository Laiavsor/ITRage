import {PROFILES, newWeaponState, startAttack, advanceAttack, facingForVector, frameForState, DIRECTIONS, runningAttackCell, runningAttackSource} from './weapon-lab-core.js';
import {ONE_LABELS, matrixEntries} from './andrew-matrix.js';
import {loadImage} from './image-loader.js';
import {CELL, swordBasis, applyBodyOcclusion, runCell, validateSwordCatalog, mergeItemLayers} from './modular-sword-core.js';

window.__modularLabBooted=true;
const canvas=document.querySelector('#scene');
const ctx=canvas.getContext('2d');
const status=document.querySelector('#status');
const error=document.querySelector('#error');
const pauseButton=document.querySelector('#pause');
const ONE_CATS=Object.keys(ONE_LABELS);
const TWO_PROFILES={
  twopiercing:'two-handed-piercing',
  twoslashing:'two-handed-slashing',
  twoblunt:'two-handed-blunt',
  tworangedlight:'two-handed-ranged-light',
  tworangedheavy:'two-handed-ranged-heavy',
  twocasting:'two-handed-casting',
};
const roots={
  slashing:'./assets/sprite-study/andrew-modular/',
  piercing:'./assets/sprite-study/andrew-modular-piercing/',
  swordshield:'./assets/sprite-study/andrew-modular-swordshield/',
  blunt:'./assets/sprite-study/andrew-modular-blunt/',
  ranged:'./assets/sprite-study/andrew-modular-ranged/',
  casting:'./assets/sprite-study/andrew-modular-casting/',
  mixed:'./assets/sprite-study/andrew-modular-mixed/',
  pairranged:'./assets/sprite-study/andrew-modular-pairranged/',
  pairblunt:'./assets/sprite-study/andrew-modular-pairblunt/',
  pairpiercing:'./assets/sprite-study/andrew-modular-pairpiercing/',
  paircasting:'./assets/sprite-study/andrew-modular-paircasting/',
  pairslashing:'./assets/sprite-study/andrew-modular-pairslashing/',
  bluntshield:'./assets/sprite-study/andrew-modular-bluntshield/',
  piercingshield:'./assets/sprite-study/andrew-modular-piercingshield/',
  rangedshield:'./assets/sprite-study/andrew-modular-rangedshield/',
  castingshield:'./assets/sprite-study/andrew-modular-castingshield/',
  ...Object.fromEntries(
    ONE_CATS.flatMap(main=>ONE_CATS.filter(off=>off!==main&&!(main==='blunt'&&off==='ranged')).map(off=>[`mix-${main}-${off}`,`./assets/sprite-study/andrew-modular-mix-${main}-${off}/`]))
  ),
  ...Object.fromEntries(Object.keys(TWO_PROFILES).map(p=>[p,`./assets/sprite-study/andrew-modular-${p}/`])),
};
function parseProfile(profile) {
  if(profile==='mixed') return {kind:'mixed',main:'blunt',off:'ranged',mainCat:'one-handed-blunt',offCat:'one-handed-ranged',weaponKey:'mixed'};
  if(profile.startsWith('mix-')) {
    const [,main,off]=profile.split('-');
    return {kind:'mixed',main,off,mainCat:`one-handed-${main}`,offCat:`one-handed-${off}`,weaponKey:profile};
  }
  if(TWO_PROFILES[profile]) return {kind:'two',mainCat:TWO_PROFILES[profile],weaponKey:profile};
  if(profile.startsWith('pair')) {
    const cat=profile.slice(4);
    const key={pairranged:'pistols',pairblunt:'pair-blunt',pairpiercing:'pair-piercing',paircasting:'pair-casting',pairslashing:'pair-slashing'}[profile];
    return {kind:'pair',main:cat,mainCat:`one-handed-${cat}`,weaponKey:key};
  }
  if(profile==='swordshield'||profile.endsWith('shield')) {
    const cat=profile==='swordshield'?'slashing':profile.slice(0,-6);
    const key={swordshield:'swordshield',piercingshield:'rapier',bluntshield:'mace',rangedshield:'pistol',castingshield:'casting'}[profile];
    return {kind:'shield',main:cat,mainCat:`one-handed-${cat}`,weaponKey:key};
  }
  const key={slashing:'sword',piercing:'rapier',blunt:'mace',ranged:'pistol',casting:'casting'}[profile];
  return {kind:'single',main:profile,mainCat:`one-handed-${profile}`,weaponKey:key};
}
const state=newWeaponState('sword');
const player={x:400,y:350,stride:0,moving:false};
const mouse={x:620,y:310};
const keys=new Set();
let assets,background,selected=null,selectedShield=null,holding=false,paused=false,last=null,time=0;
const cache=new Map(), loadedProfiles=new Map();
let profileRequest=0;
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));

// Cache final composited frames only. Shared body, depth and socket data are
// independent of which item is selected; item images contain no character.
function createFrame(mode,direction,frame,item) {
  const key=`${mode}:${direction}:${frame}:${item}:${selectedShield||'-'}`;
  if(cache.has(key)) return cache.get(key);
  const col=mode==='base'?frame:frame%16;
  const row=mode==='base'?direction:direction*2+Math.floor(frame/16);
  const canvasLayer=()=>{const c=document.createElement('canvas');c.width=c.height=CELL;return c;};
  const body=canvasLayer(),bctx=body.getContext('2d',{willReadFrequently:true});
  bctx.drawImage(assets[mode+'Body'],col*CELL,row*CELL,CELL,CELL,0,0,CELL,CELL);
  const depthCanvas=canvasLayer(),dctx=depthCanvas.getContext('2d',{willReadFrequently:true});
  dctx.drawImage(assets[mode+'Depth'],col*CELL,row*CELL,CELL,CELL,0,0,CELL,CELL);
  const pixels=bctx.getImageData(0,0,CELL,CELL),depth=dctx.getImageData(0,0,CELL,CELL);
  function project(data,socket) {
    const basis=swordBasis(socket);
    if(!basis) return null;
    const layer=canvasLayer(),wctx=layer.getContext('2d',{willReadFrequently:true});
    const {x,y,width,length}=data.anchor;
    wctx.setTransform(basis.wx/width,basis.wy/width,-basis.dx/length,-basis.dy/length,
      basis.x-basis.wx*x/width+basis.dx*y/length,basis.y-basis.wy*x/width+basis.dy*y/length);
    wctx.drawImage(data.image,0,0);wctx.setTransform(1,0,0,1,0,0);
    const image=wctx.getImageData(0,0,CELL,CELL);
    applyBodyOcclusion(image.data,pixels.data,depth.data,basis,CELL,CELL);
    return {image,basis,layer,wctx};
  }
  const weapon=project(assets.items[item],assets.sockets[mode][direction][frame]);
  const shield=selectedShield?project(assets.shields[selectedShield],assets.sockets.offhand[mode][direction][frame]):null;
  if(weapon && shield) {
    weapon.image.data.set(mergeItemLayers(weapon.image.data,shield.image.data,weapon.basis,shield.basis,CELL,CELL));
  }
  const result=weapon||shield;
  if(result){result.wctx.putImageData(result.image,0,0);bctx.drawImage(result.layer,0,0);}
  cache.set(key,body);
  if(cache.size>128) cache.delete(cache.keys().next().value);
  return body;
}
function choose(item) {
  if(!assets?.items[item]) return;
  selected=item;
  document.querySelectorAll('[data-item]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.item===item)));
}
function chooseShield(id) {
  if(!assets?.shields?.[id]) return;
  selectedShield=id;
  document.querySelectorAll('[data-shield]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.shield===id)));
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
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.addEventListener('mousedown',e=>{
  if(e.button===2){aim(e);if(assets&&!paused)startAttack(state,mouse.x-player.x,mouse.y-player.y,'offhand');e.preventDefault();return;}
  if(e.button!==0)return;
  aim(e);canvas.focus();
  if(assets&&!paused){holding=true;startAttack(state,mouse.x-player.x,mouse.y-player.y);}
  e.preventDefault();
});
window.addEventListener('mouseup',e=>{if(e.button===0)holding=false;});
window.addEventListener('keydown',e=>{
  const k=e.key.toLowerCase();
  if(['w','a','s','d','q','e','1','2','escape'].includes(k))e.preventDefault();
  if(k==='escape'&&!e.repeat){setPause(!paused);return;}
  if(paused)return;
  if(!e.repeat && /^[1-9]$/.test(k) && assets) {
    const id=assets.itemOrder[Number(k)-1];
    if(id) choose(id);
  }
  if(k==='q'&&!e.repeat&&assets)startAttack(state,mouse.x-player.x,mouse.y-player.y,'skill');
  if(k==='e'&&!e.repeat&&assets)startAttack(state,mouse.x-player.x,mouse.y-player.y,'offhand');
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
  const movingAction=player.moving&&state.attack;
  const mode=movingAction?(PROFILES[state.weapon]?.offhand&&runningAttackSource(state)==='offhand'?'offrun':'run'):'base';
  const cell=movingAction?runningAttackCell(state,player.stride):null;
  const frame=movingAction?cell.column+(cell.row-direction*2)*16:frameForState(state,player.moving,player.moving?player.stride:time);
  const image=createFrame(mode,direction,frame,selected);
  ctx.drawImage(image,player.x-96,player.y-159);
  ctx.strokeStyle='#ead8b8';ctx.beginPath();ctx.arc(mouse.x,mouse.y,8,0,2*Math.PI);ctx.stroke();
  // Keep the pose visible while paused so equipment and overlap can be checked.
  if(paused){ctx.fillStyle='rgba(10,12,11,.8)';ctx.fillRect(12,12,88,27);ctx.fillStyle='#f2dfc1';ctx.font='bold 13px system-ui';ctx.fillText('ПАУЗА',22,30);}
  status.textContent=`${assets.items[selected].name} · ${DIRECTIONS[direction]} · ${state.attack?(state.attack.action==='skill'?'жест навыка':state.attack.action==='offhand'?'действие второй руки':'основное действие'):player.moving?'бег':'стойка'} · кадр ${frame}`;
}
function tick(ts){
  if(last===null)last=ts;
  const dt=Math.min(.05,Math.max(0,(ts-last)/1000));last=ts;
  if(!paused)update(dt);
  draw();requestAnimationFrame(tick);
}
async function getSockets(base) {
  const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),15000);
  try {
    const response=await fetch(base+'sockets.json',{signal:controller.signal});
    if(!response.ok)throw new Error(`координаты хвата: HTTP ${response.status}`);
    const data=await response.json();
    if(data.cell!==CELL||data.depthScale!==4096||data.base?.length!==8||data.run?.length!==8)throw new Error('некорректные координаты хвата');
    return data;
  } finally {clearTimeout(timer);}
}
async function getItems(base, category, file='items.json') {
  const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),15000);
  try {
    const response=await fetch(base+file,{signal:controller.signal});
    if(!response.ok)throw new Error(`каталог мечей: HTTP ${response.status}`);
    const data=await response.json();
    const items=validateSwordCatalog(data, category);
    const entries=await Promise.all(items.map(async item=>[item.id,{name:item.name,image:await loadImage(base+item.sprite),anchor:{x:item.grip[0],y:item.grip[1],width:item.referenceWidth,length:item.referenceLength}}]));
    return {items:Object.fromEntries(entries),order:items.map(item=>item.id)};
  } finally {clearTimeout(timer);}
}
async function loadProfile(profile, background) {
  const base=roots[profile], spec=parseProfile(profile);
  const itemRoot=(spec.kind==='two'||spec.kind==='single')?base:roots[spec.main];
  const [baseBody,baseDepth,runBody,runDepth,sockets,catalog]=await Promise.all([
    loadImage(base+'andrew-base-body.png'),loadImage(base+'andrew-base-depth.png'),
    loadImage(base+'andrew-run-body.png'),loadImage(base+'andrew-run-depth.png'),
    getSockets(base),getItems(itemRoot,spec.mainCat),
  ]);
  const shieldCatalog=spec.kind==='mixed'
    ? await getItems(roots[spec.off],spec.offCat)
    : spec.kind==='pair'
      ? await getItems(roots[spec.main],spec.mainCat)
      : spec.kind==='shield'
        ? await getItems(roots.swordshield,'shield','shields.json')
        : null;
  const [offrunBody,offrunDepth]=spec.kind==='mixed'?await Promise.all([loadImage(base+'andrew-offrun-body.png'),loadImage(base+'andrew-offrun-depth.png')]):[];
  return {baseBody,baseDepth,runBody,runDepth,offrunBody,offrunDepth,background,sockets,items:catalog.items,itemOrder:catalog.order,shields:shieldCatalog?.items,shieldOrder:shieldCatalog?.order};
}
async function chooseProfile(profile) {
  if(!roots[profile]) return;
  const spec=parseProfile(profile);
  const request=++profileRequest;
  error.textContent='Загрузка профиля…';
  try {
    if(!loadedProfiles.has(profile)) loadedProfiles.set(profile,loadProfile(profile,background));
    const next=await loadedProfiles.get(profile);
    if(request!==profileRequest)return;
    assets=next;error.textContent='';cache.clear();
  } catch(e) {
    loadedProfiles.delete(profile);
    if(request===profileRequest)error.textContent=`Не удалось загрузить профиль: ${e.message}`;
    return;
  }
  // A different grip/action cannot inherit an in-flight attack.
  state.attack=null;state.pending=null;state.weapon=spec.weaponKey||'sword';holding=false;
  document.querySelectorAll('[data-profile]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.profile===profile)));
  const container=document.querySelector('#items');container.replaceChildren();
  assets.itemOrder.forEach((id,index)=>{
    const button=document.createElement('button');button.type='button';button.dataset.item=id;
    button.textContent=`${index+1}  ${assets.items[id].name}`;
    button.addEventListener('click',()=>choose(id));container.appendChild(button);
  });
  choose(assets.itemOrder[0]);
  document.querySelector('#shield-title').textContent=(spec.kind==='pair'||spec.kind==='mixed')?'Оружие во второй руке':'Щит во второй руке';
  const shields=document.querySelector('#shields');shields.replaceChildren();selectedShield=null;
  document.querySelector('#shield-section').hidden=!assets.shieldOrder;
  assets.shieldOrder?.forEach(id=>{
    const button=document.createElement('button');button.type='button';button.dataset.shield=id;
    button.textContent=assets.shields[id].name;button.addEventListener('click',()=>chooseShield(id));shields.appendChild(button);
  });
  if(assets.shieldOrder) chooseShield(assets.shieldOrder[0]);
}
try {
  background=await loadImage('./assets/sprite-study/flare-redraw-v2/scene-background.png');
  document.querySelectorAll('[data-profile]').forEach(b=>b.addEventListener('click',()=>chooseProfile(b.dataset.profile)));
  const matrix=document.querySelector('#matrix');
  for(const row of matrixEntries()) {
    const button=document.createElement('button');button.type='button';button.textContent=`${row.label} · ${row.lab?'проба':'нет кадров'}`;
    button.disabled=!row.lab;
    if(row.lab){button.dataset.profile=row.lab;button.addEventListener('click',()=>{chooseProfile(row.lab);canvas.scrollIntoView({behavior:'smooth',block:'center'});});}
    matrix.appendChild(button);
  }
  await chooseProfile('slashing');if(assets)requestAnimationFrame(tick);else throw new Error('нет основного профиля');
} catch(e){status.textContent='Не удалось загрузить модульную пробу.';error.textContent=`${e.message}. Обновите страницу и проверьте блокировку ресурсов.`;}
