export const HEROES={maxon:{name:'Максон',title:'МАГИСТР РАЗВЁРТЫВАНИЯ',letter:'М',color:'#bd7b55',taskTarget:5,taskTime:35,taskDelay:18},andrew:{name:'Эндрю С.',title:'ПАЛАДИН ТЕХПОДДЕРЖКИ',letter:'Э',color:'#d4af70',taskTarget:8,taskTime:45,taskDelay:28},yar:{name:'Яр Дракон',title:'ТЕХНОНЕКРОМАНТ',letter:'Я',color:'#9e9ac3',taskTarget:12,taskTime:55,taskDelay:40}};
export const WEAPONS={pistols:{name:'ВОСЬМИПОРТОВЫЕ ПИСТОЛЕТЫ',desc:'Быстрые очереди · без затрат энергии',icon:'⌁'},terminal:{name:'МАГИЧЕСКИЙ ТЕРМИНАЛ',desc:'Медленный импульс по площади · энергия',icon:'⌘'}};
export const SAVE_KEY='itrage-order-v2';
export function newSave(){return {hero:'maxon',partner:'none',weapon:'pistols',data:0,server:0,runs:0,best:0,wins:0};}
export function loadSave(storage){let s;try{s=JSON.parse(storage.getItem(SAVE_KEY))}catch{}const d=newSave();if(!s||typeof s!=='object')return d;d.hero=HEROES[s.hero]?s.hero:d.hero;d.partner=s.partner==='none'||HEROES[s.partner]&&s.partner!==d.hero?s.partner:'none';d.weapon=WEAPONS[s.weapon]?s.weapon:d.weapon;for(const k of ['data','server','runs','best','wins'])d[k]=Number.isFinite(s[k])?Math.max(0,Math.min(k==='server'?5:1e8,Math.floor(s[k]))):0;return d;}
export function save(storage,s){try{storage.setItem(SAVE_KEY,JSON.stringify(s))}catch{}}
export function formatTime(n){n=Math.max(0,Math.floor(n));return `${String(Math.floor(n/60)).padStart(2,'0')}:${String(n%60).padStart(2,'0')}`;}
export function baseMembers(hero,partner){return Object.keys(HEROES).filter(k=>k!==hero&&k!==partner)}
export function baseBonuses(hero,partner){const members=baseMembers(hero,partner);return {health:members.includes('andrew')?20:0,fire:members.includes('maxon')?.88:1,regen:members.includes('yar')?2:0,members};}
export function createWorld(random=Math.random){
 const size=57,tiles=Array.from({length:size},()=>Array(size).fill(0)),rooms=[];
 const carve=(x,y)=>{if(x>0&&y>0&&x<size-1&&y<size-1)tiles[y][x]=1};
 for(let gy=0;gy<3;gy++)for(let gx=0;gx<3;gx++){const cx=10+gx*18+Math.floor(random()*5)-2,cy=10+gy*18+Math.floor(random()*5)-2,w=8+Math.floor(random()*4),h=8+Math.floor(random()*4);rooms.push({x:cx,y:cy,w,h});for(let y=cy-Math.floor(h/2);y<=cy+Math.floor(h/2);y++)for(let x=cx-Math.floor(w/2);x<=cx+Math.floor(w/2);x++)carve(x,y)}
 const connect=(a,b)=>{let x=a.x,y=a.y;while(x!==b.x){x+=Math.sign(b.x-x);for(let i=-1;i<=1;i++)carve(x,y+i)}while(y!==b.y){y+=Math.sign(b.y-y);for(let i=-1;i<=1;i++)carve(x+i,y)}};
 // A connected spine plus branches guarantees a path from entrance to boss.
 for(let i=1;i<rooms.length;i++)connect(rooms[i],rooms[i%3?i-1:i-3]);
 for(let i=0;i<6;i++){const a=Math.floor(random()*9),b=Math.floor(random()*9);if(a!==b&&random()<.55)connect(rooms[a],rooms[b])}
 return {size,tiles,rooms,start:{x:rooms[0].x+.5,y:rooms[0].y+.5},boss:{x:rooms[8].x+.5,y:rooms[8].y+.5}};
}
export function walkable(world,x,y){return !!world.tiles[Math.floor(y)]?.[Math.floor(x)];}
