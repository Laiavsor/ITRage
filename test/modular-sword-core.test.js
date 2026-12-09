import {test} from 'node:test';
import assert from 'node:assert/strict';
import {swordBasis,socketDepthAt,applyBodyOcclusion,runCell,validateSwordCatalog} from '../src/modular-sword-core.js';

const socket={origin:[5,5,8],tip:[5,15,9],left:[4,5,7.8],right:[6,5,8.2]};
test('socket plane gives continuous weapon depth from shared anchor coordinates',()=>{
  const b=swordBasis(socket);
  assert.ok(b);
  assert.ok(Math.abs(socketDepthAt(b,5,5)-8)<1e-10);
  assert.ok(Math.abs(socketDepthAt(b,5,15)-9)<1e-10);
  assert.ok(Math.abs(socketDepthAt(b,6,5)-8.2)<1e-10);
});
test('edge-on blade receives a minimum readable width; missing length fails safely',()=>{
  const b=swordBasis({origin:[0,0,8],tip:[0,10,8],left:[0,0,8],right:[0,1,8]});
  assert.ok(b);assert.ok(Math.abs(b.determinant)>=14.9);
  assert.equal(swordBasis({origin:[0,0,8],tip:[0,0,8],left:[0,0,8],right:[1,0,8]}),null);
});
test('body depth occludes only weapon pixels behind it',()=>{
  const b=swordBasis({origin:[0,0,8],tip:[0,10,8],left:[-1,0,8],right:[1,0,8]});
  const item=new Uint8ClampedArray([200,120,40,255, 200,120,40,255, 200,120,40,255, 200,120,40,255]);
  const body=new Uint8ClampedArray([10,10,10,255, 10,10,10,255, 10,10,10,255, 10,10,10,128]);
  const z=(n)=>[n>>8,n&255,0,255];
  const depth=new Uint8ClampedArray([...z(7*4096),...z(9*4096),...z(0),...z(7*4096)]);
  applyBodyOcclusion(item,body,depth,b,4,1);
  assert.deepEqual([item[3],item[7],item[11],item[15]],[0,255,255,127]);
  assert.throws(()=>applyBodyOcclusion(item,body,depth,b,1,1),RangeError);
});
test('swing phase and stride phase are independent and repeat correctly',()=>{
  for(let upper=0;upper<4;upper++) for(let stride=0;stride<8;stride++) {
    assert.equal(runCell(upper*.1,(stride+.01)*.067),upper*8+stride);
  }
  assert.equal(runCell(0,8.01*.067),0);
});


test('catalog accepts any compatible item without requiring another body sheet',()=>{
  const item=(id)=>({id,name:id,sprite:`sword-${id}.png`,grip:[64,180],referenceWidth:18,referenceLength:148});
  const manifest={category:'one-handed-slashing',items:[item('steel'),item('tech'),item('third')]};
  assert.equal(validateSwordCatalog(manifest).length,3);
  assert.throws(()=>validateSwordCatalog({...manifest,items:[item('steel'),item('steel')]}));
  assert.throws(()=>validateSwordCatalog({...manifest,items:[{...item('steel'),referenceLength:Infinity}]}));
  assert.throws(()=>validateSwordCatalog({...manifest,items:[{...item('steel'),sprite:'../bad.png'}]}));
  assert.throws(()=>validateSwordCatalog({...manifest,category:'two-handed'}));
});


test('piercing catalog is a distinct compatible profile',()=>{
  const rapier={id:'silver',name:'рапира',sprite:'rapier-silver.png',grip:[64,180],referenceWidth:8,referenceLength:148};
  const manifest={category:'one-handed-piercing',items:[rapier]};
  assert.equal(validateSwordCatalog(manifest,'one-handed-piercing').length,1);
  assert.throws(()=>validateSwordCatalog(manifest));
  assert.throws(()=>validateSwordCatalog({...manifest,items:[{...rapier,sprite:'sword-steel.png'}]},'one-handed-piercing'));
  assert.throws(()=>validateSwordCatalog({...manifest,category:'other'},'other'));
});

test('two item layers choose front per pixel and preserve transparency', async ()=>{
  const {mergeItemLayers}=await import('../src/modular-sword-core.js');
  const first=swordBasis({origin:[0,0,7],tip:[0,10,7],left:[-1,0,7],right:[1,0,7]});
  const second=swordBasis({origin:[0,0,8],tip:[0,10,8],left:[-1,0,8],right:[1,0,8]});
  const red=new Uint8ClampedArray([255,0,0,128]),blue=new Uint8ClampedArray([0,0,255,255]);
  assert.deepEqual([...mergeItemLayers(red,blue,first,second,1,1)],[128,0,127,255]);
  assert.deepEqual([...mergeItemLayers(red,blue,second,first,1,1)],[0,0,255,255]);
  assert.throws(()=>mergeItemLayers(red,new Uint8ClampedArray(0),first,second,1,1));
});

test('other one-handed item catalogs are category-specific',()=>{
  for (const [category,prefix] of [['blunt','mace'],['ranged','pistol'],['casting','focus']]) {
    const item={id:'plain',name:'test',sprite:`${prefix}-plain.png`,grip:[64,180],referenceWidth:18,referenceLength:148};
    assert.equal(validateSwordCatalog({category:`one-handed-${category}`,items:[item]},`one-handed-${category}`).length,1);
    assert.throws(()=>validateSwordCatalog({category:`one-handed-${category}`,items:[{...item,sprite:'sword-steel.png'}]},`one-handed-${category}`));
  }
});

test('two-handed item catalogs are category-specific',()=>{
  for (const [category,prefix] of [['piercing','spear'],['slashing','greatsword'],['blunt','maul'],['ranged-light','carbine'],['ranged-heavy','heavygun'],['casting','staff']]) {
    const item={id:'plain',name:'test',sprite:`${prefix}-plain.png`,grip:[64,180],referenceWidth:22,referenceLength:160};
    assert.equal(validateSwordCatalog({category:`two-handed-${category}`,items:[item]},`two-handed-${category}`).length,1);
    assert.throws(()=>validateSwordCatalog({category:`two-handed-${category}`,items:[{...item,sprite:'sword-steel.png'}]},`two-handed-${category}`));
  }
});
