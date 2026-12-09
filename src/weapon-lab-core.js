// Deterministic timelines for the standalone animation experiment, not the raid.
export const DIRECTIONS = ['S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW'];
const mainSkill = () => ({duration:.4, actionFrames:[12,13,14,15], sources:['main'], events:[{time:.20,type:'skill'}]});
export const PROFILES = Object.freeze({
  mace: {name:'Булава', duration:.4, actionFrames:[12,13,14,15], events:[{time:.20,type:'melee'}], skill:mainSkill()},
  sword: {name:'Одноручный меч', duration:.4, actionFrames:[12,13,14,15], events:[{time:.20,type:'melee'}], skill:mainSkill()},
  pistol: {name:'Пистолет', duration:.4, actionFrames:[12,13,14,15], events:[{time:.20,type:'shot',hand:'right'}], skill:mainSkill()},
  casting: {name:'Фокус', duration:.4, actionFrames:[12,13,14,15], events:[{time:.20,type:'cast',hand:'right'}], skill:mainSkill()},
  rapier: {name:'Рапира', duration:.4, actionFrames:[12,13,14,15], events:[{time:.20,type:'melee'}], skill:mainSkill()},
  swordshield: {name:'Меч + щит', duration:.4, actionFrames:[12,13,14,15], events:[{time:.20,type:'melee'}], skill:mainSkill()},
  pistols: {name:'Парные пистолеты', duration:.4, actionFrames:[12,13,14,15], events:[{time:.10,type:'shot',hand:'right'},{time:.30,type:'shot',hand:'left'}], skill:mainSkill()},
  mixed: {name:'Булава + пистолет', duration:.4, actionFrames:[12,13,14,15], events:[{time:.20,type:'melee'}],
    offhand:{duration:.4,actionFrames:[16,17,18,19],events:[{time:.10,type:'shot',hand:'left'}]},
    // A deliberately temporary sequential gesture: existing mace swing, then
    // offhand recoil. It is NOT a new simultaneous two-hand animation.
    skill:{duration:.8,actionFrames:[12,13,14,15,16,17,18,19],sources:['main','offhand'],events:[{time:.40,type:'skill'}]}},
});

export function facingForVector(x,y,fallback=2) {
  if (!Number.isFinite(x)||!Number.isFinite(y)||Math.hypot(x,y)<1e-8) return fallback;
  const eighths=Math.round(Math.atan2(y,x)/(Math.PI/4));
  return ((2-eighths)%8+8)%8;
}
export function newWeaponState(initial='mace') {
  if (!PROFILES[initial]) throw new Error('Unknown weapon profile');
  return {weapon:initial,pending:null,attack:null};
}
export function requestWeapon(state,weapon) {
  if (!PROFILES[weapon]) return false;
  if (state.attack) state.pending=weapon===state.weapon ? null : weapon;
  else {state.weapon=weapon;state.pending=null;}
  return true;
}
function actionProfile(attack) {
  const weapon=PROFILES[attack.weapon];
  return attack.action==='main' ? weapon : weapon[attack.action];
}
function phaseIndex(attack,profile) {
  return Math.min(profile.actionFrames.length-1,Math.floor((attack.elapsed+1e-10)/profile.duration*profile.actionFrames.length));
}
export function startAttack(state,dx,dy,action='main') {
  if (state.attack||!Number.isFinite(dx)||!Number.isFinite(dy)) return false;
  if (!['main','offhand','skill'].includes(action)) return false;
  if (action!=='main'&&!PROFILES[state.weapon][action]) return false;
  const length=Math.hypot(dx,dy);
  if(length<1e-8) return false;
  state.attack={weapon:state.weapon,action,elapsed:0,dx:dx/length,dy:dy/length,row:facingForVector(dx,dy),nextEvent:0};
  return true;
}
export function advanceAttack(state,dt) {
  if(!Number.isFinite(dt)||dt<0) throw new RangeError('Invalid elapsed time');
  const a=state.attack;
  if(!a||!dt) return [];
  const profile=actionProfile(a);
  const end=Math.min(profile.duration,a.elapsed+dt);
  const result=[];
  while(a.nextEvent<profile.events.length&&profile.events[a.nextEvent].time<=end+1e-10) {
    const event=profile.events[a.nextEvent++];
    result.push({...event,weapon:a.weapon,action:a.action,dx:a.dx,dy:a.dy,row:a.row});
  }
  a.elapsed=end;
  if(end>=profile.duration-1e-10) {
    state.attack=null;
    if(state.pending) state.weapon=state.pending;
    state.pending=null;
  }
  return result;
}
// Each direction uses two rows and each upper-body phase has eight strides.
// Skills deliberately reuse existing upper-body motions. Mixed has two parts.
export function runningAttackSource(state) {
  if(!state.attack) return null;
  const profile=actionProfile(state.attack);
  const phase=phaseIndex(state.attack,profile);
  return profile.sources ? profile.sources[Math.floor(phase/4)] : state.attack.action;
}
export function runningAttackCell(state,gaitTime) {
  if(!state.attack) return null;
  const profile=actionProfile(state.attack);
  const upper=phaseIndex(state.attack,profile)%4;
  const stride=Math.floor(Math.max(0,gaitTime)/.067)%8;
  return {column:(upper%2)*8+stride,row:state.attack.row*2+Math.floor(upper/2)};
}
export function frameForState(state,moving,now) {
  if(state.attack) {
    const profile=actionProfile(state.attack);
    return profile.actionFrames[phaseIndex(state.attack,profile)];
  }
  if(moving) return 4+Math.floor(Math.max(0,now)/.067)%8;
  return [0,1,2,3,2,1][Math.floor(Math.max(0,now)/.133)%6];
}
