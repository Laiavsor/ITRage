import {DIRECTIONS, PROFILES, newWeaponState, requestWeapon, startAttack, advanceAttack, facingForVector, frameForState, runningAttackCell, runningAttackSource} from './weapon-lab-core.js';
import {lookupAndrewPrototype} from './equipment-animation.js';
import {loadImage} from './image-loader.js';

const canvas = document.querySelector('#arena');
const ctx = canvas.getContext('2d');
const status = document.querySelector('#status');
const pauseButton = document.querySelector('#pause-lab');
// These are the exact baked visual specimens, not arbitrary weapons of a
// category. Unsupported combinations remain "not-rendered" in the catalog.
const mace = {kind:'one',category:'blunt',visual:'mace'};
const pistol = {kind:'one',category:'ranged',visual:'eightport'};
const sword = {kind:'one',category:'slashing',visual:'sword'};
const rapier = {kind:'one',category:'piercing',visual:'rapier'};
const shield = {kind:'shield',visual:'shield'};
const specimens = {mace:[mace,null], pistols:[pistol,pistol], mixed:[mace,pistol], sword:[sword,null], rapier:[rapier,null], swordshield:[sword,shield]};
const WEAPON_IMAGES = Object.fromEntries(Object.entries(specimens).map(([id,args]) => {
  const result=lookupAndrewPrototype(...args);
  if(result.status !== 'prototype' || result.art.id !== id) throw new Error(`Missing prototype: ${id}`);
  return [id,result.art.url];
}));
const loadMessage = document.querySelector('#load-message');
const retryLoad = document.querySelector('#retry-load');
const runMessage = document.querySelector('#run-load-message');
const runArt = {mace: {}, pistols: {}, mixed: {}, sword: {}, rapier: {}, swordshield: {}};
const runLoading = {};
const runActions = {mace:['main'], pistols:['main'], mixed:['main','offhand'], sword:['main'], rapier:['main'], swordshield:['main']};
async function warmRunArt(id) {
  if (!runActions[id] || runLoading[id]) return;
  const missing = runActions[id].filter(action => !runArt[id][action]);
  if (!missing.length) { runMessage.textContent = ''; return; }
  runLoading[id] = true;
  runMessage.textContent = 'Загружаются анимации атаки в движении…';
  try {
    await Promise.all(missing.map(async action => {
      const image = await loadImage(`/assets/sprite-study/flare-runattack/andrew-${id}-${action}-run.png`);
      runArt[id][action] = image;
    }));
    if (weapons.weapon === id || weapons.pending === id) runMessage.textContent = '';
  } catch(error) {
    if (weapons.weapon === id || weapons.pending === id) runMessage.textContent = `Не загружена атака в движении: ${error.message}. Выберите оружие ещё раз для повтора.`;
  } finally { delete runLoading[id]; }
}
let images;
let loading = false;
let selectionVersion = 0;
let weapons = newWeaponState();
let player, enemies, bullets, effects, kills, impacts, shots, skills, time, last, paused;
const holding = {main:false,offhand:false};
const keys = new Set();
const mouse = {x: 610, y: 310};
const enemySpawns = [[185, 180], [630, 200], [625, 490]];
const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));
const distance = (a, b) => Math.hypot(a.x-b.x, a.y-b.y);
function reset() {
  weapons = newWeaponState(weapons.weapon);
  player = {x:400, y:350, hp:100, inv:0, strideTime:0};
  enemies = enemySpawns.map(([x,y], i) => ({x, y, hp:60, attack:0, dead:0, kind:i===1?'manager':'user'}));
  bullets = []; effects = []; kills = 0; impacts = 0; shots = 0; skills = 0; time = 0; last = null; keys.clear();
  holding.main = false; holding.offhand = false; paused = false; pauseButton.textContent = 'Пауза'; pauseButton.setAttribute('aria-pressed','false');
}
reset();
function setPause(value) {
  paused = value;
  if (value) { keys.clear(); holding.main = false; holding.offhand = false; }
  last = null;
  pauseButton.textContent = value ? 'Продолжить' : 'Пауза';
  pauseButton.setAttribute('aria-pressed', String(value));
}
async function selectWeapon(id) {
  if (!images || !WEAPON_IMAGES[id]) return;
  const version = ++selectionVersion;
  if (!images[id]) {
    loadMessage.textContent = `Загрузка набора «${PROFILES[id].name}»…`;
    try {
      const image = await loadImage(WEAPON_IMAGES[id]);
      images[id] = image;
    } catch (error) {
      if (version === selectionVersion) loadMessage.textContent = `${error.message}. Нажмите на набор ещё раз.`;
      return;
    }
  }
  if (version !== selectionVersion) return;
  loadMessage.textContent = '';
  requestWeapon(weapons,id);
  warmRunArt(id);
}
document.querySelectorAll('[data-weapon]').forEach(button => button.addEventListener('click', () => selectWeapon(button.dataset.weapon)));
document.querySelector('#pause-lab').addEventListener('click', () => setPause(!paused));
document.querySelector('#reset-lab').addEventListener('click', reset);
function aim(event) {
  const rect = canvas.getBoundingClientRect();
  mouse.x = clamp((event.clientX-rect.left) * canvas.width/rect.width, 0, canvas.width);
  mouse.y = clamp((event.clientY-rect.top) * canvas.height/rect.height, 0, canvas.height);
}
canvas.addEventListener('mousemove', aim);
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('mousedown', e => {
  if(e.button===0 || e.button===2) {
    aim(e);canvas.focus();
    if(images&&!paused&&player.hp>0) {
      const action=e.button===0?'main':'offhand';
      holding[action]=true;
      // Start on the event itself, so a fast click between animation frames
      // cannot disappear. Holding continues to repeat in the update loop.
      const target=aimPoint();
      startAttack(weapons,target.x-player.x,target.y-player.y,action);
    }
    e.preventDefault();
  }
});
window.addEventListener('mouseup', e => {
  if(e.button===0) holding.main=false;
  if(e.button===2) holding.offhand=false;
});
window.addEventListener('keydown', e => {
  const key=e.key.toLowerCase();
  if (['w','a','s','d','q','1','2','3','4','5','6','escape'].includes(key)) e.preventDefault();
  if (key==='escape' && !e.repeat) {setPause(!paused);return;}
  if (paused) return;
  if (key==='1'&&!e.repeat) selectWeapon('mace');
  if (key==='2'&&!e.repeat) selectWeapon('pistols');
  if (key==='3'&&!e.repeat) selectWeapon('mixed');
  if (key==='4'&&!e.repeat) selectWeapon('sword');
  if (key==='5'&&!e.repeat) selectWeapon('rapier');
  if (key==='6'&&!e.repeat) selectWeapon('swordshield');
  if (key==='q'&&!e.repeat && images && player.hp>0) {
    const target=aimPoint(); startAttack(weapons,target.x-player.x,target.y-player.y,'skill');
  }
  keys.add(key);
});
window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
window.addEventListener('blur', () => setPause(true));
document.addEventListener('visibilitychange', () => {if(document.hidden)setPause(true);});
function damage(enemy, amount) {
  if (enemy.dead>0) return;
  enemy.hp -= amount;
  effects.push({type:'impact',x:enemy.x,y:enemy.y,life:.16});
  if (enemy.hp<=0) {enemy.dead=2; kills++;}
}
// A click on a visible enemy aims at its ground position, not above its head.
// It never selects enemies outside the cursor's sprite rectangle and the aim
// is locked at attack start; projectiles do not home in on the enemy.
function aimPoint() {
  const visible = enemies.filter(enemy => !enemy.dead).sort((a,b)=>b.y-a.y);
  for (const enemy of visible) {
    const image=images[enemy.kind], h=enemy.kind==='manager'?96:80;
    const w=h*image.naturalWidth/image.naturalHeight;
    if(mouse.x>=enemy.x-w/2 && mouse.x<=enemy.x+w/2 && mouse.y>=enemy.y-h && mouse.y<=enemy.y) return enemy;
  }
  return mouse;
}
function perform(event) {
  if (event.type==='skill') {
    // Visual timing probe only, not a hero ability or a damage event.
    skills++;
    effects.push({type:'skill',x:player.x+event.dx*48,y:player.y+event.dy*48,life:.32});
  } else if (event.type==='melee') {
    impacts++;
    effects.push({type:'swing',x:player.x,y:player.y,dx:event.dx,dy:event.dy,life:.17});
    for (const enemy of enemies) {
      const dx=enemy.x-player.x, dy=enemy.y-player.y, d=Math.hypot(dx,dy);
      if (!enemy.dead && d<84 && (d<1 || (dx*event.dx+dy*event.dy)/d>.68)) damage(enemy, 34);
    }
  } else {
    shots++;
    // Projectile originates near the character, not an animated muzzle socket.
    const lateral = event.hand==='right' ? -5 : 5;
    const ox=player.x+event.dx*20-event.dy*lateral, oy=player.y+event.dy*20+event.dx*lateral;
    bullets.push({x:ox,y:oy,dx:event.dx,dy:event.dy,life:1.4});
    effects.push({type:'flash',x:ox,y:oy,life:.11});
  }
}
function update(dt) {
  if (player.hp<=0) return;
  time+=dt;
  player.inv=Math.max(0,player.inv-dt);
  let dx=(keys.has('d')?1:0)-(keys.has('a')?1:0);
  let dy=(keys.has('s')?1:0)-(keys.has('w')?1:0);
  const len=Math.hypot(dx,dy);player.moving=len>0;
  if (len) {player.strideTime += dt;player.x=clamp(player.x+dx/len*150*dt,35,765);player.y=clamp(player.y+dy/len*150*dt,90,560);}
  for (const event of advanceAttack(weapons,dt)) perform(event);
  if (!weapons.attack) {
    const target=aimPoint();
    // Separate controls; simultaneous actions are not yet implemented.
    if (holding.main) startAttack(weapons,target.x-player.x,target.y-player.y,'main');
    else if (holding.offhand) startAttack(weapons,target.x-player.x,target.y-player.y,'offhand');
  }
  for (const bullet of bullets) {
    bullet.x+=bullet.dx*440*dt;bullet.y+=bullet.dy*440*dt;bullet.life-=dt;
    if(bullet.x<0||bullet.x>800||bullet.y<0||bullet.y>600){bullet.life=0;continue;}
    for(const enemy of enemies) if(!enemy.dead&&distance(bullet,enemy)<22){damage(enemy,16);bullet.life=0;break;}
  }
  bullets=bullets.filter(b=>b.life>0);
  for (let i=0; i<enemies.length; i++) {
    const enemy=enemies[i];
    if (enemy.dead>0) {enemy.dead-=dt;if(enemy.dead<=0){[enemy.x,enemy.y]=enemySpawns[i];enemy.hp=60;enemy.attack=.5;enemy.dead=0;}continue;}
    enemy.attack-=dt;
    const d=distance(enemy,player);
    if(d>43){enemy.x+=(player.x-enemy.x)/d*26*dt;enemy.y+=(player.y-enemy.y)/d*26*dt;}
    else if(enemy.attack<=0){enemy.attack=1.1;if(player.inv<=0){player.hp=Math.max(0,player.hp-10);player.inv=.6;effects.push({type:'hurt',x:player.x,y:player.y,life:.35});}}
  }
  for(const effect of effects) effect.life-=dt;
  effects=effects.filter(e=>e.life>0);
}
function drawEnemy(enemy) {
  if(enemy.dead>0)return;
  const image=images[enemy.kind], h=enemy.kind==='manager'?96:80, w=h*image.naturalWidth/image.naturalHeight;
  ctx.fillStyle='rgba(0,0,0,.55)';ctx.beginPath();ctx.ellipse(enemy.x,enemy.y,19,7,0,0,Math.PI*2);ctx.fill();
  ctx.drawImage(image,enemy.x-w/2,enemy.y-h,w,h);
  ctx.fillStyle='#211a18';ctx.fillRect(enemy.x-22,enemy.y-h-8,44,4);
  ctx.fillStyle='#d17756';ctx.fillRect(enemy.x-22,enemy.y-h-8,44*clamp(enemy.hp/60,0,1),4);
}
function drawPlayer() {
  ctx.fillStyle='rgba(0,0,0,.62)';ctx.beginPath();ctx.ellipse(player.x,player.y,21,7,0,0,Math.PI*2);ctx.fill();
  const target=aimPoint();
  const row=weapons.attack?.row ?? facingForVector(target.x-player.x,target.y-player.y,2);
  const frame=frameForState(weapons,player.moving,player.moving ? player.strideTime : time);
  const id=weapons.attack?.weapon ?? weapons.weapon;
  const combined=player.moving && weapons.attack ? runArt[id][runningAttackSource(weapons)] : null;
  const cell=combined ? runningAttackCell(weapons,player.strideTime) : null;
  ctx.save();if(player.inv>0&&Math.floor(player.inv*12)%2)ctx.globalAlpha=.55;
  ctx.drawImage(combined || images[id],(cell?.column ?? frame)*192,(cell?.row ?? row)*192,192,192,player.x-96,player.y-159,192,192);ctx.restore();
}
function drawEffects() {
  for (const bullet of bullets) {ctx.fillStyle='#f2d69b';ctx.beginPath();ctx.arc(bullet.x,bullet.y-42,3,0,2*Math.PI);ctx.fill();}
  for (const e of effects) {
    ctx.save();ctx.globalAlpha=clamp(e.life/.15,0,1);
    if(e.type==='swing') {
      ctx.strokeStyle='#efc48c';ctx.lineWidth=4;const angle=Math.atan2(e.dy,e.dx);
      ctx.beginPath();ctx.ellipse(e.x,e.y-36,58,30,0,angle-.55,angle+.55);ctx.stroke();
    } else if(e.type==='skill') {
      ctx.strokeStyle='#8bf4ca';ctx.lineWidth=3;ctx.beginPath();ctx.arc(e.x,e.y-40,22,0,Math.PI*2);ctx.stroke();
    } else {
      ctx.fillStyle=e.type==='hurt'?'#f06850':'#f4cf94';ctx.beginPath();ctx.arc(e.x,e.y-42,e.type==='impact'?7:5,0,2*Math.PI);ctx.fill();
    }
    ctx.restore();
  }
}
function draw() {
  ctx.drawImage(images.background,0,0);
  const entities=enemies.filter(e=>!e.dead).map(e=>({depth:e.y,draw:()=>drawEnemy(e)}));
  entities.push({depth:player.y,draw:drawPlayer});entities.sort((a,b)=>a.depth-b.depth);entities.forEach(e=>e.draw());
  drawEffects();
  ctx.fillStyle='rgba(13,15,14,.86)';ctx.fillRect(0,0,800,44);
  ctx.fillStyle='#eadbc3';ctx.font='bold 13px system-ui';ctx.fillText('МОТИВАЦИЯ',14,18);ctx.fillText('ПРОТИВНИКИ: '+kills,14,36);
  ctx.fillStyle='#42322d';ctx.fillRect(124,8,150,12);ctx.fillStyle='#c77a57';ctx.fillRect(124,8,150*player.hp/100,12);
  ctx.fillStyle='#e5cb9e';ctx.textAlign='right';ctx.fillText(PROFILES[weapons.weapon].name.toUpperCase(),785,20);ctx.textAlign='left';
  ctx.strokeStyle='#ebdfc6';ctx.lineWidth=1;ctx.beginPath();ctx.arc(mouse.x,mouse.y,8,0,2*Math.PI);ctx.moveTo(mouse.x-13,mouse.y);ctx.lineTo(mouse.x-5,mouse.y);ctx.moveTo(mouse.x+5,mouse.y);ctx.lineTo(mouse.x+13,mouse.y);ctx.stroke();
  if(paused||player.hp<=0){ctx.fillStyle='rgba(10,12,11,.72)';ctx.fillRect(0,0,800,600);ctx.fillStyle='#f2dfc1';ctx.textAlign='center';ctx.font='bold 30px system-ui';ctx.fillText(paused?'ПАУЗА':'МОТИВАЦИЯ ИСЧЕРПАНА',400,285);ctx.font='14px system-ui';ctx.fillText(paused?'Нажмите Esc или кнопку «Продолжить»':'Нажмите «Начать заново»',400,315);ctx.textAlign='left';}
  const target=aimPoint();
  const aim=weapons.attack?.row ?? facingForVector(target.x-player.x,target.y-player.y,2);
  status.textContent=`${PROFILES[weapons.weapon].name} · ${DIRECTIONS[aim]} · ${weapons.attack?(weapons.attack.action==='offhand'?'атака второй руки':weapons.attack.action==='skill'?'жест навыка':'основная атака'):player.moving?'бег':'стойка'}${weapons.pending ? ' · смена на «'+PROFILES[weapons.pending].name+'» после атаки' : ''}`;
  document.querySelector('#lab-stats').textContent = `Фаз удара: ${impacts} · Выстрелов: ${shots} · Жестов навыка: ${skills} · Устранено: ${kills}`;
  document.querySelectorAll('[data-weapon]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.weapon===weapons.weapon)));
}
function tick(timestamp) {
  if(last===null) last=timestamp;
  const dt=Math.min(.05, Math.max(0,(timestamp-last)/1000));last=timestamp;
  if(!paused)update(dt);
  draw();requestAnimationFrame(tick);
}
// Only assets needed for the initial mace scene block startup. Other sprite
// sheets load on demand, so a stalled optional file cannot hide the entire lab.
async function boot() {
  if (loading || images) return;
  loading = true;
  retryLoad.hidden = true;
  const essential = {
    mace: WEAPON_IMAGES.mace,
    background: '/assets/sprite-study/flare-redraw-v2/scene-background.png',
    user: '/assets/sprite-user.png',
    manager: '/assets/sprite-manager.png',
  };
  const pending = new Set(Object.values(essential));
  let active = true;
  const progress = () => {
    if (active) status.textContent = `Загрузка полигона: осталось ${pending.size} из ${Object.keys(essential).length} файлов…`;
  };
  progress();
  loadMessage.textContent = '';
  try {
    const entries = await Promise.all(Object.entries(essential).map(async ([key,url]) => {
      const image = await loadImage(url);
      pending.delete(url); progress();
      return [key,image];
    }));
    active = false;
    images = Object.fromEntries(entries);
    warmRunArt(weapons.weapon);
    requestAnimationFrame(tick);
  } catch(error) {
    active = false;
    status.textContent = 'Полигон не загрузился.';
    loadMessage.textContent = `${error.message}. Проверьте соединение или блокировщики и попробуйте ещё раз.`;
    retryLoad.hidden = false;
  } finally { loading = false; }
}
retryLoad.addEventListener('click', boot);
boot();
