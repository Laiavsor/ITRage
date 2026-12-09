// Shared spatial math for the modular-sword experiment. Coordinates and depth
// are exported from one pre-rendered character/hand rig, NOT per sword item.
export const CELL = 192;
export const DEPTH_SCALE = 4096;
export const ITEM_ANCHOR = Object.freeze({x:64,y:180,width:18,length:148});

// Inventory data contains item art and grip geometry, never body animations.
export function validateSwordCatalog(data, category = 'one-handed-slashing') {
  const spritePattern = {
    'one-handed-slashing': /^sword-[a-z-]+\.png$/,
    'one-handed-piercing': /^rapier-[a-z-]+\.png$/,
    'shield': /^shield-[a-z-]+\.png$/,
    'one-handed-blunt': /^mace-[a-z-]+\.png$/,
    'one-handed-ranged': /^pistol-[a-z-]+\.png$/,
    'one-handed-casting': /^focus-[a-z-]+\.png$/,
    'two-handed-piercing': /^spear-[a-z-]+\.png$/,
    'two-handed-slashing': /^greatsword-[a-z-]+\.png$/,
    'two-handed-blunt': /^maul-[a-z-]+\.png$/,
    'two-handed-ranged-light': /^carbine-[a-z-]+\.png$/,
    'two-handed-ranged-heavy': /^heavygun-[a-z-]+\.png$/,
    'two-handed-casting': /^staff-[a-z-]+\.png$/,
  }[category];
  if(!spritePattern||data?.category!==category||!Array.isArray(data.items)||!data.items.length)throw new Error('пустой или неподдерживаемый каталог оружия');
  const ids=new Set();
  for(const item of data.items) {
    if(!item || !/^[a-z-]+$/.test(item.id) || ids.has(item.id) ||
       !spritePattern.test(item.sprite) || typeof item.name!=='string' || !item.name.trim() ||
       !Array.isArray(item.grip) || item.grip.length!==2 || !item.grip.every(Number.isFinite) ||
       !Number.isFinite(item.referenceWidth) || item.referenceWidth<=0 ||
       !Number.isFinite(item.referenceLength) || item.referenceLength<=0) throw new Error('некорректный предмет в каталоге');
    ids.add(item.id);
  }
  return data.items;
}

export function swordBasis(socket, minProjectedWidth=1.5) {
  const origin=socket.origin, tip=socket.tip, left=socket.left, right=socket.right;
  const dx=tip[0]-origin[0], dy=tip[1]-origin[1];
  const length=Math.hypot(dx,dy);
  if (!Number.isFinite(length) || length < .01) return null;
  let wx=right[0]-left[0], wy=right[1]-left[1];
  // Thin blades can project edge-on. A minimum pixel-scale width preserves
  // readability; it is intentionally approximate, not a 3D model renderer.
  const nx=-dy/length, ny=dx/length;
  const side=wx*nx+wy*ny;
  if (Math.abs(side)<minProjectedWidth) {
    const wanted=(side<0?-1:1)*minProjectedWidth;
    wx+=nx*(wanted-side);wy+=ny*(wanted-side);
  }
  const determinant=wx*dy-wy*dx;
  if (Math.abs(determinant)<1e-8) return null;
  return {x:origin[0],y:origin[1],z:origin[2],dx,dy,wx,wy,determinant,
    dzLength:tip[2]-origin[2],dzWidth:right[2]-left[2]};
}

export function socketDepthAt(basis,x,y) {
  const px=x-basis.x,py=y-basis.y;
  const across=(px*basis.dy-py*basis.dx)/basis.determinant;
  const along=(basis.wx*py-basis.wy*px)/basis.determinant;
  return basis.z+across*basis.dzWidth+along*basis.dzLength;
}

// Remove the occluded portion of the weapon, preserving body edge alpha.
// The body and weapon remain independent assets: only the composed frame is
// cached. Depth=0 denotes a missing/invalid body sample and does not occlude.
export function applyBodyOcclusion(weapon,body,depth,basis,width,height) {
  if (weapon.length!==body.length || body.length!==depth.length || weapon.length!==width*height*4) throw new RangeError('Mismatched image dimensions');
  for(let y=0;y<height;y++) for(let x=0;x<width;x++) {
    const i=(y*width+x)*4;
    if (!weapon[i+3] || !body[i+3]) continue;
    const encoded=depth[i]*256+depth[i+1];
    if (!encoded) continue;
    const bodyZ=encoded/DEPTH_SCALE;
    const swordZ=socketDepthAt(basis,x+.5,y+.5);
    if (bodyZ<swordZ-.003) weapon[i+3]=Math.round(weapon[i+3]*(255-body[i+3])/255);
  }
  return weapon;
}

export function runCell(attackElapsed,gaitTime,duration=.4) {
  const upper=Math.min(3,Math.floor((attackElapsed+1e-10)/duration*4));
  const stride=Math.floor(Math.max(0,gaitTime)/.067)%8;
  return upper*8+stride;
}

// Order two independently projected item layers by their per-pixel depth.
// Body occlusion must already have been applied to both layers. This is still
// an approximation to two flat planes, not a replacement for 3D geometry.
export function mergeItemLayers(first, second, firstBasis, secondBasis, width, height) {
  if (first.length!==second.length || first.length!==width*height*4) throw new RangeError('Mismatched image dimensions');
  const result=new Uint8ClampedArray(first.length);
  for(let y=0;y<height;y++) for(let x=0;x<width;x++) {
    const i=(y*width+x)*4;
    let front=first,back=second;
    if(socketDepthAt(secondBasis,x+.5,y+.5)<socketDepthAt(firstBasis,x+.5,y+.5)) {front=second;back=first;}
    const a=front[i+3]/255,b=back[i+3]/255,alpha=a+b*(1-a);
    if(alpha) {
      for(let c=0;c<3;c++) result[i+c]=(front[i+c]*a+back[i+c]*b*(1-a))/alpha;
      result[i+3]=alpha*255;
    }
  }
  return result;
}
